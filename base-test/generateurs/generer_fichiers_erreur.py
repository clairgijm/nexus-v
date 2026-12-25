"""Fichiers erronés pour essayer la vérification avant import (loupe de chaque boîte) et le rapport de rejet : un
fichier par erreur, pour chaque type de fichier (exigences, plans, STDHL, fichiers de résultats, justificatifs, faits
techniques).

Ils partent du jeu de test (generer_base_test.py) : à vérifier sur une base où le scénario de couverture partielle est
importé (exigences des 10 tomes, plans, STDHL par tome, fiches de fiches/plateformes). Écrit dans erreurs/<type>/, avec
erreurs/LISEZMOI.html, qui donne pour chaque fichier l'erreur, sa sévérité et le message attendu dans le rapport, et
erreurs/cas.json, que verifier_fichiers_erreur.py relit pour vérifier chaque rapport. Seuls les fichiers de la
génération précédente sont retirés (generateurs/fichiers-produits-erreurs.json) : ceux ajoutés à la main restent.

Usage (depuis nexus-v/programme) : python ../../base-test/generateurs/generer_fichiers_erreur.py ../../base-test

Exigence : NXV_JEU_REQ_016.
"""
import json
import re
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import openpyxl

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))   # lisezmoi.py et classeur_fixe.py, à côté de ce script
from lisezmoi import write_html
from classeur_fixe import save_workbook
from fichiers_produits import ProducedFiles
from donnees.configuration import Configuration
from donnees.requirements_db import RequirementsDatabase
from donnees.stdhl_db import StdhlDatabase

BASE = Path(sys.argv[1])
OUT = BASE / "erreurs"
produced = ProducedFiles(BASE, "fichiers-produits-erreurs.json")
SKELETON = BASE / "stdhl" / "2026-11-11-STDHL-template2.docx"
# La configuration par défaut du programme (config_default.json), lue dans un dossier temporaire : aucune base n'est
# lue ni touchée, et le jeu de test ne dépend pas des réglages d'une base.
_config_copy = Path(tempfile.mkdtemp()) / "config.json"
cfg = Configuration(_config_copy)   # lecture seule
RELEASE, SYSTEM = "A", "TOP"
HEADER_REQ = ["ID", "Titre de l'exigence", "Specification releases", "IADT", "MOC", "Délégation", "Validation releases",
              "Clé", "Spéciale"]
HEADER_PLAN = ["Exigence", "Méthodes de test V&V", "IADT", "MOC", "Délégation", "Validation"]
HEADER_STDHL = ["Description du test", "Résultat attendu", "Exigences associées"]
PLAN_TEXT = {"to_qualify": cfg.get("plan_validation_to_qualify"), "qualified": cfg.get("plan_validation_qualified"),
             "out_of_scope": cfg.get("plan_validation_out_of_scope")}
CASES = []   # (type, fichier, erreur, sévérité, [textes attendus dans le rapport], plateforme)


def case(kind, name, what, severity, expected, platform=""):
    """Un fichier erroné : `expected`, les messages attendus dans le rapport, chacun avec la sévérité `severity` ou
    donné comme (message, sévérité).
    Exigences : NXV_JEU_REQ_016, NXV_JEU_REQ_017."""
    pairs = [list(e) if isinstance(e, tuple) else [e, severity] for e in expected]
    CASES.append({"type": kind, "file": f"{kind}/{name}", "what": what, "severity": severity,
                  "expected": pairs, "platform": platform})


# ====================================================================== données du jeu de test
def rows_of(k):
    """Les lignes du fichier d'exigences de tomek, telles qu'écrites (une valeur par colonne de HEADER_REQ)."""
    ws = openpyxl.load_workbook(BASE / "exigences" / f"2026-01-01-tome{k}.xlsx").active
    return [list(r) for r in ws.iter_rows(min_row=2, values_only=True)]


def imported(k):
    """Les exigences importées de tomek : {id, title, iadt, moc, delegation, state}."""
    data = RequirementsDatabase.read_excel((BASE / "exigences" / f"2026-01-01-tome{k}.xlsx").read_bytes(), None, cfg)
    out = []
    for r in data["requirements"]:
        if RELEASE not in [x.upper() for x in r.get("releases", [])]:
            continue
        out.append({"id": r["id"], "title": r["title"], "iadt": r["iadt"], "moc": r["moc"],
                    "delegation": r["delegation"] or "",
                    "state": RequirementsDatabase.validation_state(r.get("validation_releases", []), RELEASE)})
    return out


def stdhl_tests(k):
    """Les tests du STDHL de tomek : {test: [exigences]}."""
    name = f"2026-01-01_TEST_STDHL_TOME{k}_rev1.docx"
    data = StdhlDatabase.read_docx((BASE / "stdhl" / "perTome" / name).read_bytes(), name, cfg)
    tests = {}
    for r in data["rows"]:
        for i in r["requirements"]:
            if i not in tests.setdefault(r["fiche"], []):
                tests[r["fiche"]].append(i)
    return tests


ROWS1, REQS1, REQS2 = rows_of(1), imported(1), imported(2)
TOP1 = [r for r in REQS1 if r["delegation"] == SYSTEM and r["state"] == "to_qualify"]
OTHER1 = [r for r in REQS1 if r["delegation"] not in (SYSTEM, "") and r["state"] == "to_qualify"]
TESTS1 = stdhl_tests(1)
CITED1 = {i for ids in TESTS1.values() for i in ids}
UNCITED_TOP1 = [r for r in TOP1 if r["id"] not in CITED1]


# ====================================================================== écriture
def write_xlsx(name, header, rows, sheets=None, kind="exigences", title="Exigences"):
    """Un classeur d'une feuille `title`, dans le dossier `kind` ; `sheets` : feuilles de notes ajoutées."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = title
    ws.append(header)
    for r in rows:
        ws.append(r)
    for title in sheets or []:
        wb.create_sheet(title).append(["Notes"])
    path = produced.add(OUT / kind / name)
    save_workbook(wb, path)


def p(text, style=""):
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def table(rows, width=1600):
    border = '<w:{0} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    borders = "".join(border.format(b) for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
    grid = "".join(f'<w:gridCol w:w="{width}"/>' for _ in rows[0])
    body = "".join("<w:tr>" + "".join(f"<w:tc>{p(c)}</w:tc>" for c in r) + "</w:tr>" for r in rows)
    return (f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>{borders}</w:tblBorders></w:tblPr>'
            f"<w:tblGrid>{grid}</w:tblGrid>{body}</w:tbl>")


def write_docx(path, body):
    produced.add(path)
    with zipfile.ZipFile(SKELETON) as z, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as w:
        for info in z.infolist():
            data = z.read(info.filename)
            if info.filename == "word/document.xml":
                x = data.decode("utf-8")
                a, b = x.index("<w:body>") + len("<w:body>"), x.rindex("<w:sectPr")
                x = x[:a] + "".join(body) + x[b:]
                data = re.sub(r"<w:pgSz [^>]*/>", '<w:pgSz w:w="11906" w:h="16838" w:code="9"/>', x).encode("utf-8")
            w.writestr(info, data)


# Le style Titre3 du gabarit met son texte hors de la page : chaque titre de test du format 2 l'annule (comme dans
# generer_base_test.py).
TITLE3_FIX = ('<w:tabs><w:tab w:val="clear" w:pos="12137"/><w:tab w:val="num" w:pos="1080"/></w:tabs>'
              '<w:ind w:left="0" w:firstLine="0"/>')


def title3(text):
    return f'<w:p><w:pPr><w:pStyle w:val="Titre3"/>{TITLE3_FIX}</w:pPr><w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def write_stdhl2(name, tests):
    """Un STDHL au format 2 (un document pour tous les STDHL) : chaque test {nom: (exigences associées, [exigences de
    chaque test case])}, un titre « nom : titre », sa liste « Exigences associées », puis ses test cases, une phase par
    exigence."""
    body = [p("STDHL — fichier erroné (format 2)", "Titre"), p("Description des tests", "Titre1")]
    for test, (listed, cases) in tests.items():
        body += [title3(f"{test} : vérification"), p("Exigences associées :")]
        body += [p(i, "Paragraphedeliste") for i in listed]
        body.append(p("DESCRIPTION DE LA FICHE DE TEST"))
        for c, ids in enumerate(cases, 1):
            body.append(p(f"TEST CASE#{c} : cas {c}"))
            body += [p(f"Phase {k} : vérifier {i}", "Paragraphedeliste") for k, i in enumerate(ids, 1)]
    write_docx(OUT / "stdhl" / name, body)


def plan_row(r, **change):
    r = {**r, **change}
    return [f"{r['id']} {r['title']}", f"V&V [{r['delegation']}]", r["iadt"], r["moc"], r["delegation"],
            PLAN_TEXT[r["state"]]]


def write_plan(name, rows, header=HEADER_PLAN, second=None):
    """Un plan : un tableau ; `second` : (en-tête, lignes) d'un second tableau."""
    body = [p("Plan d'acceptation TOME1", "Titre"), p("TOME1 — release A", "Titre2"), table([header] + rows)]
    if second:
        body += [p("Suite du plan", "Titre2"), table([second[0]] + second[1])]
    write_docx(OUT / "plans" / name, body)


def write_stdhl(name, tests, header=HEADER_STDHL, orphan=None):
    body = [p("STDHL — fichier erroné", "Titre"), p("Description des tests", "Titre1")]
    if orphan:
        body += [p("TEST CASE#1 : tableau placé avant tout test"),
                 table([header] + [["Vérifier l'exigence", "Conforme", i] for i in orphan], 3000)]
    for test, ids in tests.items():
        body += [p(test, "Titre2"), p("Procédure de test", "Titre3"), p("TEST CASE#1 : cas 1"),
                 table([header] + [[f"Vérifier {i}", "Conforme à l'exigence", i] for i in ids], 3000)]
    write_docx(OUT / "stdhl" / name, body)


def write_campaign(name, tests, raw=None):
    """tests : {test: [(titre du test case, [exigences], résultat PASSED | FAILED | "")]}."""
    path = produced.add(OUT / "fiches" / name)
    if raw is not None:
        path.write_text(raw, encoding="utf-8")
        return
    prop = lambda n, v="": f'<Property name="{n}">{escape(v)}</Property>' if v else f'<Property name="{n}"/>'
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<Project name="erreurs"><Tcr><Campaign name="Roadmap A">',
           "<TestSuites>"]
    uid = 0
    for test, cases in tests.items():
        out.append(f'<TestSuite name="{escape(test)}"><Properties>{prop("Title", test)}</Properties><TestCases>')
        for title, ids, result in cases:
            uid += 1
            out.append(f'<TestCase uid="{uid}"><Properties>{prop("Title", title)}</Properties><TestSteps>')
            for i in ids:
                uid += 1
                out.append(f'<TestStep uid="{uid}"><Properties>{prop("VerifiedRequirements", i)}'
                           f'{prop("RunResult", result)}</Properties></TestStep>')
            out.append("</TestSteps></TestCase>")
        out.append("</TestCases></TestSuite>")
    out += ["</TestSuites></Campaign></Tcr></Project>"]
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


# ====================================================================== cas
produced.clear()

# ---------------- exigences (vérifiées sur la base : le tome cible est celui qui a le plus de leurs exigences)
write_xlsx("2026-03-01-erreur-entetes.xlsx", [h if h != "Délégation" else "Plateforme" for h in HEADER_REQ], ROWS1)
case("exigences", "2026-03-01-erreur-entetes.xlsx", "colonne « Délégation » renommée « Plateforme »", "Bloquant",
     ["en-tête non conforme"])
write_xlsx("2026-03-01-erreur-sans-release-a.xlsx", HEADER_REQ, [r[:2] + ["B, C"] + r[3:] for r in ROWS1])
case("exigences", "2026-03-01-erreur-sans-release-a.xlsx", "aucune ligne n'a la release A dans « Specification "
     "releases »", "Bloquant", ["aucune exigence en release A"])
rows = [list(r) for r in ROWS1]
for r in rows[:5]:
    r[2] = "C"
rows[5][0], rows[6][0] = "SSS_TOME1_REQ_A06", "SSS-TOME1-007"
write_xlsx("2026-03-01-erreur-hors-release.xlsx", HEADER_REQ, rows)
case("exigences", "2026-03-01-erreur-hors-release.xlsx", "5 lignes sans la release A, 2 numéros hors format",
     "Ignoré", ["hors de la release", "hors du format des exigences"])
rows = [list(r) for r in ROWS1]
rows.insert(3, [rows[2][0], rows[2][1] + " (version 2)"] + rows[2][2:])
write_xlsx("2026-03-01-erreur-doublon.xlsx", HEADER_REQ, rows)
case("exigences", "2026-03-01-erreur-doublon.xlsx", f"{rows[2][0]} sur deux lignes, avec deux titres", "À régler",
     ["présente sur plusieurs lignes"])
rows = [list(r) for r in ROWS1]
for r in rows[:3]:
    r[5] = "PLT99_N-1"
write_xlsx("2026-03-01-erreur-plateforme.xlsx", HEADER_REQ, rows)
case("exigences", "2026-03-01-erreur-plateforme.xlsx", "3 exigences déléguées à PLT99_N-1, absente de la "
     "configuration", "À vérifier", ["nouvelle plateforme à ajouter : PLT99_N-1"])
rows = [list(r) for r in ROWS1]
for r in rows[:3]:
    r[1] = ""
write_xlsx("2026-03-01-erreur-sans-titre.xlsx", HEADER_REQ, rows)
case("exigences", "2026-03-01-erreur-sans-titre.xlsx", "3 exigences sans titre", "Ignoré", ["sans titre"])
rows = [list(r) for r in ROWS1]
first = next(n for n, r in enumerate(rows) if "A" in str(r[2]))
rows[first][3], rows[first][4] = "I", "MOC4"
rows[first + 1][3] = "Z"
rows[first + 2][5] = ""
write_xlsx("2026-03-01-erreur-reference.xlsx", HEADER_REQ, rows)
case("exigences", "2026-03-01-erreur-reference.xlsx", "MOC4 pour l'IADT I (attendu MOC7), IADT « Z » inconnu, "
     "délégation vide", "Bloquant", ["référence des exigences", "non attendu pour l'IADT", "délégation vide"])
rows = [list(r) for r in ROWS1]
first = next(n for n, r in enumerate(rows) if "A" in str(r[2]))
rows[first][3] = ""
rows[first + 1][4] = ""
write_xlsx("2026-03-01-erreur-reference-vide.xlsx", HEADER_REQ, rows)
case("exigences", "2026-03-01-erreur-reference-vide.xlsx", "un IADT vide et un MOC vide (tous deux obligatoires)",
     "Bloquant", ["IADT vide", "MOC vide"])
rows2 = rows_of(2)
write_xlsx("2026-03-01-erreur-deux-tomes.xlsx", HEADER_REQ, ROWS1 + [r for r in rows2 if "A" in str(r[2])][:5])
case("exigences", "2026-03-01-erreur-deux-tomes.xlsx", "les exigences de tome1 et 5 exigences de tome2 : un fichier "
     "d'exigences ne porte qu'un tome", "Bloquant", ["exigences de 2 tomes"])
rows = [list(r) for r in ROWS1 if "A" in str(r[2])]
for r in rows[:3]:
    r[1] = r[1].replace(" doit ", " devra ")
removed = [r[0] for r in rows[-4:]]
write_xlsx("2026-03-01-erreur-modifications.xlsx", HEADER_REQ, rows[:-4])
case("exigences", "2026-03-01-erreur-modifications.xlsx", f"3 titres changés, 4 exigences retirées "
     f"({', '.join(removed)})", "À vérifier", [("absente", "À vérifier"), ("titre modifié", "Information")])
write_xlsx("2026-03-01-erreur-deux-feuilles.xlsx", HEADER_REQ, ROWS1, sheets=["Notes"])
case("exigences", "2026-03-01-erreur-deux-feuilles.xlsx", "classeur de deux feuilles (Exigences, Notes)",
     "Information", ["classeur de 2 feuilles"])

# ---------------- plans (tome1 ; le tome est celui des exigences citées)
write_plan("2026-03-01_PA_TOME1_A-erreur-entetes.docx", [plan_row(r) for r in REQS1],
           header=["Numéro"] + HEADER_PLAN[1:])
case("plans", "2026-03-01_PA_TOME1_A-erreur-entetes.docx", "en-tête « Exigence » renommé « Numéro »", "Bloquant",
     ["aucun tableau de plan trouvé"])
write_plan("2026-03-01_PA_TOME1_A-erreur-incomplet.docx", [plan_row(r) for r in REQS1[:-5]],
           second=(HEADER_PLAN[:5], [plan_row(r)[:5] for r in REQS1[-5:]]))
case("plans", "2026-03-01_PA_TOME1_A-erreur-incomplet.docx", "un second tableau, sans colonne Validation, porte les "
     "5 dernières exigences", "Bloquant", ["tableau de plan incomplet"])
write_plan("2026-03-01_PA_TOME1_A-erreur-inconnues.docx",
           [plan_row({**r, "id": r["id"].replace("_REQ_", "_REQ_9")}) for r in REQS1[:10]])
case("plans", "2026-03-01_PA_TOME1_A-erreur-inconnues.docx", "10 numéros qui ne sont pas dans la base", "Bloquant",
     ["aucune exigence du plan n'est dans la base"])
changed = {r["id"] for r in REQS1[:3]}
write_plan("2026-03-01_PA_TOME1_A-erreur-valeurs.docx",
           [plan_row(r, iadt="I" if r["iadt"] != "I" else "T", moc="MOC7" if r["iadt"] != "I" else "MOC4")
            if r["id"] in changed else plan_row(r) for r in REQS1])
case("plans", "2026-03-01_PA_TOME1_A-erreur-valeurs.docx", f"IADT et MOC changés pour {', '.join(sorted(changed))}",
     "Bloquant", ["IADT différente"])
write_plan("2026-03-01_PA_TOME1_A-erreur-absentes.docx", [plan_row(r) for r in REQS1[:-4]])
case("plans", "2026-03-01_PA_TOME1_A-erreur-absentes.docx", "4 exigences du tome absentes du plan", "Bloquant",
     ["absente"])
write_plan("2026-03-01_PA_TOME1_A-erreur-doublon.docx", [plan_row(r) for r in REQS1] + [plan_row(REQS1[0])])
case("plans", "2026-03-01_PA_TOME1_A-erreur-doublon.docx", f"{REQS1[0]['id']} sur deux lignes, avec les mêmes valeurs",
     "Bloquant", ["plus d'une fois dans le plan"])
write_plan("2026-03-01_PA_TOME1_A-erreur-autre-tome.docx", [plan_row(r) for r in REQS1 + REQS2[:3]])
case("plans", "2026-03-01_PA_TOME1_A-erreur-autre-tome.docx", "les exigences de tome1 et 3 exigences de tome2",
     "Bloquant", ["d'un autre tome que"])

# ---------------- STDHL (format 1)
# Les fichiers d'erreur qui partent du STDHL de tome1 importé en sont des révisions : rangés chacun dans un sous-dossier,
# ils portent le nom du STDHL importé (LOADED1) et le remplacent ; le rapport ne porte alors que sur leur erreur.
LOADED1 = "2026-01-01_TEST_STDHL_TOME1_rev1.docx"
first_test = next(iter(TESTS1))
write_stdhl("2026-03-01_STDHL_ERREUR-entetes_rev1.docx", TESTS1,
            header=["Description du test", "Résultat attendu", "Exigences"])
case("stdhl", "2026-03-01_STDHL_ERREUR-entetes_rev1.docx", "en-tête « Exigences associées » renommé « Exigences »",
     "Bloquant", ["aucun tableau STDHL valide"])
write_stdhl(f"inconnues/{LOADED1}",
            {**TESTS1, first_test: TESTS1[first_test] + ["SSS_TOME1_REQ_990", "SSS_TOME1_REQ_991"]})
case("stdhl", f"inconnues/{LOADED1}", "révision du STDHL de tome1 : 2 exigences absentes de la base "
     "(SSS_TOME1_REQ_990, 991)", "Bloquant", ["exigences inconnues"])
write_stdhl(f"plateforme/{LOADED1}",
            {**TESTS1, first_test: TESTS1[first_test] + [r["id"] for r in OTHER1[:2]]})
case("stdhl", f"plateforme/{LOADED1}", f"révision du STDHL de tome1 : {', '.join(r['id'] for r in OTHER1[:2])} "
     f"déléguées à une autre plateforme que {SYSTEM}", "Bloquant", ["déléguées à une autre plateforme"])
write_stdhl(f"sans-test/{LOADED1}", {t: v for t, v in TESTS1.items() if t != first_test}, orphan=TESTS1[first_test])
case("stdhl", f"sans-test/{LOADED1}", f"révision du STDHL de tome1 : le tableau de {first_test} placé avant tout "
     "paragraphe SYS_", "À vérifier", ["sans test SYS_"])
moved = TESTS1[first_test][0]
write_stdhl(f"autre-test/{LOADED1}", {**{t: [i for i in v if i != moved] for t, v in TESTS1.items()},
                                      "SYS_COM_TOME1_950": [moved]})
case("stdhl", f"autre-test/{LOADED1}", f"révision du STDHL de tome1 : {moved} demandée pour un autre test "
     "(SYS_COM_TOME1_950)", "Information", ["test demandé modifié"])

# ---------------- STDHL (format 2)
ids = TESTS1[first_test][:3]
extra = next(r["id"] for r in TOP1 if all(r["id"] not in v for v in TESTS1.values()))
write_stdhl2(f"format2-ecart/{LOADED1}",
             {"SYS_ECART_TOME1_001": (ids[:-1] + [extra], [ids[:2], ids[2:]])})
case("stdhl", f"format2-ecart/{LOADED1}", f"format 2, à la place du STDHL de tome1 : la liste « Exigences associées » "
     f"omet {ids[-1]}, citée dans un test case, et ajoute {extra}, citée dans aucun test case", "Bloquant",
     ["absente des exigences associées", "citée dans aucun test case"])
# Le STDHL de tome1 au format 2 (chaque test : ses exigences dans la liste et dans un test case), avec une erreur dans
# son premier test. Options stdhl_skip_unknown et stdhl_skip_other_platform décochées : Bloquant ; cochées (défaut),
# ces exigences sont signalées (Dérogation) et non importées.
for folder, added, what, message in (
        ("format2-inconnue", ["SSS_TOME1_REQ_990"], "SSS_TOME1_REQ_990, absente de la base", "exigence inconnue"),
        ("format2-plateforme", [r["id"] for r in OTHER1[:2]],
         f"{', '.join(r['id'] for r in OTHER1[:2])}, déléguées à une autre plateforme que {SYSTEM}",
         "déléguées à une autre plateforme")):
    tests = {t: (v + added, [v + added]) if t == first_test else (v, [v]) for t, v in TESTS1.items()}
    write_stdhl2(f"{folder}/{LOADED1}", tests)
    case("stdhl", f"{folder}/{LOADED1}", f"format 2, à la place du STDHL de tome1 : le test {first_test} cite {what} "
         "(Dérogation et non importée si l'option de Configuration > STDHL est cochée)", "Bloquant", [message])

# ---------------- fiches Robot (syntaxe Robot Framework ; le test est le nom du fichier)
def write_robot(name, declared, calls, case_doc=""):
    """Une fiche Robot : `declared` après la balise @requirements: de la documentation de *** Settings *** (rien :
    pas de balise), un test case avec les appels `calls` (lignes sans décalage), et éventuellement une
    documentation de test case `case_doc`.
    Exigences : NXV_JEU_REQ_016, NXV_JEU_REQ_017."""
    settings = ["*** Settings ***", "Documentation    @title: fiche erronée"]
    if declared is not None:
        settings.append(f"...    @requirements: {declared}")
    body = ["*** Test Cases ***", "Cas erroné 1"]
    if case_doc:
        body.append(f"    [Documentation]    {case_doc}")
    body += [f"    {c}" for c in calls]
    produced.add(OUT / "robot" / name).write_text("\n".join(settings + body) + "\n", encoding="utf-8", newline="\n")


ROBOT_A, ROBOT_B = TOP1[0]["id"], TOP1[1]["id"]
write_robot("2026-03-01_SYS_ERREUR_ECART.robot", f"{ROBOT_A}, {ROBOT_B}",
            [f"Lancer le scénario nominal    requirements={ROBOT_A}"])
case("robot", "2026-03-01_SYS_ERREUR_ECART.robot", f"{ROBOT_B} déclarée dans la documentation, codée par aucun test "
     "case", "Bloquant", ["codée par aucun test case"])
write_robot("2026-03-01_SYS_ERREUR_NON_DECLAREE.robot", ROBOT_A,
            [f"Lancer le scénario nominal    requirements={ROBOT_A}", "Contrôler les journaux",
             f"...    requirements={ROBOT_B}    timeout=30"])
case("robot", "2026-03-01_SYS_ERREUR_NON_DECLAREE.robot", f"{ROBOT_B} codée sur une ligne de suite sans être dans la "
     "documentation", "Bloquant", ["absente de la documentation"])
write_robot("2026-03-01_SYS_ERREUR_ESPACES.robot", ROBOT_A, [f"Lancer le scénario nominal    requirements = {ROBOT_A}"])
case("robot", "2026-03-01_SYS_ERREUR_ESPACES.robot", "« requirements = » avec des espaces : pas un argument nommé pour "
     "Robot Framework, l'exigence n'est pas codée", "Bloquant", ["codée par aucun test case"])
write_robot("2026-03-01_SYS_ERREUR_ANCIEN_FORMAT.robot", None, ["Lancer le scénario nominal"],
            case_doc=f"@requirements: {ROBOT_A}")
case("robot", "2026-03-01_SYS_ERREUR_ANCIEN_FORMAT.robot", "ancien format : exigences dans la documentation du test "
     "case, qui n'est plus lue (importé)", "À vérifier", ["pas de balise", "aucune exigence déclarée"])
write_robot("2026-03-01_SYS_ERREUR_INCONNUE.robot", f"{ROBOT_A}, SSS_TOME1_REQ_990",
            [f"Lancer le scénario nominal    requirements={ROBOT_A},SSS_TOME1_REQ_990"])
case("robot", "2026-03-01_SYS_ERREUR_INCONNUE.robot", "SSS_TOME1_REQ_990, absente de la base", "Bloquant",
     ["exigence inconnue de la base"])
write_robot("2026-03-01_SYS_ERREUR_DELEGATION.robot", f"{ROBOT_A}, {OTHER1[0]['id']}",
            [f"Lancer le scénario nominal    requirements={ROBOT_A}, {OTHER1[0]['id']}"])
case("robot", "2026-03-01_SYS_ERREUR_DELEGATION.robot", f"{OTHER1[0]['id']}, déléguée à {OTHER1[0]['delegation']}",
     "Bloquant", ["déléguée à une autre plateforme"])

# ---------------- fichiers de résultats (format campagne)
write_campaign("2026-03-01_FE_ERREUR-xml_rev1.xml", {}, raw="<Project><Tcr><Campaign><TestSuites><TestSuite>\n")
case("fiches", "2026-03-01_FE_ERREUR-xml_rev1.xml", "XML mal formé (balises non fermées)", "Bloquant",
     ["XML mal formé"], SYSTEM)
write_campaign("2026-03-01_FE_ERREUR-sans-exigence_rev1.xml", {"SYS_COM_TOME1_001": [("TEST CASE#1 : cas 1", [], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-sans-exigence_rev1.xml", "aucune exigence citée", "Bloquant",
     ["aucun numéro d'exigence trouvé"], SYSTEM)
write_campaign("2026-03-01_FE_ERREUR-inconnues_rev1.xml",
               {first_test: [("TEST CASE#1 : cas 1", TESTS1[first_test][:2] + ["SSS_TOME1_REQ_990"], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-inconnues_rev1.xml", "SSS_TOME1_REQ_990, absente de la base", "Bloquant",
     ["absent de la base des exigences"], SYSTEM)
write_campaign("2026-03-01_FE_ERREUR-delegation_rev1.xml",
               {"ESSAI_PLT1_N-1_TOME1_950": [("TEST CASE#1 : cas 1", [r["id"] for r in TOP1[:2]], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-delegation_rev1.xml", f"fiche de PLT1_N-1 qui cite 2 exigences de {SYSTEM}",
     "Bloquant", ["déléguées à une autre plateforme"], "PLT1_N-1")
write_campaign("2026-03-01_FE_ERREUR-delegation-systeme_rev1.xml",
               {first_test: [("TEST CASE#1 : cas 1", TESTS1[first_test][:1] + [r["id"] for r in OTHER1[:2]], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-delegation-systeme_rev1.xml",
     f"fiche de {SYSTEM} qui cite 2 exigences d'autres plateformes", "Bloquant", ["déléguées à une autre plateforme"],
     SYSTEM)
plt1 = [r["id"] for r in OTHER1 if r["delegation"] == "PLT1_N-1"][:2]
write_campaign("2026-03-01_FE_ERREUR-inconnue-autre-plateforme_rev1.xml",
               {"ESSAI_PLT1_N-1_TOME1_951": [("TEST CASE#1 : cas 1", plt1 + ["SSS_TOME1_REQ_990"], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-inconnue-autre-plateforme_rev1.xml",
     "fiche de PLT1_N-1 qui cite SSS_TOME1_REQ_990, absente de la base", "Information",
     ["absent de la base des exigences", "ignorées"], "PLT1_N-1")
write_campaign("2026-03-01_FE_ERREUR-test-non-demande_rev1.xml",
               {"SYS_COM_TOME1_960": [("TEST CASE#1 : cas 1", TESTS1[first_test][:2], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-test-non-demande_rev1.xml", "test SYS_COM_TOME1_960, qu'aucun STDHL ne demande "
     "(importé)", "Information", ["qu'aucun STDHL ne demande, importé"], SYSTEM)
write_campaign("2026-03-01_FE_ERREUR-sans-titre_rev1.xml",
               {first_test: [("", TESTS1[first_test][:2], "PASSED"),
                             ("TEST CASE#2 : cas 2", TESTS1[first_test][:1], "PASSED")]})
case("fiches", "2026-03-01_FE_ERREUR-sans-titre_rev1.xml", "un test case sans titre", "Information",
     ["sans titre"], SYSTEM)
write_campaign("2026-03-01_FE_ERREUR-resultats_rev1.xml",
               {first_test: [("TEST CASE#1 : cas 1", TESTS1[first_test][:1], "FAILED"),
                             ("TEST CASE#2 : cas 2", TESTS1[first_test][1:2], "")]})
case("fiches", "2026-03-01_FE_ERREUR-resultats_rev1.xml", "un test case FAILED, un non exécuté", "Information",
     ["FAILED", "non exécuté"], SYSTEM)
if UNCITED_TOP1:
    write_campaign("2026-03-01_FE_ERREUR-hors-stdhl_rev1.xml",
                   {first_test: [("TEST CASE#1 : cas 1", [UNCITED_TOP1[0]["id"]], "PASSED")]})
    case("fiches", "2026-03-01_FE_ERREUR-hors-stdhl_rev1.xml", f"{UNCITED_TOP1[0]['id']}, de {SYSTEM}, citée par "
         "aucun STDHL", "Information", ["par aucun STDHL"], SYSTEM)

# ---------------- justificatifs et faits techniques (classeurs)
HEADER_JUSTIF = ["ID", "Méthode", "Référence", "Conclusion", "Date"]
HEADER_FACTS = ["Numéro", "Description", "Sévérité", "Exigences"]
BY_ANALYSIS = [r["id"] for r in REQS1 if r["iadt"] == "A" and r["state"] == "to_qualify"]
BY_TEST = [r["id"] for r in REQS1 if r["iadt"] == "T" and r["state"] == "to_qualify"]


def workbook_case(kind, name, rows, what, severity, expected, header=None):
    """Un classeur erroné de justificatifs ou de faits techniques, et son cas.
    Exigences : NXV_JEU_REQ_016, NXV_JEU_REQ_017."""
    justifs = kind == "justificatifs"
    write_xlsx(name, header or (HEADER_JUSTIF if justifs else HEADER_FACTS), rows, kind=kind,
               title="Justificatifs" if justifs else "Faits techniques")
    case(kind, name, what, severity, expected)


good = [BY_ANALYSIS[0], "Analyse", "NA-001", "conforme", "01/09/2026"]
workbook_case("justificatifs", "2026-03-01-erreur-entetes.xlsx", [good], "colonne « Référence » renommée « Document »",
              "Bloquant", ["en-tête non conforme"], ["ID", "Méthode", "Document", "Conclusion", "Date"])
workbook_case("justificatifs", "2026-03-01-erreur-valeurs.xlsx",
              [good, [BY_ANALYSIS[1], "Test", "NA-002", "peut-être", "31/02/2026"], [BY_ANALYSIS[2], "A", None, "conforme",
                                                                                    "01/09/2026"]],
              "méthode, conclusion et date non reconnues ; référence vide", "Bloquant",
              ["colonne « Méthode », valeur non reconnue", "colonne « Conclusion », valeur non reconnue",
               "colonne « Date », valeur non reconnue", "colonne « Référence » vide"])
workbook_case("justificatifs", "2026-03-01-erreur-inconnue.xlsx", [good, ["SSS_TOME1_REQ_990", *good[1:]]],
              "SSS_TOME1_REQ_990, absente de la base", "Bloquant", ["absent de la base des exigences"])
workbook_case("justificatifs", "2026-03-01-erreur-doublon.xlsx", [good, good], "même exigence et même référence sur deux "
              "lignes", "Bloquant", ["lignes"])
workbook_case("justificatifs", "2026-03-01-erreur-methode.xlsx",
              [[BY_ANALYSIS[0], "Inspection", *good[2:]], [BY_TEST[0], *good[1:]]],
              "un justificatif par Inspection pour une exigence par Analyse, un autre pour une exigence par Test "
              "(importés)", "À vérifier", ["n'a pas la méthode de son code IADT", "par Test ou Démonstration"])
workbook_case("faits-techniques", "2026-03-01-erreur-entetes.xlsx", [["FT-900", BY_TEST[0]]],
              "colonnes « Description » et « Sévérité » absentes", "Bloquant", ["en-tête non conforme"],
              ["Numéro", "Exigences"])
workbook_case("faits-techniques", "2026-03-01-erreur-numeros.xlsx",
              [["FT-900", "Panne", "Majeur", None], ["ft-900", "La même", "Majeur", None],
               [None, "Sans numéro", "Mineur", BY_TEST[0]]],
              "un numéro sur deux lignes, un autre vide", "Bloquant", ["colonne « Numéro » vide", "ft-900"])
workbook_case("faits-techniques", "2026-03-01-erreur-inconnue.xlsx",
              [["FT-900", "Panne", "Majeur", "SSS_TOME1_REQ_990"]],
              "SSS_TOME1_REQ_990, absente de la base", "Bloquant", ["absent de la base des exigences"])
workbook_case("faits-techniques", "2026-03-01-erreur-sans-description.xlsx",
              [["FT-900", "Panne", "Majeur", BY_TEST[0]], ["FT-901", None, "Mineur", BY_TEST[1]]],
              "un fait technique sans description", "Bloquant", ["colonne « Description » vide"])
workbook_case("faits-techniques", "2026-03-01-erreur-severite.xlsx",
              [["FT-900", "Panne", None, BY_TEST[0]], ["FT-901", "Arrêt", "Grave", BY_TEST[1]],
               ["FT-902", "Libellé", "MINEUR", BY_TEST[2]]],
              "une sévérité vide, une autre ni Bloquant, ni Majeur, ni Mineur (MINEUR est reconnu)", "Bloquant",
              ["colonne « Sévérité » vide", "colonne « Sévérité », valeur non reconnue : « Grave »"])

# ====================================================================== LISEZMOI et cas.json
produced.add(OUT / "cas.json").write_text(json.dumps(CASES, ensure_ascii=False, indent=1), encoding="utf-8")
labels = {"exigences": "Exigences", "plans": "Plans d'acceptation", "stdhl": "STDHL", "robot": "Fiches Robot",
          "fiches": "Résultats",
          "justificatifs": "Justificatifs", "faits-techniques": "Faits techniques"}
lines = ["# Fichiers erronés", "",
         "Générés par `generateurs/generer_fichiers_erreur.py` à partir du jeu de test : un fichier par erreur, pour "
         "essayer la vérification avant import (loupe de chaque boîte) et le rapport de rejet. Prérequis : le "
         "scénario de couverture partielle importé (exigences des 10 tomes, plans, STDHL par tome, fiches de "
         "`fiches/plateformes/`), et les sept options d'import décochées (Configuration > STDHL, Robot et Fiches "
         "d'Essai : « Ne pas bloquer sur un écart » et « Ignorer… ») ; cochées, comme au départ, elles donnent une "
         "Dérogation au lieu de Bloquant.", "",
         "Vérifier chaque fichier avec la loupe de sa boîte (une fiche avec la plateforme indiquée) : le rapport "
         "doit donner l'erreur avec la sévérité attendue. Un fichier Bloquant est rejeté à l'import, et son "
         "rapport de rejet s'affiche aussitôt ; un fichier qui n'est pas Bloquant n'est pas rejeté.", "",
         f"Les fichiers STDHL rangés dans un sous-dossier sont des révisions du STDHL de tome1 importé et portent son nom "
         f"({LOADED1}) : ils le remplacent, et le rapport ne porte que sur leur erreur.", "",
         "Vérification automatique, sur un serveur où le scénario est importé et ces options décochées : `python "
         "../../base-test/generateurs/verifier_fichiers_erreur.py http://127.0.0.1:8000/api ../../base-test`.", ""]
for kind, label in labels.items():
    lines += [f"## {label}", "", "| Fichier | Erreur | Sévérité | Message attendu dans le rapport |",
              "| --- | --- | --- | --- |"]
    lines += [f"| {c['file'].split('/', 1)[1]}{' (plateforme ' + c['platform'] + ')' if c['platform'] else ''} | "
              f"{c['what']} | {c['severity']} | {' ; '.join(f'« {e} » ({sev})' for e, sev in c['expected'])} |"
              for c in CASES if c["type"] == kind]
    lines.append("")
write_html(produced.add(OUT / "LISEZMOI.html"), lines)
produced.save()
print(f"{len(CASES)} fichiers erronés dans {OUT}")
