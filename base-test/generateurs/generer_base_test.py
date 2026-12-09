"""Jeu de test de NEXUS-V : toute la chaîne, des exigences aux fiches d'essai, depuis zéro (tirage reproductible).

Écrit dans le dossier base-test donné :
- exigences/2026-01-01-fctk.xlsx (k de 1 à 10) : les exigences de chaque tome. Environ 15 % des lignes n'ont pas la
  release A dans « Specification releases » : elles sont rejetées à l'import (release de la base A). IADT et MOC
  suivent iadt_moc_rules de la configuration. Délégation : TOP (plateforme de niveau système) pour environ 40 %, la
  plateforme du tome PLTk_N-1 pour la plupart des autres, quelques-unes à PLT11_N-1 à PLT14_N-1. Validation dans la
  release A : environ 8 % déjà qualifiées (QUALIFIE), 8 % hors scope (sans A), les autres à qualifier ;
  (ces parts reprennent celles des anciens fichiers d'exigences de test)
- plans/2026-01-01_PA_FCTk_A-plan.docx : le plan d'acceptation de chaque tome, identique à ses exigences importées ;
- stdhl/perTome/2026-01-01_TEST_STDHL_FCTk_rev1.docx (format 1, tableaux) : les tests demandés pour les exigences de
  TOP à qualifier de chaque tome, sauf une ou deux laissées de côté (STDHL MANQUANT), plus quelques exigences de TOP
  qualifiées ou hors scope (signalées en Information). Une exigence pouvant être spécifiée dans plusieurs STDHL, le
  test SYS_INTER_FCTk_800 de chaque STDHL cite 10 % des exigences à qualifier du tome suivant déjà citées par le
  STDHL de ce tome ;
- stdhl/unique/2026-01-01_TEST_STDHL_UNIQUE_rev1.docx (format 2) : les mêmes tests et test cases, les 10 tomes en un
  document, à charger à la place des STDHL par tome ; phases de 0 à 6 exigences (50 % vides, 25 % à 1, 10 % à 2,
  10 % à 3, 5 % de 4 à 6), de 2 à 6 par test case ;
- stdhl/complet/2026-01-01_TEST_STDHL_COMPLET_rev1.docx (format 2) : les mêmes, plus les exigences de TOP à qualifier
  laissées de côté (test SYS_COMP_FCTk_900) : toutes y sont ;
- fiches/plateformes/2026-01-01_TEST_FE_PARTIEL_<plateforme>_rev1.xml (format campagne) : couverture partielle, de 50 %
  à 90 % des exigences à qualifier de chaque plateforme. TOP suit les tests et test cases du STDHL ; pour un cinquième
  de ses exigences demandées par deux tests, l'un des deux manque (TEST MANQUANT). Résultats par test case : 10 % non
  exécutés, 5 % FAILED, les autres PASSED ;
- fiches/complet/2026-01-01_TEST_FE_COMPLET_<plateforme>_rev1.xml (format campagne) : toutes les exigences à qualifier
  de chaque plateforme, TOP suivant le STDHL complet ; 5 % des exigences FAILED, chacune seule dans son test case (dans
  le STDHL complet aussi), les autres PASSED ;
- les fiches de TOP (partielle et complète) ont en plus 5 % de test cases et 5 % de tests que le STDHL ne demande pas
  (test cases ajoutés à la suite de ceux d'un test du STDHL, tests SYS_SUP_FCTk_95n), sur des exigences qu'elles
  couvrent déjà : ils sont chargés et signalés en Information ; un test case en plus n'est vu qu'avec un STDHL au
  format 2 (unique ou complet), le seul qui liste les test cases ;
- generateurs/LISEZMOI.html : les scénarios de chargement et les chiffres attendus.

Règle des tests (STDHL et fiches), sur les exigences citées de chaque tome : 15 % sont dans deux tests. Nombre de test
cases par test : de 1 à 5 pour 20 % des tests, de 6 à 15 pour 50 %, de 16 à 20 pour 20 %, de 21 à 40 pour 10 % ;
chaque test case cite de 1 à 4 exigences du test, chaque exigence du test est dans au moins un test case : une
exigence revient donc souvent dans plusieurs test cases d'un même test.

Les fichiers écrits ici remplacent ceux de même nom ; les dossiers produits sont vidés d'abord (les exemples réels
2026-11-11-* et le gabarit stdhl/2026-11-11-STDHL-template2.docx ne sont jamais touchés).
Usage (depuis nexus-v/programme) : python ../../base-test/generateurs/generer_base_test.py ../../base-test
"""
import math
import random
import re
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

import openpyxl

sys.path.insert(0, ".")
sys.path.insert(0, str(Path(__file__).resolve().parent))   # lisezmoi.py et classeur.py, à côté de ce script
from lisezmoi import write_html
from classeur import save_workbook
from configuration import Configuration

BASE = Path(sys.argv[1])
SKELETON = BASE / "stdhl" / "2026-11-11-STDHL-template2.docx"
cfg = Configuration(Path("../fichiers-references/base/config.json"))   # lecture seule : règles IADT/MOC, textes du plan
rng = random.Random(20260101)

RELEASE = "A"
TOMES = range(1, 11)
SYSTEM = "TOP"
PLATFORMS = [SYSTEM] + [f"PLT{k}_N-1" for k in range(1, 15)]
TWO_TESTS = 0.15                              # règle des tests : part des exigences dans deux tests
PARTIAL_NOT_RUN, PARTIAL_FAILED = 0.10, 0.05  # résultats des fiches partielles, par test case (les autres PASSED)
COVERAGE_MIN, COVERAGE_MAX = 0.50, 0.90       # couverture partielle d'une plateforme, tirée dans cet intervalle
COMPLETE_FAILED = 0.05                        # couverture complète : part des exigences FAILED, chacune seule dans son
                                              # test case (STDHL complet et fiches) ; les autres PASSED
PER_CASE = 4                                  # exigences au plus par test case
# Nombre de test cases par test : (au moins, au plus, part des tests).
CASE_COUNTS = ((1, 5, 0.20), (6, 15, 0.50), (16, 20, 0.20), (21, 40, 0.10))
# STDHL au format 2 : exigences par phase et leur part (None : de 4 à 6), de 2 à 6 phases par test case.
SIZES = ((0, 0.50), (1, 0.25), (2, 0.10), (3, 0.10), (None, 0.05))
MISSING_SECOND_TEST = 0.20                    # TOP partiel : part des exigences à deux tests dont l'un manque
UNASKED = 0.05                                # fiches de TOP : tests et test cases en plus, que le STDHL ne demande pas
DATE = "2026-09-24"
FAMILIES = ["COM", "IHM", "PERF", "SECU"]
CASE_NAME = "TEST CASE#{} : cas {}"
# Le style Titre3 du gabarit met son texte hors de la page : chaque titre de test du format 2 l'annule.
TITLE3_FIX = ('<w:tabs><w:tab w:val="clear" w:pos="12137"/><w:tab w:val="num" w:pos="1080"/></w:tabs>'
              '<w:ind w:left="0" w:firstLine="0"/>')

SUBJECTS = ["Le module de communication", "Le calculateur de bord", "Le superviseur", "L'IHM opérateur",
            "Le gestionnaire d'alarmes", "Le serveur de données", "Le module d'enregistrement"]
VERBS = ["calculer", "horodater", "synchroniser", "journaliser", "exporter", "valider", "transmettre"]
OBJECTS = ["les comptes rendus d'exécution", "l'état des capteurs", "les mesures de position",
           "les paramètres de configuration", "les données de cartographie", "les droits des utilisateurs",
           "les fichiers de mission"]
CONDITIONS = ["en moins de 200 ms.", "au démarrage.", "sur demande de l'opérateur.", "en mode dégradé.",
              "sans interruption de service.", "à chaque changement d'état.", "à la fermeture de session."]
ACTIONS = ["Lancer le scénario nominal", "Provoquer le cas dégradé", "Rejouer la séquence opérateur",
           "Vérifier l'affichage de l'IHM", "Contrôler les journaux", "Couper puis rétablir la liaison"]


# ====================================================================== écriture Word
def p(text, style=""):
    fix = TITLE3_FIX if style == "Titre3" else ""
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/>{fix}</w:pPr>' if style else ""
    return f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'


def table(rows, width=3000):
    border = '<w:{0} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    borders = "".join(border.format(b) for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
    grid = "".join(f'<w:gridCol w:w="{width}"/>' for _ in rows[0])
    body = "".join("<w:tr>" + "".join(f"<w:tc>{p(c)}</w:tc>" for c in r) + "</w:tr>" for r in rows)
    return (f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>{borders}</w:tblBorders></w:tblPr>'
            f"<w:tblGrid>{grid}</w:tblGrid>{body}</w:tbl>")


def write_docx(path, body):
    """Un document Word sur les styles du gabarit, A4 portrait."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(SKELETON) as z, zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as w:
        for info in z.infolist():
            data = z.read(info.filename)
            if info.filename == "word/document.xml":
                x = data.decode("utf-8")
                a, b = x.index("<w:body>") + len("<w:body>"), x.rindex("<w:sectPr")
                x = x[:a] + "".join(body) + x[b:]
                data = re.sub(r"<w:pgSz [^>]*/>", '<w:pgSz w:w="11906" w:h="16838" w:code="9"/>', x).encode("utf-8")
            w.writestr(info, data)


def clear(folder, pattern):
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(pattern):
        if not old.name.startswith("2026-11-11"):
            old.unlink()


# ====================================================================== exigences
def releases_text(with_a):
    """Une liste de releases, avec ou sans A."""
    choices = [["A"], ["A", "B"], ["A", "C"], ["A", "B", "C"]] if with_a else [["B"], ["C"], ["B", "C"]]
    return ", ".join(rng.choice(choices))


def make_requirements():
    """{tome: [exigence]} : chaque exigence avec id, title, releases (texte), iadt, moc, delegation, validation (texte),
    imported (release A dans ses releases), state (to_qualify, qualified, out_of_scope)."""
    rules = cfg.get("iadt_moc_rules")
    tomes = {}
    for k in TOMES:
        reqs = []
        for n in range(1, rng.randint(110, 150) + 1):
            imported = rng.random() >= 0.15
            iadt = rng.choices(["T", "A", "D", "I"], [50, 20, 20, 10])[0]
            delegation = SYSTEM if rng.random() < 0.40 else (
                f"PLT{k}_N-1" if rng.random() < 0.88 else f"PLT{rng.randint(11, 14)}_N-1")
            draw = rng.random()
            if draw < 0.08:
                state, validation = "qualified", rng.choice(["QUALIFIE", "A, QUALIFIE"])
            elif draw < 0.16:
                state, validation = "out_of_scope", releases_text(False)
            else:
                state, validation = "to_qualify", releases_text(True)
            reqs.append({"id": f"SSS_FCT{k}_REQ_{n:03d}",
                         "title": f"{rng.choice(SUBJECTS)} doit {rng.choice(VERBS)} {rng.choice(OBJECTS)} "
                                  f"{rng.choice(CONDITIONS)}",
                         "releases": releases_text(True) if imported else releases_text(False),
                         "iadt": iadt, "moc": rng.choice(rules[iadt]), "delegation": delegation,
                         "validation": validation, "imported": imported, "state": state})
        tomes[k] = reqs
    return tomes


def write_requirements(tomes):
    folder = BASE / "exigences"
    clear(folder, "*.xlsx")
    for k, reqs in tomes.items():
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Exigences"
        ws.append(["ID", "Titre de l'exigence", "Specification releases", "IADT", "MOC", "Délégation",
                   "Validation releases"])
        for r in reqs:
            ws.append([r["id"], r["title"], r["releases"], r["iadt"], r["moc"], r["delegation"], r["validation"]])
        for col, width in zip("ABCDEFG", (20, 90, 22, 8, 9, 13, 22)):
            ws.column_dimensions[col].width = width
        save_workbook(wb, folder / f"2026-01-01-fct{k}.xlsx")


def write_plans(tomes):
    folder = BASE / "plans"
    clear(folder, "*.docx")
    texts = {"to_qualify": cfg.get("plan_validation_to_qualify"), "qualified": cfg.get("plan_validation_qualified"),
             "out_of_scope": cfg.get("plan_validation_out_of_scope")}
    header = ["Exigence", "Méthodes de test V&V", "IADT", "MOC", "Délégation", "Validation"]
    for k, reqs in tomes.items():
        rows = [[f"{r['id']} {r['title']}", f"V&V [{r['delegation']}] : méthode de test et moyens", r["iadt"],
                 r["moc"], r["delegation"], texts[r["state"]]] for r in reqs if r["imported"]]
        write_docx(folder / f"2026-01-01_PA_FCT{k}_A-plan.docx",
                   [p(f"Plan d'acceptation FCT{k}", "Titre"), p(f"FCT{k} — release {RELEASE}", "Titre2"),
                    table([header] + rows, 1600)])


# ====================================================================== tests (règle des tests)
CASE_SIZES = []          # nombre de test cases de chaque test construit (pour LISEZMOI)


def case_count(draw):
    """Un nombre de test cases tiré suivant CASE_COUNTS."""
    x, low = draw.random(), 0.0
    for first, last, share in CASE_COUNTS:
        low += share
        if x < low:
            return draw.randint(first, last)
    first, last, _ = CASE_COUNTS[-1]
    return draw.randint(first, last)


def make_cases(own, draw=None):
    """Les test cases d'un test qui cite les exigences `own` : leur nombre suit CASE_COUNTS (au moins assez pour
    PER_CASE exigences au plus par test case) ; chaque test case cite de 1 à PER_CASE exigences du test, chaque
    exigence est dans au moins un test case (une exigence revient donc dans plusieurs test cases quand il y a plus de
    test cases que d'exigences)."""
    draw = draw or rng
    own = list(own)
    if not own:
        return []
    n_cases = max(case_count(draw), math.ceil(len(own) / PER_CASE))
    CASE_SIZES.append(n_cases)
    cases = [[] for _ in range(n_cases)]
    for n, r in enumerate(own):                     # chaque exigence au moins une fois
        cases[n % n_cases].append(r)
    for c in cases:                                 # puis de 1 à PER_CASE exigences par test case
        target = min(len(own), draw.randint(1, PER_CASE))
        others = [r for r in own if r not in c]
        draw.shuffle(others)
        c.extend(others[:max(0, target - len(c))])
    return cases


def in_several_cases(tests):
    """Le nombre d'exigences dans plusieurs test cases d'un même test."""
    several = set()
    for cases in tests.values():
        seen = set()
        for c in cases:
            for r in c:
                if r["id"] in seen:
                    several.add(r["id"])
                seen.add(r["id"])
    return len(several)


def build_tests(reqs, names, stats_key):
    """Répartit des exigences dans des tests : {test: [test cases [exigences]]}. Chaque exigence a un test ; 15 % en
    ont un second ; les test cases de chaque test suivent make_cases."""
    reqs = list(reqs)
    rng.shuffle(reqs)
    of = {t: [] for t in names}
    for n, r in enumerate(reqs):
        of[names[n % len(names)]].append(r)
    two = rng.sample(reqs, round(TWO_TESTS * len(reqs))) if len(names) > 1 else []
    for r in two:
        of[rng.choice([t for t in names if r not in of[t]])].append(r)
    tests = {t: make_cases(of[t]) for t in names}
    tests = {t: cases for t, cases in tests.items() if cases}
    STATS[stats_key] = {"requirements": len(reqs), "two_tests": len(two), "multi_cases": in_several_cases(tests),
                        "tests": len(tests), "cases": sum(len(c) for c in tests.values())}
    return tests


STATS = {}


def requirements_of_tests(tests):
    """Les exigences des tests, une fois chacune, dans l'ordre."""
    return list({r["id"]: r for cases in tests.values() for c in cases for r in c}.values())


# ====================================================================== STDHL
def write_stdhl_format1(path, k, tests):
    body = [p(f"STDHL FCT{k}", "Titre"), p("Description des tests", "Titre1")]
    header = ["Description du test", "Résultat attendu", "Exigences associées"]
    for t, cases in tests.items():
        body += [p(t["name"] if isinstance(t, dict) else t, "Titre2"), p("Procédure de test", "Titre3")]
        for c, reqs in enumerate(cases, 1):
            body.append(p(CASE_NAME.format(c, c)))
            body.append(table([header] + [[f"{ACTIONS[(c + j) % len(ACTIONS)]} : {TITLES[r['id']]}",
                                            "Comportement conforme à l'exigence", r["id"]] for j, r in enumerate(reqs)]))
    write_docx(path, body)


def write_stdhl_format2(path, title, tests):
    """Un STDHL « unique » : un titre, la table des matières (non lue), puis chaque test : titre « <test> : ... »,
    liste « Exigences associées », test cases et leurs phases (une exigence par phase)."""
    body = [p(title, "Titre"), p("Contents", "En-ttedetabledesmatires")]
    body += [p(f"2.{n} {t} : test {n}", "TM3") for n, t in enumerate(tests, 1)]
    body.append(p("Description des tests", "Titre1"))
    for t, cases in tests.items():
        listed = requirements_of_tests({t: cases})
        body += [p(f"{t} : vérification {t.split('_')[1].lower()}", "Titre3"), p("État : Revue"),
                 p("Objectif : vérifier les exigences du test"), p(f"Applicabilité : RELEASE {RELEASE}"),
                 p("Exigences associées :")]
        body += [p(f"{r['id']} : {r['title']}", "Paragraphedeliste") for r in listed]
        body += [p("Conditions et configuration initiales :"),
                 p("Banc de test en configuration nominale", "Paragraphedeliste"), p("DESCRIPTION DE LA FICHE DE TEST")]
        for c, reqs in enumerate(cases, 1):
            body.append(p(CASE_NAME.format(c, c)))
            for j, ph in enumerate(phases_of(reqs), 1):
                cited = (" : " + ", ".join(r["id"] for r in ph)) if ph else ""
                body.append(p(f"Phase {j} : {ACTIONS[(c + j) % len(ACTIONS)]}{cited}", "Paragraphedeliste"))
    write_docx(path, body)


PHASE_STATS = {"0": 0, "1": 0, "2": 0, "3": 0, "4-6": 0}


def phases_of(reqs):
    """Les phases d'un test case du format 2 : chaque exigence dans une phase, les tailles tirées selon SIZES (une
    phase vide sur deux environ), de 2 à 6 phases quand les exigences le permettent."""
    weights = [w for _, w in SIZES]
    phases, queue = [], list(reqs)
    while queue or len(phases) < 2:
        size = rng.choices([x for x, _ in SIZES], weights)[0]
        size = rng.randint(4, 6) if size is None else size
        if size and not queue:
            continue   # plus d'exigence à placer : seules des phases vides peuvent s'ajouter
        if size == 0 and len(phases) >= 6:
            continue
        phases.append([queue.pop(0) for _ in range(min(size, len(queue)))])
    rng.shuffle(phases)
    for ph in phases:
        PHASE_STATS["4-6" if len(ph) >= 4 else str(len(ph))] += 1
    return phases


# ====================================================================== fiches (format campagne)
def prop(name, value=""):
    return f'<Property name="{name}">{escape(value)}</Property>' if value else f'<Property name="{name}"/>'


def properties(indent, items):
    pad = " " * indent
    return [f"{pad}<Properties>"] + [f"{pad}    {prop(n, v)}" for n, v in items] + [f"{pad}</Properties>"]


def case_result(not_run, failed, reqs, by_requirement, draw=None):
    """Résultat d'un test case : d'après ses exigences (couverture complète : FAILED pour une exigence de FAILED_IDS),
    sinon tiré (NOT_RUN, FAILED ou PASSED) avec `draw` (rng par défaut)."""
    if by_requirement:
        return "FAILED" if any(r["id"] in FAILED_IDS for r in reqs) else "PASSED"
    x = (draw or rng).random()
    return "NOT_RUN" if x < not_run else "FAILED" if x < not_run + failed else "PASSED"


def write_campaign(path, tests, not_run, failed, by_requirement=False, extra_cases=None, extra_tests=None,
                   extra_draw=None):
    """Une fiche au format campagne : un TestSuite par test, un TestCase par test case, un TestStep par exigence.
    `extra_cases` {test: [(nom, exigences)]} : test cases ajoutés à la fin de leur test, `extra_tests` {test: [(nom,
    exigences)]} : tests ajoutés à la fin ; leurs résultats sont tirés avec `extra_draw`, pour ne pas changer les
    autres tirages. Renvoie le nombre de test cases par résultat."""
    counts = {"PASSED": 0, "FAILED": 0, "NOT_RUN": 0}
    uid = 0
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<Project name="NEXUS-V tests" path="base-test">', "    <Tcr>",
           '        <Campaign name="Roadmap A">', "            <TestSuites>"]

    def test_case(title, reqs, draw):
        nonlocal uid
        result = case_result(not_run, failed, reqs, by_requirement, draw)
        counts[result] += 1
        failing = -1
        if result == "FAILED":
            failing = (next(j for j, r in enumerate(reqs) if r["id"] in FAILED_IDS) if by_requirement
                       else (draw or rng).randrange(len(reqs)))
        uid += 1
        out.append(f'                        <TestCase uid="{uid}">')
        out.extend(properties(28, [("Title", title), ("RunDate", DATE),
                                   ("RunningStatus", "NOT RUN" if result == "NOT_RUN" else "RUN"),
                                   ("VerifiedRequirements", "")]))
        out.append("                            <TestSteps>")
        for j, r in enumerate(reqs):
            uid += 1
            step = "" if result == "NOT_RUN" else "FAILED" if j == failing else "PASSED"
            out.append(f'                                <TestStep uid="{uid}">')
            out.extend(properties(36, [("Description", f"Vérifier {r['id']}"), ("VerifiedRequirements", r["id"]),
                                       ("ExpectedResult", "Comportement conforme à l'exigence"),
                                       ("RunDate", DATE if step else ""), ("RunResult", step), ("StepType", "NORMAL")]))
            out.append("                                </TestStep>")
        out.extend(["                            </TestSteps>", "                        </TestCase>"])

    def test_suite(t, cases):
        out.append(f'                <TestSuite name="{escape(t)}">')
        out.extend(properties(20, [("Title", t), ("RunDate", DATE), ("Method", "T"), ("VerifiedRequirements", "")]))
        out.append("                    <TestCases>")
        for c, reqs in enumerate(cases, 1):
            test_case(CASE_NAME.format(c, c), reqs, None)
        for title, reqs in (extra_cases or {}).get(t, []):
            test_case(title, reqs, extra_draw)
        out.extend(["                    </TestCases>", "                </TestSuite>"])

    for t, cases in tests.items():
        test_suite(t, cases)
    for t, cases in (extra_tests or {}).items():
        out.append(f'                <TestSuite name="{escape(t)}">')
        out.extend(properties(20, [("Title", t), ("RunDate", DATE), ("Method", "T"), ("VerifiedRequirements", "")]))
        out.append("                    <TestCases>")
        for title, reqs in cases:
            test_case(title, reqs, extra_draw)
        out.extend(["                    </TestCases>", "                </TestSuite>"])
    out += ["            </TestSuites>", "        </Campaign>", "    </Tcr>", "</Project>"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return counts


def unasked(tests, asked, draw, avoid=()):
    """Fiches de TOP : des test cases et des tests que le STDHL ne demande pas, UNASKED (5 %) du nombre de test cases
    et du nombre de tests de la fiche `tests` (au moins un de chaque). Un test case en plus prend la suite des test
    cases que le STDHL `asked` {test: [test cases]} demande pour son test ; un test en plus, SYS_SUP_FCTk_95n, cite des
    exigences du tome k que la fiche couvre déjà (la couverture ne change pas). Les exigences de `avoid` (FAILED_IDS,
    chacune seule dans son test case) ne sont pas reprises. Renvoie (test cases {test: [(nom, exigences)]}, tests {test:
    [(nom, exigences)]})."""
    n_cases = max(1, round(UNASKED * sum(len(c) for c in tests.values())))
    n_tests = max(1, round(UNASKED * len(tests)))
    usable = lambda reqs: [r for r in reqs if r["id"] not in avoid]
    names = [t for t in tests if t in asked and usable(requirements_of_tests({t: tests[t]}))]
    extra_cases = {}
    for _ in range(n_cases):
        t = draw.choice(names)
        own = usable(requirements_of_tests({t: tests[t]}))
        number = len(asked[t]) + len(extra_cases.get(t, [])) + 1
        extra_cases.setdefault(t, []).append((CASE_NAME.format(number, number),
                                              draw.sample(own, min(len(own), draw.randint(1, PER_CASE)))))
    by_tome = {}
    for r in usable(requirements_of_tests(tests)):
        by_tome.setdefault(int(re.match(r"SSS_FCT(\d+)_", r["id"])[1]), []).append(r)
    extra_tests = {}
    for n, k in enumerate(draw.sample(sorted(by_tome), min(n_tests, len(by_tome))), 1):
        own = by_tome[k]
        extra_tests[f"SYS_SUP_FCT{k}_{950 + n}"] = [
            (CASE_NAME.format(c, c), draw.sample(own, min(len(own), draw.randint(1, PER_CASE))))
            for c in range(1, draw.randint(1, 3) + 1)]
    return extra_cases, extra_tests


def restricted(tests, keep):
    """Les tests réduits aux exigences de `keep` (test cases et tests vides retirés)."""
    out = {}
    for t, cases in tests.items():
        kept = [[r for r in c if r["id"] in keep] for c in cases]
        kept = [c for c in kept if c]
        if kept:
            out[t] = kept
    return out


def without_second_tests(tests, rate):
    """TOP partiel : pour une part des exigences demandées par deux tests, l'un des deux retiré (TEST MANQUANT).
    Renvoie (tests, numéros concernés)."""
    of = {}
    for t, cases in tests.items():
        for r in requirements_of_tests({t: cases}):
            of.setdefault(r["id"], []).append(t)
    two = [i for i, ts in of.items() if len(ts) > 1]
    chosen = set(rng.sample(two, round(rate * len(two)))) if two else set()
    out = {}
    for t, cases in tests.items():
        kept = [[r for r in c if not (r["id"] in chosen and of[r["id"]][-1] == t)] for c in cases]
        kept = [c for c in kept if c]
        if kept:
            out[t] = kept
    return out, sorted(chosen)


# ====================================================================== génération
tomes = make_requirements()
TITLES = {r["id"]: r["title"] for reqs in tomes.values() for r in reqs}
write_requirements(tomes)
write_plans(tomes)
imported = {k: [r for r in reqs if r["imported"]] for k, reqs in tomes.items()}

# STDHL : les exigences de TOP à qualifier, sauf une ou deux, et quelques exigences de TOP qualifiées ou hors scope.
stdhl_tests, left_out = {}, {}
for k in TOMES:
    top = [r for r in imported[k] if r["delegation"] == SYSTEM and r["state"] == "to_qualify"]
    ended = [r for r in imported[k] if r["delegation"] == SYSTEM and r["state"] != "to_qualify"]
    left_out[k] = rng.sample(top, rng.randint(1, 2))
    cited = [r for r in top if r not in left_out[k]] + rng.sample(ended, min(len(ended), rng.randint(1, 3)))
    n_tests = max(2, min(5, round(len(cited) / 9)))
    names = [f"SYS_{FAMILIES[(k + n) % len(FAMILIES)]}_FCT{k}_{n:03d}" for n in range(1, n_tests + 1)]
    stdhl_tests[k] = build_tests(cited, names, f"STDHL fct{k}")
# Une exigence peut être spécifiée dans plusieurs STDHL : le STDHL de chaque tome a aussi un test SYS_INTER_FCTk_800,
# qui cite SHARED (10 %) des exigences à qualifier du tome suivant déjà citées par le STDHL de ce tome, en test cases
# suivant make_cases (tirage à part, pour ne pas changer les autres tirages du STDHL).
SHARED = 0.10
cross = random.Random(20261208)
pools = {k: [r for r in requirements_of_tests(stdhl_tests[k]) if r["state"] == "to_qualify"] for k in TOMES}
shared = {}
for k in TOMES:
    pool = pools[k % len(TOMES) + 1]
    shared[k] = cross.sample(pool, max(1, round(SHARED * len(pool))))
    stdhl_tests[k][f"SYS_INTER_FCT{k}_800"] = make_cases(shared[k], cross)
for folder in ("perTome", "unique", "complet"):
    clear(BASE / "stdhl" / folder, "*.docx")
for k in TOMES:
    write_stdhl_format1(BASE / "stdhl" / "perTome" / f"2026-01-01_TEST_STDHL_FCT{k}_rev1.docx", k, stdhl_tests[k])
every_test = {t: cases for k in TOMES for t, cases in stdhl_tests[k].items()}
write_stdhl_format2(BASE / "stdhl" / "unique" / "2026-01-01_TEST_STDHL_UNIQUE_rev1.docx", "STDHL de tous les tomes",
                    every_test)
complete_tests = dict(every_test)
for k in TOMES:
    complete_tests[f"SYS_COMP_FCT{k}_900"] = make_cases(left_out[k], cross)
# Couverture complète : COMPLETE_FAILED des exigences à qualifier de toutes les plateformes sont FAILED, chacune seule
# dans son test case (dans le STDHL complet comme dans les fiches), pour que son échec ne touche pas les autres.
all_expected = [r for k in TOMES for r in imported[k] if r["state"] == "to_qualify"]
FAILED_IDS = {r["id"] for r in rng.sample(all_expected, round(COMPLETE_FAILED * len(all_expected)))}


def failed_alone(tests):
    """Les tests avec chaque exigence de FAILED_IDS retirée de ses test cases et mise seule dans un test case."""
    out = {}
    for t, cases in tests.items():
        alone = [r for r in requirements_of_tests({t: cases}) if r["id"] in FAILED_IDS]
        rest = [[r for r in c if r["id"] not in FAILED_IDS] for c in cases]
        out[t] = [c for c in rest if c] + [[r] for r in alone]
    return out


complete_tests = failed_alone(complete_tests)
write_stdhl_format2(BASE / "stdhl" / "complet" / "2026-01-01_TEST_STDHL_COMPLET_rev1.docx",
                    "STDHL complet de tous les tomes", complete_tests)

# Fiches : une par plateforme, partielles et complètes.
expected = {pl: [r for k in TOMES for r in imported[k] if r["delegation"] == pl and r["state"] == "to_qualify"]
            for pl in PLATFORMS}
clear(BASE / "fiches" / "plateformes", "*.xml")
clear(BASE / "fiches" / "complet", "*.xml")
partial_rows, complete_rows, missing_tests = [], [], []
extra = random.Random(20261209)   # tests et test cases que le STDHL ne demande pas (fiches de TOP)
UNASKED_ROWS = {}                 # fiche de TOP -> (test cases en plus, tests en plus), pour LISEZMOI
for pl in PLATFORMS:
    own = expected[pl]
    if not own:
        continue
    if pl == SYSTEM:
        complete = {t: [[r for r in c if r["state"] == "to_qualify"] for c in cases] for t, cases in complete_tests.items()}
        complete = {t: [c for c in cases if c] for t, cases in complete.items() if any(cases)}
    else:
        # Les tests de la plateforme (règle des tests) : la fiche partielle en garde une partie ; la fiche complète les
        # prend tous, chaque exigence FAILED seule dans son test case.
        own_tests = {}
        for k in TOMES:
            mine = [r for r in own if r["id"].startswith(f"SSS_FCT{k}_")]
            if mine:
                n_tests = max(2, min(3, round(len(mine) / 10))) if len(mine) > 1 else 1
                names = [f"ESSAI_{pl}_FCT{k}_{n:03d}" for n in range(1, n_tests + 1)]
                own_tests.update(build_tests(mine, names, f"{pl} fct{k}"))
        complete = failed_alone(own_tests)
    rate = rng.uniform(COVERAGE_MIN, COVERAGE_MAX)
    covered = {r["id"] for r in rng.sample(own, round(rate * len(own)))}
    partial = restricted(complete, covered) if pl == SYSTEM else restricted(own_tests, covered)
    if pl == SYSTEM:
        partial = restricted(every_test, covered)
        partial, chosen = without_second_tests(partial, MISSING_SECOND_TEST)
        missing_tests = chosen
    # Fiches de TOP : UNASKED (5 %) de test cases et de tests en plus, que le STDHL ne demande pas (chargés, signalés
    # en Information) ; tirage à part, pour ne pas changer les autres tirages.
    plus_partial = unasked(partial, every_test, extra) if pl == SYSTEM else ({}, {})
    plus_complete = unasked(complete, complete_tests, extra, FAILED_IDS) if pl == SYSTEM else ({}, {})
    if pl == SYSTEM:
        UNASKED_ROWS.update({"partielle": plus_partial, "complète": plus_complete})
    name = f"2026-01-01_TEST_FE_PARTIEL_{pl}_rev1.xml"
    counts = write_campaign(BASE / "fiches" / "plateformes" / name, partial, PARTIAL_NOT_RUN, PARTIAL_FAILED,
                            extra_cases=plus_partial[0], extra_tests=plus_partial[1], extra_draw=extra)
    partial_rows.append((name, pl, len(own), len(covered), counts, len(partial) + len(plus_partial[1])))
    name = f"2026-01-01_TEST_FE_COMPLET_{pl}_rev1.xml"
    counts = write_campaign(BASE / "fiches" / "complet" / name, complete, 0, 0, by_requirement=True,
                            extra_cases=plus_complete[0], extra_tests=plus_complete[1], extra_draw=extra)
    complete_rows.append((name, pl, len(own), counts, len(complete) + len(plus_complete[1])))

# ====================================================================== LISEZMOI
n_imported = sum(len(v) for v in imported.values())
n_rejected = sum(len(v) for v in tomes.values()) - n_imported
top_expected = len(expected[SYSTEM])
CASE_SPREAD = [sum(a <= n <= b for n in CASE_SIZES) for a, b, _ in CASE_COUNTS]
lines = ["# Jeu de test de NEXUS-V", "",
         "Généré par `generateurs/generer_base_test.py` (tirage reproductible) : toute la chaîne, des exigences aux "
         "fiches d'essai. Régénérer depuis `nexus-v/programme` : "
         "`python ../../base-test/generateurs/generer_base_test.py ../../base-test`.", "",
         "Configuration de la base : release A, plateforme de niveau système TOP, plateformes TOP et PLT1_N-1 à "
         "PLT14_N-1, processus avec plan d'acceptation et STDHL.", "",
         "## Contenu", "",
         f"- `exigences/` : 10 tomes, {n_imported} exigences importées ; {n_rejected} lignes sans la release A sont "
         "rejetées à l'import.",
         "- `plans/` : un plan par tome, identique à ses exigences.",
         "- `stdhl/perTome/` : un STDHL par tome (format 1). Il cite les exigences de TOP à qualifier, sauf "
         f"{sum(len(v) for v in left_out.values())} laissées de côté (STDHL MANQUANT), et quelques exigences de TOP "
         "qualifiées ou hors scope (Information). Une exigence pouvant être spécifiée dans plusieurs STDHL, le test "
         f"SYS_INTER_FCTk_800 de chaque STDHL cite {round(SHARED * 100)} % des exigences à qualifier du tome suivant, "
         "déjà citées par le STDHL de ce tome (aucun message) : "
         + "; ".join(f"fct{k} : {', '.join(r['id'] for r in shared[k])}" for k in TOMES) + ".",
         "- `stdhl/unique/` : les mêmes tests en un document (format 2), à charger à la place des STDHL par tome.",
         "- `stdhl/complet/` : le STDHL unique plus les exigences laissées de côté : toutes les exigences de TOP à "
         "qualifier y sont.",
         "- `fiches/plateformes/` : couverture partielle (format campagne, avec résultats), une fiche par plateforme. "
         f"Pour TOP, {len(missing_tests)} exigences demandées par deux tests n'ont que l'un des deux (TEST MANQUANT) : "
         f"{', '.join(missing_tests)}.",
         "- `fiches/complet/` : couverture complète, une fiche par plateforme, TOP suivant le STDHL complet.",
         f"- Fiches de TOP : {round(UNASKED * 100)} % de test cases et {round(UNASKED * 100)} % de tests en plus, que "
         "le STDHL ne demande pas, sur des exigences qu'elles couvrent déjà ; ils sont chargés et signalés en "
         "Information (« qu'aucun STDHL ne demande, chargés », « absents du STDHL de leur test, chargés »). Un test "
         "case en plus n'est vu qu'avec un STDHL au format 2 (unique ou complet), le seul qui liste les test cases. "
         + " ".join(f"Fiche {which} : {sum(len(v) for v in cases.values())} test cases en plus ("
                    + ", ".join(f"{t} / {n}" for t, v in cases.items() for n, _ in v) + ") ; "
                    + f"{len(tests)} tests en plus ({', '.join(tests)})."
                    for which, (cases, tests) in UNASKED_ROWS.items()), "",
         f"Règle des tests, dans les STDHL et les fiches : sur les exigences citées de chaque tome, {round(TWO_TESTS * 100)} % "
         "sont dans deux tests. Nombre de test cases par test : "
         + ", ".join(f"de {a} à {b} pour {round(share * 100)} %" for a, b, share in CASE_COUNTS)
         + f" des tests ; chaque test case cite de 1 à {PER_CASE} exigences du test, chaque exigence du test est dans "
         "au moins un test case, si bien qu'une exigence revient souvent dans plusieurs test cases d'un même test. "
         "Obtenu, sur tous les tests des STDHL et des fiches : "
         + ", ".join(f"de {a} à {b} : {n}" for (a, b, _), n in zip(CASE_COUNTS, CASE_SPREAD)) + " tests.", "",
         "Autres paramètres :",
         f"- couverture partielle : de {round(COVERAGE_MIN * 100)} % à {round(COVERAGE_MAX * 100)} % des exigences à "
         f"qualifier de chaque plateforme ; par test case, {round(PARTIAL_NOT_RUN * 100)} % non exécutés, "
         f"{round(PARTIAL_FAILED * 100)} % FAILED, les autres PASSED ;",
         f"- couverture complète : {round(COMPLETE_FAILED * 100)} % des exigences à qualifier FAILED "
         f"({len(FAILED_IDS)}), chacune seule dans son test case (STDHL complet et fiches), les autres PASSED ;",
         "- STDHL au format 2 : phases vides pour 50 %, à 1 exigence pour 25 %, à 2 et 3 pour 10 % chacune, à 4 à 6 "
         "pour 5 % ; de 2 à 6 phases par test case. Obtenu : "
         + ", ".join(f"{k} exigence(s) : {v}" for k, v in PHASE_STATS.items()) + " phases.", "",
         "## Scénarios de chargement", "",
         "1. **Couverture partielle** : exigences des 10 tomes, plans, STDHL par tome (ou le STDHL unique), puis "
         "chaque fiche de `fiches/plateformes/` avec la plateforme de son nom.",
         "2. **Couverture complète** (100 % aux tuiles STDHL et Fiches d'Essai) : dans une base vide, exigences, plans, "
         "le STDHL complet, puis chaque fiche de `fiches/complet/` avec la plateforme de son nom.", "",
         "## Règle des tests", "", "| Ensemble | Exigences | Tests | Test cases | Dans deux tests | Dans plusieurs test cases |",
         "| --- | --- | --- | --- | --- | --- |"]
lines += [f"| {key} | {s['requirements']} | {s['tests']} | {s['cases']} | {s['two_tests']} | {s['multi_cases']} |"
          for key, s in STATS.items() if key.startswith("STDHL")]
other = [s for key, s in STATS.items() if not key.startswith("STDHL")]
lines.append(f"| Fiches des autres plateformes (total) | {sum(s['requirements'] for s in other)} | "
             f"{sum(s['tests'] for s in other)} | {sum(s['cases'] for s in other)} | {sum(s['two_tests'] for s in other)} | "
             f"{sum(s['multi_cases'] for s in other)} |")
lines += ["", "## Fiches partielles", "", "| Fichier | Plateforme | À qualifier | Couvertes | Tests | PASSED | FAILED | NOT RUN |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
lines += [f"| {n} | {pl} | {own} | {cov} | {nt} | {c['PASSED']} | {c['FAILED']} | {c['NOT_RUN']} |"
          for n, pl, own, cov, c, nt in partial_rows]
lines += ["", "Les colonnes PASSED, FAILED et NOT RUN comptent des test cases.", "",
          "## Fiches complètes", "", "| Fichier | Plateforme | Exigences | Tests | PASSED | FAILED |",
          "| --- | --- | --- | --- | --- | --- |"]
lines += [f"| {n} | {pl} | {own} | {nt} | {c['PASSED']} | {c['FAILED']} |" for n, pl, own, c, nt in complete_rows]
write_html(BASE / "generateurs" / "LISEZMOI.html", lines)
print(f"{n_imported} exigences importées, {n_rejected} rejetées ; TOP à qualifier : {top_expected}")
for key, s in STATS.items():
    if key.startswith("STDHL"):
        print(f"{key} : {s['requirements']} exigences, {s['tests']} tests, {s['cases']} test cases, deux tests "
              f"{s['two_tests']} ({round(100 * s['two_tests'] / s['requirements'])} %), plusieurs test cases "
              f"{s['multi_cases']} ({round(100 * s['multi_cases'] / s['requirements'])} %)")
print("test cases par test : " + ", ".join(f"{a}-{b} : {n} ({round(100 * n / len(CASE_SIZES))} %)"
                                           for (a, b, _), n in zip(CASE_COUNTS, CASE_SPREAD)))
print(f"fiches partielles : {len(partial_rows)}, complètes : {len(complete_rows)}, TEST MANQUANT : {len(missing_tests)}")
