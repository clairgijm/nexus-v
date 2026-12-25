"""Jeu de test de NEXUS-V : toute la chaîne, des exigences aux résultats, depuis zéro (tirage reproductible).

Écrit dans le dossier base-test donné :
- exigences/2026-01-01-tomek.xlsx (k de 1 à 10) : les exigences de chaque tome. Environ 15 % des lignes n'ont pas la
  release A dans « Specification releases » : elles sont ignorées à l'import (release de la base A). IADT et MOC
  suivent iadt_moc_rules de la configuration. Délégation : TOP (plateforme de niveau système) pour environ 40 %, les
  autres à l'une des 1 à 3 plateformes du tome, tirées au hasard parmi PLT1_N-1 à PLT9_N-1 (10 plateformes en tout,
  chacune d'au moins un tome). Validation dans la
  release A : environ 8 % déjà qualifiées (QUALIFIE), 8 % hors scope (sans A), les autres à qualifier ;
  (ces parts reprennent celles des anciens fichiers d'exigences de test). Colonnes « Clé » et « Spéciale » : oui pour
  2 % et 3 % des exigences de la release A, vide pour les autres ; une exigence clé a 20 % de chances d'être aussi
  spéciale (tirage à part : le reste du jeu de test n'en dépend pas)
- plans/2026-01-01_PA_TOMEk_A-plan.docx : le plan d'acceptation de chaque tome, identique à ses exigences importées ;
- stdhl/perTome/2026-01-01_TEST_STDHL_TOMEk_rev1.docx (format 1, tableaux) : les tests demandés pour les exigences de
  TOP à qualifier de chaque tome, sauf une ou deux laissées de côté (STDHL MANQUANT), plus quelques exigences de TOP
  qualifiées ou hors scope (signalées en Information). Une exigence pouvant être spécifiée dans plusieurs STDHL, le
  test SYS_INTER_TOMEk_800 de chaque STDHL cite 10 % des exigences à qualifier du tome suivant déjà citées par le
  STDHL de ce tome ;
- stdhl/unique/2026-01-01_TEST_STDHL_UNIQUE_rev1.docx (format 2) : les mêmes tests et test cases, les 10 tomes en un
  document, à importer à la place des STDHL par tome ; phases de 0 à 6 exigences (50 % vides, 25 % à 1, 10 % à 2,
  10 % à 3, 5 % de 4 à 6), de 2 à 6 par test case ;
- stdhl/complet/2026-01-01_TEST_STDHL_COMPLET_rev1.docx (format 2) : les mêmes, plus les exigences de TOP à qualifier
  laissées de côté (test SYS_COMP_TOMEk_900) : toutes y sont ;
- fiches/plateformes/2026-01-01_TEST_FE_PARTIEL_<plateforme>_rev1.xml (format campagne) : couverture partielle, de 50 %
  à 90 % des exigences à qualifier de chaque plateforme. TOP suit les tests et test cases du STDHL ; pour un cinquième
  de ses exigences demandées par deux tests, l'un des deux manque (PARTIEL). Résultats par test case : 10 % non
  exécutés, 5 % FAILED, les autres PASSED ;
- fiches/complet/2026-01-01_TEST_FE_COMPLET_<plateforme>_rev1.xml (format campagne) : toutes les exigences à qualifier
  de chaque plateforme, TOP suivant le STDHL complet ; 5 % des exigences FAILED, chacune seule dans son test case (dans
  le STDHL complet aussi), les autres PASSED ; pour TOP, la moitié des exigences demandées par deux tests n'ont que
  l'un des deux (PARTIEL : PARTIALLY PASSED, leur test trouvé étant passé) ;
- les fiches de TOP (partielle et complète) ont en plus 5 % de test cases et 5 % de tests que le STDHL ne demande pas
  (test cases ajoutés à la suite de ceux d'un test du STDHL, tests SYS_SUP_TOMEk_95n), sur des exigences qu'elles
  couvrent déjà : ils sont importés et signalés en Information ; un test case en plus n'est vu qu'avec un STDHL au
  format 2 (unique ou complet), le seul qui liste les test cases ;
- robot/2026-01-01_<test>.robot : une fiche Robot (code Robot Framework) par test des STDHL par tome, plus quelques
  tests que le STDHL ne demande pas ; exigences déclarées par @requirements: dans la documentation de
  *** Settings *** et codées par requirements= dans les test cases (parfois sur une ligne de suite, suivi d'autres
  arguments), en clair ou par des variables, d'autres balises dans la documentation, des exigences d'une autre
  plateforme, quelques exigences non codées ou absentes de la fiche d'un de leurs tests (paramètres ROBOT_*, tirage à
  part) ;
- justificatifs/2026-01-01-justificatifs.xlsx : les justificatifs des exigences de TOP à qualifier par Analyse ou
  Inspection que la couverture partielle ne couvre pas, sauf trois laissées À JUSTIFIER ; deux sont non conformes ;
- faits-techniques/2026-01-01-faits-techniques.xlsx : des faits techniques, chacun avec sa description et sa sévérité
  (Bloquant, Majeur ou Mineur), sur des exigences à qualifier d'autres plateformes que TOP (elles deviennent hors
  scope), et un sans exigence ;
- faits-techniques/remplacement/2026-02-01-faits-techniques-revue.xlsx : la liste revue, sous un autre nom, qui
  remplace la première : une sévérité et une description changées, un fait retiré, un nouveau ;
- generateurs/LISEZMOI.html : les scénarios d'import et les chiffres attendus.

Règle des tests (STDHL et fiches), sur les exigences citées de chaque tome : 15 % sont dans deux tests. Nombre de test
cases par test : de 1 à 5 pour 20 % des tests, de 6 à 15 pour 50 %, de 16 à 20 pour 20 %, de 21 à 40 pour 10 % ;
chaque test case cite de 1 à 4 exigences du test, chaque exigence du test est dans au moins un test case : une
exigence revient donc souvent dans plusieurs test cases d'un même test.

Les fichiers de la génération précédente sont retirés d'abord, d'après leur liste (generateurs/fichiers-produits.json,
réécrite à chaque génération). Les autres fichiers du dossier ne sont jamais touchés : exemples réels 2026-11-11-*,
gabarit stdhl/2026-11-11-STDHL-template2.docx, fichiers ajoutés par l'utilisateur. Un fichier de même nom qu'un fichier
produit est remplacé.
Usage (depuis nexus-v/programme) : python ../../base-test/generateurs/generer_base_test.py ../../base-test

Exigences : NXV_JEU_REQ_001, NXV_JEU_REQ_002, NXV_JEU_REQ_003, NXV_JEU_REQ_005, NXV_JEU_REQ_035.
"""
import math
import random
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

BASE = Path(sys.argv[1])
produced = ProducedFiles(BASE, "fichiers-produits.json")
SKELETON = BASE / "stdhl" / "2026-11-11-STDHL-template2.docx"
# La configuration par défaut du programme (config_default.json), lue dans un dossier temporaire : aucune base n'est
# lue ni touchée, et le jeu de test ne dépend pas des réglages d'une base.
_config_copy = Path(tempfile.mkdtemp()) / "config.json"
# Exigences : NXV_JEU_REQ_006, NXV_JEU_REQ_007.
cfg = Configuration(_config_copy)   # lecture seule : règles IADT/MOC, textes du plan
# Exigence : NXV_JEU_REQ_004.
rng = random.Random(20260101)

RELEASE = "A"
TOMES = range(1, 11)
SYSTEM = "TOP"
OTHERS = [f"PLT{k}_N-1" for k in range(1, 10)]   # plateformes déléguées autres que TOP
PLATFORMS = [SYSTEM] + OTHERS
KEY_SHARE, SPECIAL_SHARE = 0.02, 0.03          # part des exigences importées clés, et spéciales
KEY_AND_SPECIAL = 0.20                        # chance qu'une exigence clé soit aussi spéciale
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
COMPLETE_MISSING_SECOND = 0.50                # TOP complet : idem (PARTIALLY PASSED), tirage à part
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


produced.clear()


# ====================================================================== exigences
def releases_text(with_a):
    """Une liste de releases, avec ou sans A."""
    choices = [["A"], ["A", "B"], ["A", "C"], ["A", "B", "C"]] if with_a else [["B"], ["C"], ["B", "C"]]
    return ", ".join(rng.choice(choices))


def tome_platforms():
    """{tome: [plateformes]} : pour chaque tome, de 1 à 3 plateformes autres que TOP, tirées au hasard parmi OTHERS ;
    le tirage est refait tant qu'une plateforme n'est d'aucun tome, pour que chacune ait des exigences (et ses fiches).
    Exigence : NXV_JEU_REQ_002."""
    while True:
        drawn = {k: sorted(rng.sample(OTHERS, rng.randint(1, 3)), key=lambda p: int(p[3:].split("_")[0]))
                 for k in TOMES}
        if set(OTHERS) <= {p for own in drawn.values() for p in own}:
            return drawn


def make_requirements():
    """{tome: [exigence]} : chaque exigence avec id, title, releases (texte), iadt, moc, delegation, validation (texte),
    imported (release A dans ses releases), state (to_qualify, qualified, out_of_scope).
    Exigences : NXV_JEU_REQ_002, NXV_JEU_REQ_006."""
    rules = cfg.get("iadt_moc_rules")
    tomes = {}
    for k in TOMES:
        reqs = []
        own = TOME_PLATFORMS[k]
        for n in range(1, rng.randint(110, 150) + 1):
            imported = rng.random() >= 0.15
            iadt = rng.choices(["T", "A", "D", "I"], [50, 20, 20, 10])[0]
            delegation = SYSTEM if rng.random() < 0.40 else rng.choice(own)
            draw = rng.random()
            if draw < 0.08:
                state, validation = "qualified", rng.choice(["QUALIFIE", "A, QUALIFIE"])
            elif draw < 0.16:
                state, validation = "out_of_scope", releases_text(False)
            else:
                state, validation = "to_qualify", releases_text(True)
            reqs.append({"id": f"SSS_TOME{k}_REQ_{n:03d}",
                         "title": f"{rng.choice(SUBJECTS)} doit {rng.choice(VERBS)} {rng.choice(OBJECTS)} "
                                  f"{rng.choice(CONDITIONS)}",
                         "releases": releases_text(True) if imported else releases_text(False),
                         "iadt": iadt, "moc": rng.choice(rules[iadt]), "delegation": delegation,
                         "validation": validation, "imported": imported, "state": state})
        tomes[k] = reqs
    mark_key_special([r for reqs in tomes.values() for r in reqs])
    return tomes


def mark_key_special(reqs):
    """Donne à chaque exigence ses champs is_key et is_special, sur l'ensemble des tomes : KEY_SHARE et SPECIAL_SHARE des
    exigences importées (arrondi, au moins une) ; chaque exigence clé est aussi spéciale avec la chance
    KEY_AND_SPECIAL, les autres spéciales sont prises parmi les exigences non clés. Tirage à part."""
    draw = random.Random(20261218)
    for r in reqs:
        r["is_key"] = r["is_special"] = False
    pool = [r for r in reqs if r["imported"]]
    count = lambda share: max(1, round(share * len(pool)))
    keys = draw.sample(pool, count(KEY_SHARE))
    for r in keys:
        r["is_key"], r["is_special"] = True, draw.random() < KEY_AND_SPECIAL
    others = [r for r in pool if not r["is_key"]]
    for r in draw.sample(others, max(0, count(SPECIAL_SHARE) - sum(r["is_special"] for r in keys))):
        r["is_special"] = True


# Exigence : NXV_JEU_REQ_001.
def write_requirements(tomes):
    folder = BASE / "exigences"
    for k, reqs in tomes.items():
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Exigences"
        ws.append(["ID", "Titre de l'exigence", "Specification releases", "IADT", "MOC", "Délégation",
                   "Validation releases", "Clé", "Spéciale"])
        for r in reqs:
            ws.append([r["id"], r["title"], r["releases"], r["iadt"], r["moc"], r["delegation"], r["validation"],
                       "oui" if r["is_key"] else None, "oui" if r["is_special"] else None])
        for col, width in zip("ABCDEFGHI", (20, 90, 22, 8, 9, 13, 22, 8, 10)):
            ws.column_dimensions[col].width = width
        save_workbook(wb, produced.add(folder / f"2026-01-01-tome{k}.xlsx"))


# Exigences : NXV_JEU_REQ_001, NXV_JEU_REQ_006.
def write_plans(tomes):
    folder = BASE / "plans"
    texts = {"to_qualify": cfg.get("plan_validation_to_qualify"), "qualified": cfg.get("plan_validation_qualified"),
             "out_of_scope": cfg.get("plan_validation_out_of_scope")}
    header = ["Exigence", "Méthodes de test V&V", "IADT", "MOC", "Délégation", "Validation"]
    for k, reqs in tomes.items():
        rows = [[f"{r['id']} {r['title']}", f"V&V [{r['delegation']}] : méthode de test et moyens", r["iadt"],
                 r["moc"], r["delegation"], texts[r["state"]]] for r in reqs if r["imported"]]
        write_docx(folder / f"2026-01-01_PA_TOME{k}_A-plan.docx",
                   [p(f"Plan d'acceptation TOME{k}", "Titre"), p(f"TOME{k} — release {RELEASE}", "Titre2"),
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
# Exigence : NXV_JEU_REQ_001.
def write_stdhl_format1(path, k, tests):
    body = [p(f"STDHL TOME{k}", "Titre"), p("Description des tests", "Titre1")]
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
    liste « Exigences associées », test cases et leurs phases (une exigence par phase).
    Exigence : NXV_JEU_REQ_001."""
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
    sinon tiré (NOT_RUN, FAILED ou PASSED) avec `draw` (rng par défaut).
    Exigences : NXV_JEU_REQ_009, NXV_JEU_REQ_010."""
    if by_requirement:
        return "FAILED" if any(r["id"] in FAILED_IDS for r in reqs) else "PASSED"
    x = (draw or rng).random()
    return "NOT_RUN" if x < not_run else "FAILED" if x < not_run + failed else "PASSED"


def write_campaign(path, tests, not_run, failed, by_requirement=False, extra_cases=None, extra_tests=None,
                   extra_draw=None):
    """Une fiche au format campagne : un TestSuite par test, un TestCase par test case, un TestStep par exigence.
    `extra_cases` {test: [(nom, exigences)]} : test cases ajoutés à la fin de leur test, `extra_tests` {test: [(nom,
    exigences)]} : tests ajoutés à la fin ; leurs résultats sont tirés avec `extra_draw`, pour ne pas changer les
    autres tirages. Renvoie le nombre de test cases par résultat.
    Exigence : NXV_JEU_REQ_001."""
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
    produced.add(path).write_text("\n".join(out) + "\n", encoding="utf-8")
    return counts


def unasked(tests, asked, draw, avoid=()):
    """Fiches de TOP : des test cases et des tests que le STDHL ne demande pas, UNASKED (5 %) du nombre de test cases
    et du nombre de tests de la fiche `tests` (au moins un de chaque). Un test case en plus prend la suite des test
    cases que le STDHL `asked` {test: [test cases]} demande pour son test ; un test en plus, SYS_SUP_TOMEk_95n, cite des
    exigences du tome k que la fiche couvre déjà (la couverture ne change pas). Les exigences de `avoid` (FAILED_IDS,
    chacune seule dans son test case) ne sont pas reprises. Renvoie (test cases {test: [(nom, exigences)]}, tests {test:
    [(nom, exigences)]}).
    Exigence : NXV_JEU_REQ_009."""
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
        by_tome.setdefault(int(re.match(r"SSS_TOME(\d+)_", r["id"])[1]), []).append(r)
    extra_tests = {}
    for n, k in enumerate(draw.sample(sorted(by_tome), min(n_tests, len(by_tome))), 1):
        own = by_tome[k]
        extra_tests[f"SYS_SUP_TOME{k}_{950 + n}"] = [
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
    """TOP partiel : pour une part des exigences demandées par deux tests, l'un des deux retiré (PARTIEL).
    Renvoie (tests, numéros concernés).
    Exigence : NXV_JEU_REQ_009."""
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


def complete_without_second(tests, rate, draw, avoid):
    """TOP complet : pour une part des exigences demandées par deux tests (hors `avoid`, les FAILED seules dans leur
    test case), le second test retiré (PARTIEL, donc PARTIALLY PASSED) ; tirage `draw` à part, pour ne changer aucun
    autre fichier du jeu de test. Renvoie (tests, numéros concernés).
    Exigence : NXV_JEU_REQ_010."""
    of = {}
    for t, cases in tests.items():
        for r in requirements_of_tests({t: cases}):
            of.setdefault(r["id"], []).append(t)
    two = sorted(i for i, ts in of.items() if len(ts) > 1 and i not in avoid)
    chosen = set(draw.sample(two, round(rate * len(two)))) if two else set()
    out = {}
    for t, cases in tests.items():
        kept = [[r for r in c if not (r["id"] in chosen and of[r["id"]][-1] == t)] for c in cases]
        kept = [c for c in kept if c]
        if kept:
            out[t] = kept
    return out, sorted(chosen)


# ====================================================================== génération
TOME_PLATFORMS = tome_platforms()
tomes = make_requirements()
TITLES = {r["id"]: r["title"] for reqs in tomes.values() for r in reqs}
KEY_IDS, SPECIAL_IDS = ([r["id"] for reqs in tomes.values() for r in reqs if r[f]] for f in ("is_key", "is_special"))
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
    names = [f"SYS_{FAMILIES[(k + n) % len(FAMILIES)]}_TOME{k}_{n:03d}" for n in range(1, n_tests + 1)]
    stdhl_tests[k] = build_tests(cited, names, f"STDHL tome{k}")
# Une exigence peut être spécifiée dans plusieurs STDHL : le STDHL de chaque tome a aussi un test SYS_INTER_TOMEk_800,
# qui cite SHARED (10 %) des exigences à qualifier du tome suivant déjà citées par le STDHL de ce tome, en test cases
# suivant make_cases (tirage à part, pour ne pas changer les autres tirages du STDHL).
SHARED = 0.10
cross = random.Random(20261208)
pools = {k: [r for r in requirements_of_tests(stdhl_tests[k]) if r["state"] == "to_qualify"] for k in TOMES}
shared = {}
for k in TOMES:
    pool = pools[k % len(TOMES) + 1]
    shared[k] = cross.sample(pool, max(1, round(SHARED * len(pool))))
    stdhl_tests[k][f"SYS_INTER_TOME{k}_800"] = make_cases(shared[k], cross)
for k in TOMES:
    write_stdhl_format1(BASE / "stdhl" / "perTome" / f"2026-01-01_TEST_STDHL_TOME{k}_rev1.docx", k, stdhl_tests[k])
every_test = {t: cases for k in TOMES for t, cases in stdhl_tests[k].items()}
write_stdhl_format2(BASE / "stdhl" / "unique" / "2026-01-01_TEST_STDHL_UNIQUE_rev1.docx", "STDHL de tous les tomes",
                    every_test)
complete_tests = dict(every_test)
for k in TOMES:
    complete_tests[f"SYS_COMP_TOME{k}_900"] = make_cases(left_out[k], cross)
# Couverture complète : COMPLETE_FAILED des exigences à qualifier de toutes les plateformes sont FAILED, chacune seule
# dans son test case (dans le STDHL complet comme dans les fiches), pour que son échec ne touche pas les autres.
all_expected = [r for k in TOMES for r in imported[k] if r["state"] == "to_qualify"]
FAILED_IDS = {r["id"] for r in rng.sample(all_expected, round(COMPLETE_FAILED * len(all_expected)))}


def failed_alone(tests):
    """Les tests avec chaque exigence de FAILED_IDS retirée de ses test cases et mise seule dans un test case.
    Exigence : NXV_JEU_REQ_010."""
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
partial_rows, complete_rows, missing_tests, complete_missing = [], [], [], []
TESTED_TOP = set()                # exigences de TOP dans sa fiche partielle
extra = random.Random(20261209)   # tests et test cases que le STDHL ne demande pas (fiches de TOP)
UNASKED_ROWS = {}                 # fiche de TOP -> (test cases en plus, tests en plus), pour LISEZMOI
for pl in PLATFORMS:
    own = expected[pl]
    if not own:
        continue
    if pl == SYSTEM:
        complete = {t: [[r for r in c if r["state"] == "to_qualify"] for c in cases] for t, cases in complete_tests.items()}
        complete = {t: [c for c in cases if c] for t, cases in complete.items() if any(cases)}
        complete, complete_missing = complete_without_second(complete, COMPLETE_MISSING_SECOND,
                                                             random.Random(20261213), FAILED_IDS)
    else:
        # Les tests de la plateforme (règle des tests) : la fiche partielle en garde une partie ; la fiche complète les
        # prend tous, chaque exigence FAILED seule dans son test case.
        own_tests = {}
        for k in TOMES:
            mine = [r for r in own if r["id"].startswith(f"SSS_TOME{k}_")]
            if mine:
                n_tests = max(2, min(3, round(len(mine) / 10))) if len(mine) > 1 else 1
                names = [f"ESSAI_{pl}_TOME{k}_{n:03d}" for n in range(1, n_tests + 1)]
                own_tests.update(build_tests(mine, names, f"{pl} tome{k}"))
        complete = failed_alone(own_tests)
    rate = rng.uniform(COVERAGE_MIN, COVERAGE_MAX)
    covered = {r["id"] for r in rng.sample(own, round(rate * len(own)))}
    partial = restricted(complete, covered) if pl == SYSTEM else restricted(own_tests, covered)
    if pl == SYSTEM:
        partial = restricted(every_test, covered)
        partial, chosen = without_second_tests(partial, MISSING_SECOND_TEST)
        missing_tests = chosen
        TESTED_TOP = {r["id"] for r in requirements_of_tests(partial)}
    # Fiches de TOP : UNASKED (5 %) de test cases et de tests en plus, que le STDHL ne demande pas (importés, signalés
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

# ====================================================================== fiches Robot
# Une fiche Robot (.robot) par test des STDHL par tome : le code qui produit les fichiers de résultats. Tirage à part (ROBOT
# ci-dessous), pour ne changer aucun autre fichier du jeu de test.
ROBOT_DUPLICATE = 0.30          # part des exigences d'une fiche citées par au moins deux de ses test cases
ROBOT_UNCOVERED = 0.05          # part des exigences de TOP à qualifier citées par le STDHL, dans aucune fiche Robot
ROBOT_MISSING_IN_TEST = 0.05    # part de ces exigences (parmi celles à deux tests) absentes de la fiche de l'un d'eux
ROBOT_EXTRA_REQ = 0.03          # part de ces exigences ajoutées à une fiche dont le STDHL ne les demande pas
ROBOT_UNASKED = 0.05            # tests en plus (fiches SYS_SUP_TOMEk_96n), que le STDHL ne demande pas
ROBOT_OTHER_PLATFORM = (0.15, 0.30)   # part des exigences d'une fiche déléguées à une autre plateforme que TOP
ROBOT_VARIABLES = 0.40          # part des test cases qui donnent leurs exigences par des variables ${…}
ROBOT_NESTED = 0.10             # part des variables qui contiennent une autre variable
ROBOT_TAB = 0.30                # part des fichiers décalés par des tabulations (sinon 4 espaces)
ROBOT_OTHER_TAGS = 0.70         # part des fiches dont la documentation a d'autres balises (@author…)
ROBOT_DECLARED_VARIABLES = 0.50  # part des test cases dont les variables sont reprises dans la documentation
ROBOT_CONTINUED = 0.30          # part des arguments requirements= écrits sur une ligne de suite « ... »
ROBOT_MORE_ARGS = 0.30          # part des appels où d'autres arguments suivent requirements=
AUTHORS = ["J. Martin", "P. Durand", "C. Bernard", "L. Petit", "M. Moreau"]
STATUSES = ["brouillon", "en cours", "relu", "validé"]
COMMENTS = ["à rejouer après chaque livraison", "dépend du simulateur", "cas limite", "repris de la campagne V1"]
robot_draw = random.Random(20261213)
by_id = {r["id"]: r for k in TOMES for r in imported[k]}
tome_of_test = lambda t: int(re.search(r"TOME(\d+)", t)[1])
# Les exigences de chaque test, d'après les STDHL par tome.
robot_reqs = {t: [r["id"] for r in requirements_of_tests({t: cases})] for t, cases in every_test.items()}
top_cited = sorted({i for ids in robot_reqs.values() for i in ids
                    if by_id[i]["delegation"] == SYSTEM and by_id[i]["state"] == "to_qualify"})
robot_uncovered = sorted(robot_draw.sample(top_cited, round(ROBOT_UNCOVERED * len(top_cited))))
for t in robot_reqs:
    robot_reqs[t] = [i for i in robot_reqs[t] if i not in robot_uncovered]
tests_of = {}
for t, ids in robot_reqs.items():
    for i in ids:
        tests_of.setdefault(i, []).append(t)
several = sorted(i for i in top_cited if len(tests_of.get(i, [])) > 1)
robot_missing = {}   # exigence -> test dont la fiche Robot ne la cite pas (PARTIEL à l'étape Robot)
for i in robot_draw.sample(several, min(len(several), round(ROBOT_MISSING_IN_TEST * len(top_cited)))):
    t = robot_draw.choice(tests_of[i])
    robot_reqs[t].remove(i)
    robot_missing[i] = t
robot_extra = {}     # exigence -> test dont la fiche Robot la cite sans que le STDHL la demande
coded = sorted({i for ids in robot_reqs.values() for i in ids if i in top_cited})
for i in robot_draw.sample(coded, round(ROBOT_EXTRA_REQ * len(top_cited))):
    choices = [t for t in robot_reqs if i not in robot_reqs[t] and i not in robot_missing
               and tome_of_test(t) == int(i.split("_")[1][len("TOME"):])]
    if choices:
        t = robot_draw.choice(sorted(choices))
        robot_reqs[t].append(i)
        robot_extra[i] = t
robot_unasked = []
for n in range(1, max(1, round(ROBOT_UNASKED * len(robot_reqs))) + 1):
    k = robot_draw.choice(list(TOMES))
    pool = sorted(i for i in coded if int(i.split("_")[1][len("TOME"):]) == k)
    t = f"SYS_SUP_TOME{k}_{960 + n}"
    robot_reqs[t] = robot_draw.sample(pool, min(len(pool), robot_draw.randint(2, 6)))
    robot_unasked.append(t)
# Exigences d'une autre plateforme ajoutées à chaque fiche (signalées et non importées à l'import).
robot_other = {}
for t in robot_reqs:
    k = tome_of_test(t)
    pool = sorted(r["id"] for r in imported[k] if r["delegation"] != SYSTEM and r["state"] == "to_qualify")
    share = robot_draw.uniform(*ROBOT_OTHER_PLATFORM)
    n = min(len(pool), round(share / (1 - share) * len(robot_reqs[t])))
    robot_other[t] = robot_draw.sample(pool, n)


def robot_cases(ids, draw):
    """Les test cases d'une fiche Robot : [[exigences]]. Leur nombre suit CASE_COUNTS (au moins 2, et assez pour
    PER_CASE exigences au plus par test case) ; chaque exigence est dans un test case, ROBOT_DUPLICATE d'entre elles
    dans un second.
    Exigence : NXV_JEU_REQ_011."""
    ids = list(ids)
    draw.shuffle(ids)
    n_cases = max(2, case_count(draw), math.ceil(len(ids) / PER_CASE))
    n_cases = min(n_cases, max(2, len(ids)))
    cases = [[] for _ in range(n_cases)]
    for n, i in enumerate(ids):
        cases[n % n_cases].append(i)
    for i in draw.sample(ids, round(ROBOT_DUPLICATE * len(ids))):
        draw.choice([c for c in cases if i not in c]).append(i)
    return [c for c in cases if c]


def robot_file(test, ids, draw):
    """Le texte d'une fiche Robot, selon la syntaxe de Robot Framework : sections Settings, Variables, Test Cases et
    Keywords. Les exigences `ids` sont déclarées par la balise @requirements: de la documentation de *** Settings ***
    (sur plusieurs lignes de suite), et codées par l'argument requirements= des mots clés des test cases (en clair,
    par des variables, ou les deux). Renvoie (texte, nombre de test cases).
    Exigences : NXV_JEU_REQ_001, NXV_JEU_REQ_011."""
    tab = draw.random() < ROBOT_TAB
    ind, sep = ("\t", "\t") if tab else ("    ", "    ")
    variables = ["${DELAI}" + sep + f"{draw.choice([100, 200, 500])} ms"]
    body, declared = [], []
    cases = robot_cases(ids, draw)
    for n, case in enumerate(cases, 1):
        words = list(case)
        if draw.random() < ROBOT_VARIABLES:
            # Une partie des exigences (toutes, ou les premières) dans une variable ; parfois deux variables, la
            # seconde contenant la première.
            cut = len(case) if draw.random() < 0.5 or len(case) < 2 else draw.randint(1, len(case) - 1)
            joined = lambda xs: draw.choice([", ", ","]).join(xs)
            name = f"${{exigences_cas_{n}}}"
            if draw.random() < ROBOT_NESTED:
                # La seconde variable contient la première, et les autres exigences de la partie s'il y en a.
                half = max(1, cut // 2)
                inner = f"${{base_cas_{n}}}"
                variables.append(inner + sep + joined(case[:half]))
                variables.append(name + sep + inner + (", " + joined(case[half:cut]) if case[half:cut] else ""))
            else:
                variables.append(name + sep + joined(case[:cut]))
            words = [name] + case[cut:]
        # La documentation déclare les mêmes exigences, par les mêmes variables ou en clair.
        declared += words if draw.random() < ROBOT_DECLARED_VARIABLES else case
        body.append(f"{draw.choice(ACTIONS)} {n}")
        calls = [f"{ind}{draw.choice(ACTIONS)}" + (f"{sep}${{DELAI}}" if draw.random() < 0.3 else "")
                 for _ in range(draw.randint(1, 3))]
        k = draw.randrange(len(calls))
        argument = "requirements=" + draw.choice([", ", ","]).join(words)
        more = f"{sep}{draw.choice(['timeout=30', 'retries=3', 'mode=nominal'])}" if draw.random() < ROBOT_MORE_ARGS \
            else ""
        if draw.random() < ROBOT_CONTINUED:
            calls[k:k + 1] = [calls[k], f"{ind}...{sep}{argument}{more}"]
        else:
            calls[k] += f"{sep}{argument}{more}"
        body += calls
        body.append("")
    declared = list(dict.fromkeys(declared))
    chunks = [declared[k:k + 4] for k in range(0, len(declared), 4)] or [[]]
    lines = [", ".join(c) + ("," if k < len(chunks) - 1 else "") for k, c in enumerate(chunks)]
    tags = [f"@title: Fiche Robot du test {test}"]
    if draw.random() < ROBOT_OTHER_TAGS:
        tags += [f"@author: {draw.choice(AUTHORS)}", f"@writingStatus: {draw.choice(STATUSES)}"]
        if draw.random() < 0.5:
            tags.append(f"@comment: {draw.choice(COMMENTS)}")
    documentation = [f"Documentation{sep}{tags[0]}", *(f"...{sep}{x}" for x in tags[1:]),
                     f"...{sep}@requirements: {lines[0]}".rstrip(), *(f"...{sep}{x}" for x in lines[1:])]
    text = "\n".join(["*** Settings ***", *documentation, f"Library{sep}OperatingSystem",
                      f"Resource{sep}../commun/mots_cles.resource", "",
                      "*** Variables ***", *variables, "", "*** Test Cases ***", *body,
                      "*** Keywords ***", "Lancer le scénario nominal", f"{ind}Log{sep}scénario nominal", ""])
    return text, len(cases)


ROBOT_ROWS = []   # (fichier, test, test cases, exigences de TOP, d'une autre plateforme, dans plusieurs test cases)
for t in sorted(robot_reqs, key=lambda x: (tome_of_test(x), x)):
    ids = robot_reqs[t] + robot_other[t]
    text, n_cases = robot_file(t, ids, robot_draw)
    name = f"2026-01-01_{t}.robot"
    produced.add(BASE / "robot" / name).write_text(text, encoding="utf-8", newline="\n")
    ROBOT_ROWS.append((name, t, n_cases, len(robot_reqs[t]), len(robot_other[t])))
# Chiffres attendus à l'étape Robot (scénario 1 : STDHL par tome, toutes les fiches Robot), sur les exigences de TOP
# à qualifier : OK quand les fiches Robot de tous les tests que le STDHL lui donne la citent, PARTIEL quand
# certaines seulement, MANQUANT quand aucune fiche Robot ne la cite ; par Analyse ou Inspection, une exigence qu'aucune
# ne cite n'y est pas attendue (NON ATTENDUE).
top_all = sorted(r["id"] for k in TOMES for r in imported[k] if r["delegation"] == SYSTEM and r["state"] == "to_qualify")
stdhl_of = {}
for t, cases in every_test.items():
    for r in requirements_of_tests({t: cases}):
        stdhl_of.setdefault(r["id"], set()).add(t)


def robot_figures(reqs_by_test):
    """(OK, PARTIEL, MANQUANT) à l'étape Robot avec les fiches Robot `reqs_by_test` {test: [exigences]}.
    Exigences : NXV_JEU_REQ_011, NXV_JEU_REQ_015."""
    coded_by = {}
    for t, ids in reqs_by_test.items():
        for i in ids:
            coded_by.setdefault(i, set()).add(t)
    ok = [i for i in top_all if i in coded_by and stdhl_of.get(i, set()) <= coded_by[i]]
    test = [i for i in top_all if i in coded_by and not stdhl_of.get(i, set()) <= coded_by[i]]
    return ok, test, [i for i in top_all if i not in coded_by and by_id[i]["iadt"] not in ("A", "I")]


robot_ok, robot_test_missing, robot_ko = robot_figures(robot_reqs)

# Versions des fiches Robot, à importer l'une après l'autre : le test est le nom du fichier sans la date, la nouvelle
# version remplace donc celle du même test. v2 (2026-02-01) : la moitié des fiches à qui il manque des exigences
# demandées par le STDHL les reçoivent ; ROBOT_V2_DROP autres fiches perdent une exigence qu'elles étaient seules à
# coder. v3 (2026-03-01) : toutes les fiches qui ont encore des manques sont complétées (seules restent MANQUANT les
# exigences laissées de côté par le STDHL). Retour arrière : une version 2025-12-01, plus ancienne que celle importée.
ROBOT_V2_DROP = 3
asked_by = {t: [r["id"] for r in requirements_of_tests({t: cases}) if r["id"] in top_all]
            for t, cases in every_test.items()}
gaps = lambda reqs: sorted(t for t in asked_by if t in reqs and any(i not in reqs[t] for i in asked_by[t]))
v1 = {t: list(ids) for t, ids in robot_reqs.items()}
v2 = {t: list(ids) for t, ids in v1.items()}
v2_fixed = sorted(robot_draw.sample(gaps(v1), len(gaps(v1)) // 2))
for t in v2_fixed:
    v2[t] += [i for i in asked_by[t] if i not in v2[t]]
v2_dropped = {}
for t in robot_draw.sample(sorted(t for t in v1 if t not in v2_fixed and t not in robot_unasked), len(v1) - len(v2_fixed) - len(robot_unasked)):
    alone = [i for i in v2[t] if i in top_all and sum(i in ids for ids in v2.values()) == 1]
    if alone and len(v2_dropped) < ROBOT_V2_DROP:
        v2_dropped[t] = robot_draw.choice(alone)
        v2[t].remove(v2_dropped[t])
v3 = {t: list(ids) for t, ids in v2.items()}
v3_fixed = gaps(v2)
for t in v3_fixed:
    v3[t] += [i for i in asked_by[t] if i not in v3[t]]
# Exigence : NXV_JEU_REQ_012.
ROBOT_VERSIONS = []   # (dossier, tests réécrits, (OK, PARTIEL, MANQUANT) après import)
for folder, reqs, changed in (("2026-02-01", v2, sorted(set(v2_fixed) | set(v2_dropped))),
                              ("2026-03-01", v3, v3_fixed)):
    out = BASE / "robot" / "versions" / folder
    for t in changed:
        produced.add(out / f"{folder}_{t}.robot").write_text(robot_file(t, reqs[t] + robot_other[t], robot_draw)[0],
                                                             encoding="utf-8", newline="\n")
    ROBOT_VERSIONS.append((folder, changed, robot_figures(reqs)))
robot_back = sorted(v3_fixed or v1)[0]
produced.add(BASE / "robot" / "versions" / "retour-arriere" / f"2025-12-01_{robot_back}.robot").write_text(
    robot_file(robot_back, v1[robot_back] + robot_other[robot_back], robot_draw)[0], encoding="utf-8", newline="\n")

# ====================================================================== justificatifs et faits techniques
# Tirage à part, pour ne changer aucun autre fichier du jeu de test.
JUSTIF_LEFT, JUSTIF_FAILED = 3, 2   # exigences laissées À JUSTIFIER ; justificatifs non conformes
# Faits techniques : numéro, description, sévérité (écrite en minuscules une fois : la casse ne compte pas), nombre
# d'exigences.
FACTS = (("FT-2026-001", "Perte de la liaison après deux heures d'essai", "Bloquant", 2),
         ("FT-2026-002", "Affichage figé après un changement de session", "Majeur", 1),
         ("FT-2026-003", "Horodatage décalé d'une seconde", "mineur", 1),
         ("FT-2026-004", "Documentation à corriger", "Mineur", 0))
# La liste revue, qui remplace la première : FT-2026-001 passe Majeur, FT-2026-002 change de description, FT-2026-003
# est retiré, FT-2026-005 est nouveau (une exigence, tirage à part).
REVIEWED = {"FT-2026-001": (None, "Majeur"), "FT-2026-002": ("Affichage figé après deux changements de session", None),
            "FT-2026-003": "retiré"}
NEW_FACT = ("FT-2026-005", "Perte de trame au démarrage", "Bloquant")
FACT_HEADERS = ["Numéro", "Description", "Sévérité", "Exigences"]
paper_draw = random.Random(20261220)
review_draw = random.Random(20261225)


def write_table(path, title, rows, widths):
    """Écrit un classeur d'une feuille : `rows`, en-tête compris, et la largeur de ses colonnes.
    Exigence : NXV_JEU_REQ_001."""
    wb = openpyxl.Workbook()
    wb.active.title = title
    for row in rows:
        wb.active.append(row)
    for col, width in zip("ABCDE", widths):
        wb.active.column_dimensions[col].width = width
    save_workbook(wb, produced.add(path))


to_justify = [i for i in top_all if by_id[i]["iadt"] in ("A", "I") and i not in TESTED_TOP]
justif_left = sorted(paper_draw.sample(to_justify, JUSTIF_LEFT))
justified = [i for i in to_justify if i not in justif_left]
justif_failed = sorted(paper_draw.sample(justified, JUSTIF_FAILED))
write_table(BASE / "justificatifs" / "2026-01-01-justificatifs.xlsx", "Justificatifs",
            [["ID", "Méthode", "Référence", "Conclusion", "Date"]]
            + [[i, {"A": "Analyse", "I": "Inspection"}[by_id[i]["iadt"]],
                f"{'NA' if by_id[i]['iadt'] == 'A' else 'PV'}-2026-{n:03d}",
                "non conforme" if i in justif_failed else "conforme", f"{paper_draw.randint(1, 28):02d}/09/2026"]
               for n, i in enumerate(justified, 1)], (22, 12, 16, 15, 12))
fact_pool = sorted(r["id"] for pl, reqs in expected.items() if pl != SYSTEM for r in reqs)
facts = [(number, text, severity, sorted(paper_draw.sample(fact_pool, n))) for number, text, severity, n in FACTS]
write_table(BASE / "faits-techniques" / "2026-01-01-faits-techniques.xlsx", "Faits techniques",
            [FACT_HEADERS] + [[number, text, severity, ", ".join(ids) or None]
                              for number, text, severity, ids in facts],
            (16, 50, 12, 45))
fact_ids = sorted({i for *_, ids in facts for i in ids})
reviewed = [(number, (REVIEWED.get(number) or (None, None))[0] or text,
             (REVIEWED.get(number) or (None, None))[1] or severity, ids)
            for number, text, severity, ids in facts if REVIEWED.get(number) != "retiré"]
reviewed.append((*NEW_FACT, sorted(review_draw.sample([i for i in fact_pool if i not in fact_ids], 1))))
write_table(BASE / "faits-techniques" / "remplacement" / "2026-02-01-faits-techniques-revue.xlsx", "Faits techniques",
            [FACT_HEADERS] + [[number, text, severity, ", ".join(ids) or None]
                              for number, text, severity, ids in reviewed], (16, 50, 12, 45))
reviewed_ids = sorted({i for *_, ids in reviewed for i in ids})
back_to_qualify = [i for i in fact_ids if i not in reviewed_ids]     # plus aucun fait technique
newly_out = [i for i in reviewed_ids if i not in fact_ids]           # hors scope par le nouveau fait

# ====================================================================== LISEZMOI
n_imported = sum(len(v) for v in imported.values())
n_rejected = sum(len(v) for v in tomes.values()) - n_imported
top_expected = len(expected[SYSTEM])
CASE_SPREAD = [sum(a <= n <= b for n in CASE_SIZES) for a, b, _ in CASE_COUNTS]
lines = ["# Jeu de test de NEXUS-V", "",
         "Généré par `generateurs/generer_base_test.py` (tirage reproductible) : toute la chaîne, des exigences aux "
         "fichiers de résultats. Régénérer depuis `nexus-v/programme` : "
         "`python ../../base-test/generateurs/generer_base_test.py ../../base-test`.", "",
         "Configuration de la base : release A, plateforme de niveau système TOP, plateformes TOP et PLT1_N-1 à "
         "PLT9_N-1, processus avec plan d'acceptation et STDHL.", "",
         "## Contenu", "",
         f"- `exigences/` : 10 tomes, {n_imported} exigences importées ; {n_rejected} lignes sans la release A sont "
         "ignorées à l'import. " + f"{len(KEY_IDS)} exigences clés, {len(SPECIAL_IDS)} spéciales, dont "
         f"{len(set(KEY_IDS) & set(SPECIAL_IDS))} les deux ({100 * KEY_SHARE:g} % et {100 * SPECIAL_SHARE:g} % des exigences importées ; une exigence clé a "
         f"{100 * KEY_AND_SPECIAL:g} % de chances d'être aussi spéciale). Délégations de chaque tome, outre TOP : "
         + "; ".join(f"tome{k} : {', '.join(TOME_PLATFORMS[k])}" for k in TOMES) + ".",
         "- `plans/` : un plan par tome, identique à ses exigences.",
         "- `stdhl/perTome/` : un STDHL par tome (format 1). Il cite les exigences de TOP à qualifier, sauf "
         f"{sum(len(v) for v in left_out.values())} laissées de côté (STDHL MANQUANT, ou NON ATTENDUE par Analyse ou "
         "Inspection), et quelques exigences de TOP qualifiées ou hors scope (Information). Une exigence pouvant être spécifiée dans plusieurs STDHL, le test "
         f"SYS_INTER_TOMEk_800 de chaque STDHL cite {round(SHARED * 100)} % des exigences à qualifier du tome suivant, "
         "déjà citées par le STDHL de ce tome (aucun message) : "
         + "; ".join(f"tome{k} : {', '.join(r['id'] for r in shared[k])}" for k in TOMES) + ".",
         "- `stdhl/unique/` : les mêmes tests en un document (format 2), à importer à la place des STDHL par tome.",
         "- `stdhl/complet/` : le STDHL unique plus les exigences laissées de côté : toutes les exigences de TOP à "
         "qualifier y sont.",
         "- `fiches/plateformes/` : couverture partielle (format campagne, avec résultats), une fiche par plateforme. "
         f"Pour TOP, {len(missing_tests)} exigences demandées par deux tests n'ont que l'un des deux (PARTIEL) : "
         f"{', '.join(missing_tests)}.",
         "- `fiches/complet/` : couverture complète, une fiche par plateforme, TOP suivant le STDHL complet ; "
         f"pour TOP, {len(complete_missing)} exigences demandées par deux tests n'ont que l'un des deux (PARTIEL, "
         f"donc PARTIALLY PASSED) : {', '.join(complete_missing)}.",
         f"- `robot/` : {len(ROBOT_ROWS)} fiches Robot (.robot), une par test des STDHL par tome plus "
         f"{len(robot_unasked)} tests que le STDHL ne demande pas ({', '.join(robot_unasked)}), sur des exigences "
         "déjà codées (Information « test demandé par aucun STDHL »). Le test est le nom du fichier. Les exigences sont "
         "déclarées par @requirements: dans la documentation de *** Settings *** et codées par requirements= dans "
         "les mots clés des test cases, en clair ou par des variables ; les deux listes sont les mêmes. "
         f"{len(robot_uncovered)} exigences de TOP à qualifier citées par le STDHL ne sont dans aucune fiche Robot "
         f"(MANQUANT à l'étape Robot, ou NON ATTENDUE par Analyse ou Inspection) : {', '.join(robot_uncovered)}. {len(robot_missing)} exigences demandées par deux "
         "tests sont absentes de la fiche de l'un d'eux (PARTIEL à l'étape Robot) : "
         + ", ".join(f"{i} ({t})" for i, t in sorted(robot_missing.items())) + f". {len(robot_extra)} exigences sont "
         "citées par une fiche dont le STDHL ne les demande pas (Information) : "
         + ", ".join(f"{i} ({t})" for i, t in sorted(robot_extra.items())) + ". Chaque fiche cite aussi des "
         "exigences d'une autre plateforme que TOP (Information, non importées).",
         f"- `justificatifs/` : un classeur de {len(justified)} justificatifs, pour les exigences de TOP à qualifier par "
         "Analyse ou Inspection que la couverture partielle ne couvre pas, sauf "
         f"{len(justif_left)} laissées À JUSTIFIER : {', '.join(justif_left)}. Non conformes (résultat FAILED) : "
         f"{', '.join(justif_failed)}.",
         f"- `faits-techniques/` : un classeur de {len(facts)} faits techniques, chacun avec sa description et sa "
         "sévérité ("
         + ", ".join(f"{number} {severity}" for number, _, severity, _ in facts) + " ; une sévérité est écrite en "
         "minuscules, la casse ne compte pas) ; les exigences à qualifier qu'il cite deviennent hors scope : "
         f"{', '.join(fact_ids)}. Un fait n'a pas d'exigence : "
         f"{', '.join(number for number, *_, ids in facts if not ids)}.",
         "- `faits-techniques/remplacement/2026-02-01-faits-techniques-revue.xlsx` : la liste revue, sous un autre "
         "nom ; importée après la première, elle la remplace : FT-2026-001 passe Majeur, FT-2026-002 change de "
         f"description, FT-2026-003 est retiré, {NEW_FACT[0]} ({NEW_FACT[2]}) est nouveau.",
         f"- Fiches de TOP : {round(UNASKED * 100)} % de test cases et {round(UNASKED * 100)} % de tests en plus, que "
         "le STDHL ne demande pas, sur des exigences qu'elles couvrent déjà ; ils sont importés et signalés en "
         "Information (« qu'aucun STDHL ne demande, importés », « absents du STDHL de leur test, importés »). Un test "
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
         f"- fiches Robot : {round(ROBOT_DUPLICATE * 100)} % des exigences d'une fiche citées par au moins deux de "
         f"ses test cases ; de {round(ROBOT_OTHER_PLATFORM[0] * 100)} % à {round(ROBOT_OTHER_PLATFORM[1] * 100)} % "
         f"d'exigences d'une autre plateforme ; {round(ROBOT_VARIABLES * 100)} % des test cases donnent leurs exigences "
         f"par des variables ${{…}} (en tout ou en partie), dont {round(ROBOT_NESTED * 100)} % par une variable qui en "
         f"contient une autre ; {round(ROBOT_TAB * 100)} % des fichiers décalés par des tabulations ; "
         f"{round(ROBOT_OTHER_TAGS * 100)} % des test cases ont d'autres balises (@author, @writingStatus, "
         "@comment), chacune sur sa ligne « ... » ;",
         "- STDHL au format 2 : phases vides pour 50 %, à 1 exigence pour 25 %, à 2 et 3 pour 10 % chacune, à 4 à 6 "
         "pour 5 % ; de 2 à 6 phases par test case. Obtenu : "
         + ", ".join(f"{k} exigence(s) : {v}" for k, v in PHASE_STATS.items()) + " phases.", "",
         "## Scénarios d'import", "",
         "1. **Couverture partielle** : exigences des 10 tomes, plans, STDHL par tome (ou le STDHL unique), puis "
         "chaque fiche de `fiches/plateformes/` avec la plateforme de son nom.",
         "2. **Couverture complète** (100 % à la tuile STDHL, 95 % à la tuile Résultats, 42 exigences restant PARTIEL) : dans une base vide, exigences, plans, "
         "le STDHL complet, puis chaque fiche de `fiches/complet/` avec la plateforme de son nom.",
         "3. **Étape Robot** : retenir Robot dans Configuration > Général, puis, après le scénario 1, importer toutes les "
         f"fiches de `robot/`. Attendu à l'étape Robot, sur les {len(top_all)} exigences de TOP à qualifier : "
         f"{len(robot_ok)} OK, {len(robot_test_missing)} PARTIEL, {len(robot_ko)} MANQUANT et "
         f"{len(top_all) - len(robot_ok) - len(robot_test_missing) - len(robot_ko)} NON ATTENDUE (les "
         f"{len(robot_uncovered)} non codées et les exigences laissées de côté par le STDHL ; NON ATTENDUE par Analyse "
         "ou Inspection).",
         "4. **Versions des fiches Robot**, après le scénario 3 : importer les fichiers de `robot/versions/2026-02-01/`, "
         "puis ceux de `robot/versions/2026-03-01/`. Le test étant le nom du fichier sans la date, chaque fichier "
         "remplace la fiche Robot importée du même test (Information « la fiche Robot du test … est déjà importée » à "
         f"la vérification) ; il reste {len(v1)} fiches Robot. "
         + " ".join(f"Après {folder} ({len(changed)} fichiers) : {len(ok)} OK, {len(test)} PARTIEL, "
                    f"{len(ko)} MANQUANT." for folder, changed, (ok, test, ko) in ROBOT_VERSIONS)
         + f" En 2026-02-01, {len(v2_dropped)} fiches perdent une exigence qu'elles étaient seules à coder (À vérifier "
         "« citée par une version déjà importée de ces fiches Robot, mais plus par aucune après l'import ») : "
         + ", ".join(f"{i} ({t})" for t, i in sorted(v2_dropped.items())) + ". Enfin, `robot/versions/retour-arriere/"
         f"2025-12-01_{robot_back}.robot` est plus ancienne que la fiche importée : la vérification le signale (À "
         "vérifier « … est plus récente que ce fichier »).",
         "5. **Justificatifs et faits techniques**, après le scénario 1 : importer les classeurs de `justificatifs/` et de "
         f"`faits-techniques/`. Avant, l'accueil donne {len(to_justify)} exigences à justifier ; après, "
         f"{len(justified)} justifiées, dont {len(justif_failed)} FAILED, et {len(justif_left)} à justifier. "
         f"{len(fact_ids)} exigences de plus sont hors scope. Puis vérifier et importer "
         "`faits-techniques/remplacement/2026-02-01-faits-techniques-revue.xlsx` : la vérification donne À vérifier "
         "(sévérité de FT-2026-001 : Bloquant → Majeur ; description de FT-2026-002) et Information (FT-2026-003 "
         f"supprimé avec ses associations ; nouveau fait {NEW_FACT[0]} ; liste importée de "
         "2026-01-01-faits-techniques.xlsx remplacée ; de nouveau à qualifier : "
         f"{', '.join(back_to_qualify) or 'aucune'} ; hors scope après l'import : {', '.join(newly_out)}). "
         f"Après l'import, la page Faits techniques montre {len(reviewed)} faits, tous venus de ce classeur, et "
         f"{len(reviewed_ids)} exigences sont hors scope par fait technique.", "",
         "## Règle des tests", "", "| Ensemble | Exigences | Tests | Test cases | Dans deux tests | Dans plusieurs test cases |",
         "| --- | --- | --- | --- | --- | --- |"]
lines += [f"| {key} | {s['requirements']} | {s['tests']} | {s['cases']} | {s['two_tests']} | {s['multi_cases']} |"
          for key, s in STATS.items() if key.startswith("STDHL")]
other = [s for key, s in STATS.items() if not key.startswith("STDHL")]
lines.append(f"| Fiches des autres plateformes (total) | {sum(s['requirements'] for s in other)} | "
             f"{sum(s['tests'] for s in other)} | {sum(s['cases'] for s in other)} | {sum(s['two_tests'] for s in other)} | "
             f"{sum(s['multi_cases'] for s in other)} |")
lines += ["", "## Fiches Robot", "", "| Fichier | Test | Test cases | Exigences de TOP | D'une autre plateforme |",
          "| --- | --- | --- | --- | --- |"]
lines += [f"| {n} | {t} | {c} | {top} | {o} |" for n, t, c, top, o in ROBOT_ROWS]
lines += ["", "## Fiches partielles", "", "| Fichier | Plateforme | À qualifier | Couvertes | Tests | PASSED | FAILED | NOT RUN |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
lines += [f"| {n} | {pl} | {own} | {cov} | {nt} | {c['PASSED']} | {c['FAILED']} | {c['NOT_RUN']} |"
          for n, pl, own, cov, c, nt in partial_rows]
lines += ["", "Les colonnes PASSED, FAILED et NOT RUN comptent des test cases.", "",
          "## Fiches complètes", "", "| Fichier | Plateforme | Exigences | Tests | PASSED | FAILED |",
          "| --- | --- | --- | --- | --- | --- |"]
lines += [f"| {n} | {pl} | {own} | {nt} | {c['PASSED']} | {c['FAILED']} |" for n, pl, own, c, nt in complete_rows]
# Exigences : NXV_JEU_REQ_013, NXV_JEU_REQ_014.
write_html(produced.add(BASE / "generateurs" / "LISEZMOI.html"), lines)
produced.save()
print(f"{n_imported} exigences importées, {n_rejected} ignorées ; TOP à qualifier : {top_expected}")
print(f"clés : {len(KEY_IDS)}, spéciales : {len(SPECIAL_IDS)}, les deux : {len(set(KEY_IDS) & set(SPECIAL_IDS))}")
for key, s in STATS.items():
    if key.startswith("STDHL"):
        print(f"{key} : {s['requirements']} exigences, {s['tests']} tests, {s['cases']} test cases, deux tests "
              f"{s['two_tests']} ({round(100 * s['two_tests'] / s['requirements'])} %), plusieurs test cases "
              f"{s['multi_cases']} ({round(100 * s['multi_cases'] / s['requirements'])} %)")
print("test cases par test : " + ", ".join(f"{a}-{b} : {n} ({round(100 * n / len(CASE_SIZES))} %)"
                                           for (a, b, _), n in zip(CASE_COUNTS, CASE_SPREAD)))
print(f"fiches partielles : {len(partial_rows)}, complètes : {len(complete_rows)}, PARTIEL : {len(missing_tests)}, PARTIEL (complet) : {len(complete_missing)}")
print(f"fiches Robot : {len(ROBOT_ROWS)} ; étape Robot : {len(robot_ok)} OK, {len(robot_test_missing)} PARTIEL, "
      f"{len(robot_ko)} MANQUANT sur {len(top_all)}")
print(f"à justifier : {len(to_justify)}, justificatifs : {len(justified)}, faits techniques : {len(facts)} "
      f"(revue : {len(reviewed)}, de nouveau à qualifier {back_to_qualify}, hors scope {newly_out})")
for folder, changed, (ok, test, ko) in ROBOT_VERSIONS:
    print(f"  version {folder} : {len(changed)} fichiers ; {len(ok)} OK, {len(test)} PARTIEL, {len(ko)} MANQUANT")
