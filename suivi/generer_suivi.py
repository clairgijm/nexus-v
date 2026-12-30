#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Fichiers à importer dans la base de suivi de NEXUS-V par lui-même, pour une livraison :
- exigences/ : un classeur d'exigences par tome, tiré du document d'exigences (les exigences obsolètes n'y sont pas) ;
- stdhl/ : un STDHL de format 1 par test, tiré des fiches du cahier de test (révisions acceptées) ;
- fiches/ : un fichier de résultats XML, tiré du rapport d'exécution des tests unitaires de la livraison ;
- faits-techniques/ : le classeur de faits techniques (generer_faits_techniques.py).

Les sources sont lues dans l'installeur de la version (installer/livraison/installeur-nexus-v-<version>.pyz) : le
document d'exigences, le cahier de test, le rapport des tests et l'état du code tels qu'ils ont été livrés. Les
exigences clés et spéciales viennent de l'annexe de la spécification livrée ou, quand elle n'en a pas encore, de
celle de documentation/. Les fichiers sont écrits dans suivi/import-<version>/.
Les réglages à saisir une fois dans la configuration de la base de suivi sont affichés à la fin. Ce script n'est pas
livré (NXV_CONC_REQ_035) ; les fichiers qu'il produit ne sont pas enregistrés dans la gestion de configuration
(NXV_CONC_REQ_046).

Lancement, depuis ce dossier : python generer_suivi.py [version]   (par défaut, la dernière livraison)
Exigences : NXV_CONC_REQ_044, NXV_CONC_REQ_045, NXV_CONC_REQ_046, NXV_CONC_REQ_028, NXV_CONC_REQ_043.
"""
import html
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

import openpyxl
from openpyxl.styles import Alignment, Font

import generer_faits_techniques

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent / "nexus-v"
CURRENT_SPECIFICATION = PROJECT / "documentation" / "exigences-NEXUS-V.docx"
LAST_DELIVERY = PROJECT / "installer" / "derniere-livraison.json"
INSTALLERS = PROJECT / "installer" / "livraison"
# Sources lues dans l'installeur d'une version : nom → chemin dans l'archive.
SOURCES = {
    "specification": "documentation/exigences-NEXUS-V.docx",
    "test_book": "documentation/cahier-de-test-NEXUS-V.docx",
    "report": "documentation/tests/rapport-des-tests-unitaires.html",
    "state": "documentation/etat-du-code-par-exigence-NEXUS-V.xlsx",
}

RELEASE = "1"         # une seule release pour tout le suivi de la 1.x : la base sert à toutes ses livraisons
PLATFORM = "NEXUS-V"   # la seule plateforme : toutes les exigences lui sont déléguées
REQUIREMENT_REGEX = r"\bNXV_[A-Z]+_REQ_\d+\b"
FICHE_REGEX = r"^\s*(?:[\d.]+\s+)?(TU_[A-Z]+_\d+)(?![A-Za-z0-9_])"

# Les neuf tomes de NXV_CONC_REQ_045 : tome → familles d'exigences.
TOMES = {
    "generalites": ("PROCESS", "GEN"),
    "conception": ("CONC",),
    "import": ("IMPORT",),
    "verification": ("VERIF", "TRACE", "SCHEMA"),
    "pages": ("EXIG", "STDHL", "ROBOT", "RESULT", "JUSTIF", "FT"),
    "statistiques": ("STAT", "EVOL", "EXPORT"),
    "configuration": ("CONF", "BASE", "JOURNAL"),
    "installation-livraison": ("INSTALL", "LIVR"),
    "jeu-de-test": ("JEU",),
}
TOME_OF = {family: tome for tome, families in TOMES.items() for family in families}

REQUIREMENT_HEADERS = ["ID", "Titre", "Specification releases", "Validation releases", "IADT", "MOC", "Délégation",
                       "Clé", "Spéciale"]
IADT = {"Test": "T", "Démonstration": "D", "Analyse": "A", "Inspection": "I"}
# Règles IADT / MOC par défaut de la configuration.
MOC = {"T": "MOC4", "D": "MOC4", "A": "MOC2", "I": "MOC7"}

# Une exigence clé ou spéciale est précédée de son symbole (🔑, ⚠) : les signes avant l'ID sont sautés.
TITLE = re.compile(r"[^\w]*(NXV_([A-Z]+)_REQ_\d+) — ([^:]*)")
KEY_SPECIAL_ANNEX = "Exigences clés et spéciales"   # titre de l'annexe de la spécification
METHOD = re.compile(r"Vérification\s*:\s*(.*)")
OBSOLETE = "Exigence obsolète"

# Résultat d'un test du rapport → résultat d'étape du fichier de résultats. Un écart prévu est un échec : l'exigence
# n'est pas encore tenue.
RESULTS = {"Réussi": "PASSED", "Écart prévu": "FAILED", "Échec": "FAILED", "Non exécuté": "NOT RUN"}

TEST_HEADING = re.compile(r"^\s*(TU_[A-Z]+_\d+)\s*:")
HEADING_STYLE = re.compile(r"^(Titre|Heading)\s*[1-4]$")
TAG = re.compile(r"<(/?)([A-Za-z][\w:.-]*)\b[^>]*?(/?)>")


# ---------------------------------------------------------------------- #
# Documents Word
# ---------------------------------------------------------------------- #

def document_xml(path):
    """Le XML du corps d'un document Word."""
    with zipfile.ZipFile(path) as archive:
        return archive.read("word/document.xml").decode("utf-8")


def accept_revisions(xml):
    """Le XML d'un document Word, révisions acceptées : suppressions et anciens emplacements retirés, insertions et
    changements de mise en forme gardés tels qu'ils sont devenus."""
    xml = re.sub(r"<w:(?:del|ins|moveFrom|moveTo)\b[^>]*/>", "", xml)
    xml = re.sub(r"<w:(?:moveFromRangeStart|moveFromRangeEnd|moveToRangeStart|moveToRangeEnd)\b[^>]*/>", "", xml)
    xml = re.sub(r"<w:del\b[^>]*>.*?</w:del>", "", xml, flags=re.S)
    xml = re.sub(r"<w:moveFrom\b[^>]*>.*?</w:moveFrom>", "", xml, flags=re.S)
    xml = re.sub(r"</?w:(?:ins|moveTo)\b[^>]*>", "", xml)
    return re.sub(r"<w:(rPr|pPr|tblPr|trPr|tcPr|sectPr|tblGrid|tblPrEx)Change\b.*?</w:\1Change>", "", xml,
                  flags=re.S)


def text_of(fragment):
    """Le texte d'un morceau de XML Word."""
    return html.unescape("".join(re.findall(r"<w:t(?:\s[^>]*)?>([^<]*)</w:t>", fragment)))


def body_elements(xml):
    """Le début du document jusqu'au corps, les éléments du corps [(début, fin)] et la fin du document."""
    start = xml.index("<w:body>") + len("<w:body>")
    end = xml.rindex("</w:body>")
    spans, depth, opened = [], 0, None
    for m in TAG.finditer(xml, start, end):
        closing, self_closing = m.group(1), m.group(3)
        if not closing and not self_closing:
            if depth == 0:
                opened = m.start()
            depth += 1
        elif closing:
            depth -= 1
            if depth == 0:
                spans.append((opened, m.end()))
        elif depth == 0:
            spans.append((m.start(), m.end()))
    return xml[:start], [xml[a:b] for a, b in spans], xml[end:]


def style_of(element):
    """Le style d'un paragraphe, ou ""."""
    found = re.search(r'<w:pStyle w:val="([^"]+)"', element)
    return found.group(1) if found else ""


# ---------------------------------------------------------------------- #
# Exigences
# ---------------------------------------------------------------------- #

def read_requirements(specification):
    """Les exigences de la spécification, dans l'ordre du document : [(ID, famille, titre, méthode)] ; une exigence
    obsolète n'en fait pas partie. Exigence : NXV_CONC_REQ_044."""
    xml = accept_revisions(document_xml(specification))
    found, current = [], None
    for paragraph in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
        text = text_of(paragraph).strip()
        title = TITLE.match(text)
        if title:
            current = None if OBSOLETE in text else [title.group(1), title.group(2), title.group(3).strip(), ""]
            if current:
                found.append(current)
            continue
        method = METHOD.match(text)
        if current and method:
            current[3] = method.group(1).strip(" .")
            current = None
    return found


def read_key_special(specification):
    """Les exigences clés et spéciales, lues dans le tableau de l'annexe « Exigences clés et spéciales » de la
    spécification : {ID: (clé, spéciale)}, ou None sans cette annexe. Exigences : NXV_CONC_REQ_044,
    NXV_IMPORT_REQ_024."""
    xml = accept_revisions(document_xml(specification))
    heading = None
    for m in re.finditer(r"<w:p[ >].*?</w:p>", xml, re.S):
        if HEADING_STYLE.match(style_of(m.group(0))) and text_of(m.group(0)).strip() == KEY_SPECIAL_ANNEX:
            heading = m.end()
    if heading is None:
        return None
    start = xml.index("<w:tbl>", heading)
    table = xml[start:xml.index("</w:tbl>", start)]
    rows = [[text_of(c).strip() for c in re.findall(r"<w:tc>.*?</w:tc>", r, re.S)]
            for r in re.findall(r"<w:tr\b.*?</w:tr>", table, re.S)]
    header = rows[0]
    number, key, special = (header.index(name) for name in ("Exigence", "Clé", "Spéciale"))
    return {row[number]: (row[key].lower() == "oui", row[special].lower() == "oui") for row in rows[1:]
            if re.fullmatch(REQUIREMENT_REGEX, row[number])}


def write_requirements(folder, release, specification):
    """Un classeur d'exigences par tome ; une famille sans tome arrête l'outil.
    Exigences : NXV_CONC_REQ_044, NXV_CONC_REQ_045, NXV_IMPORT_REQ_024."""
    requirements = read_requirements(specification)
    marked = read_key_special(specification)
    if marked is None:
        marked = read_key_special(CURRENT_SPECIFICATION) or {}
        print(f"exigences : annexe « {KEY_SPECIAL_ANNEX} » absente de la spécification livrée, prise dans "
              "documentation/")
    unknown_marked = sorted(set(marked) - {number for number, _, _, _ in requirements})
    if unknown_marked:
        print(f"exigences : exigences clés ou spéciales absentes de cette version : {', '.join(unknown_marked)}")
    unknown = sorted({family for _, family, _, _ in requirements} - set(TOME_OF))
    if unknown:
        raise SystemExit(f"familles d'exigences sans tome : {', '.join(unknown)} — compléter TOMES")
    no_method = [number for number, _, _, method in requirements if method not in IADT]
    by_tome = {tome: [] for tome in TOMES}
    for number, family, title, method in requirements:
        iadt = IADT.get(method, "")
        key, special = marked.get(number, (False, False))
        by_tome[TOME_OF[family]].append([number, title, release, release, iadt, MOC.get(iadt, ""), PLATFORM,
                                         "oui" if key else "non", "oui" if special else "non"])
    for tome, rows in by_tome.items():
        book = openpyxl.Workbook()
        sheet = book.active
        sheet.title = "Exigences"
        sheet.append(REQUIREMENT_HEADERS)
        for row in rows:
            sheet.append(row)
        for cell in sheet[1]:
            cell.font = Font(bold=True)
        for column, width in zip("ABCDEFGHI", (22, 60, 12, 12, 6, 8, 12, 6, 8)):
            sheet.column_dimensions[column].width = width
        sheet.freeze_panes = "A2"
        book.properties.creator = book.properties.lastModifiedBy = "Simone & Marcel Software"
        book.save(folder / f"exigences-{tome}.xlsx")
    print(f"exigences : {len(requirements)} exigences en {len(TOMES)} tomes, "
          f"{sum(k for k, _ in marked.values())} clés et {sum(s for _, s in marked.values())} spéciales"
          + (f" ; sans méthode de vérification reconnue : {', '.join(no_method)}" if no_method else ""))


# ---------------------------------------------------------------------- #
# STDHL
# ---------------------------------------------------------------------- #

def test_blocks(test_book):
    """Les fiches du cahier de test, révisions acceptées : {test: (fichier de test, [éléments du corps])}, et le
    début et la fin du document. Une fiche va de son titre au titre suivant. Exigence : NXV_CONC_REQ_043."""
    head, elements, tail = body_elements(accept_revisions(document_xml(test_book)))
    section = tail if "<w:sectPr" in tail else ""
    if not section:   # les propriétés de la dernière section sont le dernier élément du corps
        section = next((e for e in reversed(elements) if e.startswith("<w:sectPr")), "")
    blocks, current = {}, None
    for element in elements:
        if element.startswith("<w:p") and not element.startswith("<w:pPr"):
            heading = TEST_HEADING.match(text_of(element))
            if heading:
                current = heading.group(1)
                blocks[current] = ["", [element]]
                continue
            if HEADING_STYLE.match(style_of(element)):
                current = None
                continue
            source = re.match(r"\s*Fichier\s*:\s*(tests/\S+\.py)", text_of(element))
            if current and source:
                blocks[current][0] = source.group(1)
        if current:
            blocks[current][1].append(element)
    return blocks, head, section


def write_stdhl(folder, test_book):
    """Un STDHL de format 1 par test : le paquet du cahier de test, avec la seule fiche du test dans le corps.
    Renvoie {fichier de test: test}. Exigence : NXV_CONC_REQ_044."""
    blocks, head, section = test_blocks(test_book)
    with zipfile.ZipFile(test_book) as archive:
        parts = {info: archive.read(info.filename) for info in archive.infolist()}
    for test, (_, elements) in blocks.items():
        if section and section.startswith("<w:sectPr"):
            body = "".join(elements) + section
        else:
            body = "".join(elements)
        xml = head + body + "</w:body></w:document>"
        with zipfile.ZipFile(folder / f"{test}.docx", "w", zipfile.ZIP_DEFLATED) as archive:
            for info, content in parts.items():
                archive.writestr(info, xml.encode("utf-8") if info.filename == "word/document.xml" else content)
    missing = [test for test, (source, _) in blocks.items() if not source]
    print(f"stdhl : {len(blocks)} STDHL" + (f" ; sans ligne « Fichier : » : {', '.join(missing)}" if missing else ""))
    return {source: test for test, (source, _) in blocks.items() if source}


# ---------------------------------------------------------------------- #
# Résultats
# ---------------------------------------------------------------------- #

def read_report(path):
    """Les tests du rapport d'exécution : {fichier de test: [(fonction, [exigences], cas, résultat)]}.
    Exigence : NXV_CONC_REQ_028."""
    page = path.read_text(encoding="utf-8")
    pieces = re.split(r'<h2 id="fichier-\d+">(.*?)</h2>', page)
    found = {}
    for source, part in zip(pieces[1::2], pieces[2::2]):
        table = part.split("</table>", 1)[0]
        tests = []
        for row in re.findall(r"<tr>(.*?)</tr>", table, re.S):
            cells = [html.unescape(re.sub(r"<[^>]+>", "", c)).strip()
                     for c in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S)]
            if len(cells) == 5:
                function, _, numbers, cases, result = cells
                tests.append((function, re.findall(REQUIREMENT_REGEX, numbers), int(cases or 1), result))
        found[html.unescape(source).strip()] = tests
    return found


def write_results(folder, version, tests_of_file, report):
    """Le fichier de résultats : une suite par test TU_, un test case par fonction de test, une étape par cas.
    Exigence : NXV_CONC_REQ_044."""

    def properties(**values):
        """Un bloc de propriétés."""
        listed = "".join(f"<Property name={quoteattr(k)}>{escape(v)}</Property>" for k, v in values.items())
        return f"<Properties>{listed}</Properties>"

    suites, unknown, counts = [], [], {}
    for source, tests in read_report(report).items():
        test = tests_of_file.get(source)
        if not test:
            unknown.append(source)
            continue
        cases = []
        for function, numbers, count, result in tests:
            value = RESULTS.get(result, "NOT RUN")
            counts[value] = counts.get(value, 0) + 1
            steps = "".join(f"<TestStep>{properties(RunResult=value)}</TestStep>" for _ in range(count))
            cases.append(f"<TestCase>{properties(Title=function, VerifiedRequirements=', '.join(numbers))}"
                         f"{steps}</TestCase>")
        suites.append(f"<TestSuite name={quoteattr(test)}>{''.join(cases)}</TestSuite>")
    content = '<?xml version="1.0" encoding="utf-8"?>\n<Campaign>' + "\n".join(suites) + "</Campaign>\n"
    (folder / f"resultats-tests-unitaires-{version}.xml").write_text(content, encoding="utf-8")
    print(f"fiches : {len(suites)} tests, " + ", ".join(f"{n} {k}" for k, n in sorted(counts.items()))
          + (f" ; fichiers du rapport absents du cahier de test : {', '.join(unknown)}" if unknown else ""))


# ---------------------------------------------------------------------- #

def main():
    """Écrit les fichiers de référence du suivi, à partir de l'installeur de la version, puis affiche les réglages
    de la base de suivi. Exigences : NXV_CONC_REQ_044, NXV_CONC_REQ_046."""
    version = sys.argv[1] if len(sys.argv) > 1 else json.loads(LAST_DELIVERY.read_text(encoding="utf-8"))["version"]
    out = HERE / f"import-{version}"
    folders = {name: out / name for name in ("exigences", "stdhl", "fiches", "faits-techniques")}
    for folder in folders.values():
        if folder.exists():
            shutil.rmtree(folder)   # fichiers produits par ce script seulement
        folder.mkdir(parents=True)
    installer = INSTALLERS / f"installeur-nexus-v-{version}.pyz"
    if not installer.exists():
        raise SystemExit(f"installeur de la version {version} absent : {installer}")
    print(f"Suivi de NEXUS-V {version}, sources lues dans {installer.name}, fichiers dans {out}")
    with tempfile.TemporaryDirectory() as temporary, zipfile.ZipFile(installer) as archive:
        sources = {}
        for name, member in SOURCES.items():
            sources[name] = Path(temporary) / Path(member).name
            sources[name].write_bytes(archive.read(member))
        write_requirements(folders["exigences"], RELEASE, sources["specification"])
        tests_of_file = write_stdhl(folders["stdhl"], sources["test_book"])
        write_results(folders["fiches"], version, tests_of_file, sources["report"])
        print("faits techniques : ", end="")
        generer_faits_techniques.main(sources["state"],
                                      folders["faits-techniques"] / generer_faits_techniques.OUT.name)
    print(f"""
Réglages de la base de suivi (Configuration), à saisir une fois :
  Général : release {RELEASE} ; plateforme de niveau système {PLATFORM} ;
            Plan d'acceptation et Robot décochés (NEXUS-V n'en a pas) ;
            exigences clés et spéciales utilisées
  Exigences : format des ID {REQUIREMENT_REGEX}
  STDHL : format des fiches {FICHE_REGEX}
  Tomes : {', '.join(TOMES)}
Import : chaque classeur exigences-<tome>.xlsx dans son tome, puis les STDHL, le fichier de résultats et le
classeur de faits techniques.""")


if __name__ == "__main__":
    main()
