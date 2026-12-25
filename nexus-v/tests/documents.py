#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""De petits documents d'essai fabriqués en mémoire pour les tests unitaires : classeurs d'exigences, de
justificatifs et de faits techniques, documents Word
(plan d'acceptation, STDHL des deux formats), fiche Robot et fichier de résultats XML.

Chaque fonction renvoie les octets du fichier, comme un import les reçoit. Aucun fichier du projet n'est lu.

Exigence : NXV_CONC_REQ_033.
"""
import io
import zipfile
from xml.sax.saxutils import escape, quoteattr

import openpyxl

WORD_NAMESPACE = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
REQUIREMENT_HEADERS = ("ID", "Titre", "Specification releases", "Validation releases", "IADT", "MOC", "Délégation",
                       "Clé", "Spéciale")
PLAN_HEADERS = ("Exigence", "Méthode", "IADT", "MOC", "Délégation", "Validation")
JUSTIF_HEADERS = ("ID", "Méthode", "Référence", "Conclusion", "Date")
FAIT_HEADERS = ("Numéro", "Description", "Sévérité", "Exigences")
STDHL_HEADERS = ("Description du test", "Résultat attendu", "Exigences associées")


def workbook(*sheets):
    """Un classeur Excel : des feuilles (nom, lignes)."""
    book = openpyxl.Workbook()
    book.remove(book.active)
    for name, rows in sheets:
        sheet = book.create_sheet(name)
        for row in rows:
            sheet.append(list(row))
    buffer = io.BytesIO()
    book.save(buffer)
    return buffer.getvalue()


def requirement_row(number, title="Titre", releases="A", validation="A", iadt="T", moc="MOC4", delegation="TOP", key="",
                    special=""):
    """Une ligne du classeur d'exigences, dans l'ordre de REQUIREMENT_HEADERS."""
    return number, title, releases, validation, iadt, moc, delegation, key, special


def requirements_file(*rows):
    """Un classeur d'exigences d'une feuille ; chaque ligne vient de requirement_row."""
    return workbook(("Exigences", [REQUIREMENT_HEADERS, *rows]))


def justif_row(number, method="Analyse", reference="DOC-1", conclusion="conforme", date="01/12/2026"):
    """Une ligne du classeur de justificatifs, dans l'ordre de JUSTIF_HEADERS."""
    return number, method, reference, conclusion, date


def justifs_file(*rows):
    """Un classeur de justificatifs d'une feuille ; chaque ligne vient de justif_row."""
    return workbook(("Justificatifs", [JUSTIF_HEADERS, *rows]))


def fait_row(number, description="Panne", requirements="", severity="Majeur"):
    """Une ligne du classeur de faits techniques, dans l'ordre de FAIT_HEADERS."""
    return number, description, severity, requirements


def faits_file(*rows):
    """Un classeur de faits techniques d'une feuille ; chaque ligne vient de fait_row."""
    return workbook(("Faits techniques", [FAIT_HEADERS, *rows]))


class Item(str):
    """Un paragraphe Word qui est un élément de liste."""


def _paragraph(text):
    """Le XML d'un paragraphe Word."""
    properties = '<w:pPr><w:numPr><w:numId w:val="1"/></w:numPr></w:pPr>' if isinstance(text, Item) else ""
    return f'<w:p>{properties}<w:r><w:t xml:space="preserve">{escape(str(text))}</w:t></w:r></w:p>'


def word(*blocks):
    """Un document Word : un texte est un paragraphe, une liste de lignes est un tableau."""
    body = ""
    for block in blocks:
        if isinstance(block, str):
            body += _paragraph(block)
            continue
        lines = ("".join(f"<w:tc>{_paragraph(cell)}</w:tc>" for cell in line) for line in block)
        body += "<w:tbl>" + "".join(f"<w:tr>{line}</w:tr>" for line in lines) + "</w:tbl>"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml",
                         f'<w:document xmlns:w="{WORD_NAMESPACE}"><w:body>{body}</w:body></w:document>')
    return buffer.getvalue()


def plan_row(number, iadt="T", moc="MOC4", delegation="TOP", validation="à qualifier"):
    """Une ligne d'un tableau de plan, dans l'ordre de PLAN_HEADERS."""
    return number, "Essai", iadt, moc, delegation, validation


def plan_file(*rows):
    """Un plan d'acceptation d'un tableau ; chaque ligne vient de plan_row."""
    return word([PLAN_HEADERS, *rows])


def stdhl_file(tests):
    """Un STDHL de format 1 : pour chaque test, son titre puis un tableau d'une ligne par exigence."""
    blocks = []
    for test, numbers in tests.items():
        blocks += [test, [STDHL_HEADERS, *(("Action", "Attendu", number) for number in numbers)]]
    return word(*blocks)


def single_stdhl_file(tests):
    """Un STDHL de format 2 : {test: (exigences associées, {numéro de test case: exigences citées})}."""
    blocks = ["Introduction du document"]
    for test, (listed, cases) in tests.items():
        blocks += [f"{test} : Titre du test", "Exigences associées :", *map(Item, listed)]
        for number, cited in cases.items():
            blocks += [f"TEST CASE #{number}", *(f"Phase qui vérifie {i}" for i in cited)]
    return word(*blocks)


def robot_file(cases, variables=None, declared=None):
    """Une fiche Robot : {test case: exigences qu'il code (paramètre requirements=)} et ses variables {nom: valeur}.
    Les exigences déclarées dans la documentation de *** Settings *** sont `declared`, et par défaut toutes celles
    des test cases."""
    if declared is None:
        declared = ", ".join(c for c in cases.values() if c.strip())
    lines = ["*** Settings ***", f"Documentation    @title: essai", f"...    @requirements: {declared}",
             "*** Variables ***", *(f"${{{name}}}    {value}" for name, value in (variables or {}).items()),
             "*** Test Cases ***"]
    for name, coded in cases.items():
        lines += [name, f"    Log    essai    requirements={coded}" if coded.strip() else "    Log    essai"]
    return "\n".join(lines).encode("utf-8")


def results_file(*cases):
    """Un fichier de résultats XML : (test, test case, [exigences], [résultat de chaque étape])."""
    def block(**values):
        """Un bloc de propriétés."""
        listed = "".join(f"<Property name={quoteattr(k)}>{escape(v)}</Property>" for k, v in values.items())
        return f"<Properties>{listed}</Properties>"

    suites = {}
    for test, case, numbers, steps in cases:
        runs = "".join(f"<TestStep>{block(RunResult=result)}</TestStep>" for result in steps)
        title = {"Title": case} if case else {}
        suites.setdefault(test, []).append(
            f"<TestCase>{block(**title, VerifiedRequirements=', '.join(numbers))}{runs}</TestCase>")
    content = "".join(f"<TestSuite name={quoteattr(t)}>{''.join(found)}</TestSuite>" for t, found in suites.items())
    return f"<Campaign>{content}</Campaign>".encode("utf-8")
