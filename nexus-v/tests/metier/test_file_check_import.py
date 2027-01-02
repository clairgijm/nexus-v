#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de file_check.py : la vérification avant import annonce exactement ce que fait l'import (verdict et
couverture), sans rien écrire.

Chaque cas est vérifié sur une base temporaire, puis le même fichier y est réellement importé, et les deux résultats
sont comparés.

Exigences : NXV_CONC_REQ_033, NXV_VERIF_REQ_001, NXV_VERIF_REQ_005.
"""
import sqlite3

import pytest

from chain import OTHER_PLATFORMS, SYSTEM
from documents import (plan_file, plan_row, requirement_row, requirements_file, results_file, robot_file,
                       single_stdhl_file, stdhl_file)
from metier.file_check import file_order
from reports import Report

R1, R2, R3, R4, GHOST = "SSS_COM_REQ_1", "SSS_COM_REQ_2", "SSS_COM_REQ_3", "SSS_COM_REQ_4", "SSS_COM_REQ_99"
T1, T2 = "SYS_COM_A_1", "SYS_COM_A_2"
OTHER = OTHER_PLATFORMS[0]
NAMES = {"requirements": "nouveau.xlsx", "plans": "plan.docx", "stdhl": "stdhl.docx", "robot": f"{T1}.robot",
         "fiches": "resultats.xml"}


def reread(chain):
    """Relit les documents après un changement des exigences, comme le serveur (Handler.reread_documents)."""
    chain.plans.mark_stale(["tome1"])
    for documents in (chain.plans, chain.stdhl, chain.robot, chain.fiches):
        documents.read_missing(chain.files, chain.config, again=True)


def load(chain, kind, content, name=None, tome="tome1"):
    """Importe un fichier, comme le serveur."""
    name = name or NAMES[kind]
    if kind == "requirements":
        chain.requirements.import_file(chain.files, content, name, tome, config=chain.config, releases=["A"],
                                       choices={})
        reread(chain)
        return
    options = {"platform": SYSTEM} if kind == "fiches" else {}
    getattr(chain, kind).load_file(chain.files, chain.requirements, content, name, None, ["A"], chain.config, **options)


def check(chain, kind, content, name=None, tome="tome1"):
    """Le rapport de vérification d'un fichier."""
    name = name or NAMES[kind]
    extra = {"requirements": ("", tome), "fiches": (SYSTEM,)}.get(kind, ())
    return Report(getattr(chain.file_check, f"check_{kind}")([(name, content, *extra)]))


def shown(tile):
    """La valeur d'une tuile de l'accueil, comme l'utilisateur la lit."""
    if tile.get("waiting"):
        return "—"
    if tile.get("expected") is None:
        return str(tile["value"])
    return f"{tile['value']} / {tile['expected']} ({tile['percent']} %)"


def coverage(chain):
    """La couverture de la base ; une étape sans fichier n'y est pas."""
    return {t["label"]: shown(t) for t in chain.run().get("tiles", []) if shown(t) != "—"}


def reported(report, column):
    """La couverture d'un rapport, sans les étapes vides ni les répartitions des exigences."""
    return {k: v for k, v in report.coverage(column).items() if v != "—" and not k.startswith("Exigences par")}


@pytest.fixture
def base(chain):
    """Une base complète : R1 et R2 à qualifier, R3 déléguée ailleurs, dans tome1 ; R4 dans tome2 ; chaque étape a son
    document, qui couvre R1."""
    other = requirement_row(R3, delegation=OTHER)
    load(chain, "requirements", requirements_file(requirement_row(R1), requirement_row(R2), other), "tome1.xlsx")
    load(chain, "requirements", requirements_file(requirement_row(R4)), "tome2.xlsx", tome="tome2")
    load(chain, "plans", plan_file(plan_row(R1), plan_row(R2), plan_row(R3, delegation=OTHER)))
    load(chain, "stdhl", stdhl_file({T1: [R1]}))
    load(chain, "robot", robot_file({"cas 1": R1}))
    load(chain, "fiches", results_file((T1, "cas 1", [R1], ["PASSED"])))
    for option in ("stdhl_skip_unknown", "stdhl_skip_other_platform", "robot_skip_unknown",
                   "robot_skip_other_platform", "robot_skip_gaps", "skip_non_delegated_req", "stdhl2_skip_gaps"):
        chain.config.update({option: False})
    return chain


ACCEPTED = {
    "plan du tome": ("plans", plan_file(plan_row(R1), plan_row(R2), plan_row(R3, delegation=OTHER)), {}),
    "plan d'un autre tome": ("plans", plan_file(plan_row(R4)), {"name": "plan2.docx"}),
    "STDHL remplacé": ("stdhl", stdhl_file({T1: [R2]}), {}),
    "STDHL ajouté": ("stdhl", stdhl_file({T2: [R1, R2]}), {"name": "autre.docx"}),
    "STDHL unique": ("stdhl", single_stdhl_file({T2: ([R2], {1: [R2]})}), {"name": "unique.docx"}),
    "fiche Robot remplacée": ("robot", robot_file({"cas 1": f"{R1}, {R2}"}), {}),
    "fiche Robot ajoutée": ("robot", robot_file({"cas 1": R2}), {"name": f"{T2}.robot"}),
    "résultats remplacés": ("fiches", results_file((T1, "cas 1", [R2], ["PASSED"])), {}),
    "résultats ajoutés": ("fiches", results_file((T2, "cas 1", [R1, R2], ["FAILED"])), {"name": "suite.xml"}),
}
REFUSED = {
    "exigences d'un autre tome": ("requirements", requirements_file(requirement_row(R1), requirement_row(R4)), {}),
    "exigences hors release": ("requirements", requirements_file(requirement_row(R1, releases="B")), {}),
    "exigences au MOC interdit": ("requirements", requirements_file(requirement_row(R1, moc="MOC7")), {}),
    "plan incomplet": ("plans", plan_file(plan_row(R1)), {}),
    "plan avec un inconnu": ("plans", plan_file(plan_row(R4), plan_row(GHOST)), {"name": "plan2.docx"}),
    "STDHL avec un inconnu": ("stdhl", stdhl_file({T2: [R2, GHOST]}), {"name": "autre.docx"}),
    "STDHL d'une autre plateforme": ("stdhl", stdhl_file({T2: [R2, R3]}), {"name": "autre.docx"}),
    "STDHL rejeté de même nom": ("stdhl", stdhl_file({T2: [GHOST]}), {}),
    "STDHL unique avec un écart": ("stdhl", single_stdhl_file({T2: ([R1], {1: [R2]})}), {"name": "unique.docx"}),
    "fiche Robot avec un inconnu": ("robot", robot_file({"cas 1": f"{R2} {GHOST}"}), {"name": f"{T2}.robot"}),
    "fiche Robot d'une autre plateforme": ("robot", robot_file({"cas 1": f"{R2} {R3}"}), {"name": f"{T2}.robot"}),
    "résultats avec un inconnu": ("fiches", results_file((T1, "cas 1", [R2, GHOST], ["PASSED"])), {"name": "b.xml"}),
    "résultats d'une autre plateforme": ("fiches", results_file((T1, "cas 1", [R2, R3], [])), {"name": "b.xml"}),
}


@pytest.mark.parametrize("case", ACCEPTED)
def test_an_accepted_file_gives_the_announced_coverage(base, case):
    """Un fichier sans problème bloquant est importé, et la couverture devient celle du rapport.
    Exigences : NXV_VERIF_REQ_001, NXV_VERIF_REQ_005."""
    kind, content, options = ACCEPTED[case]
    report = check(base, kind, content, **options)
    assert report.counts()[0][0] == 0 and report.summary["blocking"] == 0
    assert reported(report, 1) == coverage(base)
    load(base, kind, content, **options)
    assert reported(report, 2) == coverage(base)


@pytest.mark.parametrize("case", REFUSED)
def test_a_refused_file_is_announced(base, case):
    """Un fichier que l'import refuse a au moins un problème bloquant et le résultat « Rejeté ».
    Exigences : NXV_VERIF_REQ_001, NXV_VERIF_REQ_006, NXV_IMPORT_REQ_011."""
    kind, content, options = REFUSED[case]
    report = check(base, kind, content, **options)
    assert report.counts()[0][0] > 0 and report.summary["blocking"] > 0
    assert all(text == "Rejeté à l'import" for text in report.verdicts()[0][1])
    with pytest.raises(ValueError):
        load(base, kind, content, **options)


@pytest.mark.parametrize("case", REFUSED)
def test_a_refused_file_leaves_the_coverage_unchanged(base, case):
    """Un fichier rejeté ne change rien : la couverture après import est celle d'avant.
    Exigences : NXV_VERIF_REQ_005, NXV_VERIF_REQ_011, NXV_IMPORT_REQ_011."""
    kind, content, options = REFUSED[case]
    report = check(base, kind, content, **options)
    assert reported(report, 2) == coverage(base)


def test_two_plans_of_a_tome_leave_the_coverage_unchanged(base):
    """Deux plans d'un même tome vérifiés ensemble sont rejetés tous les deux : la couverture ne change pas.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_060."""
    content = plan_file(plan_row(R4))
    report = Report(base.file_check.check_plans([("a.docx", content), ("b.docx", content)]))
    assert report.verdicts() == [("a.docx", ["Rejeté à l'import"]), ("b.docx", ["Rejeté à l'import"])]
    assert reported(report, 2) == coverage(base)


@pytest.mark.parametrize("rows", [
    [requirement_row(R1)], [requirement_row(R1, "Changé"), requirement_row("SSS_COM_REQ_9")],
    [requirement_row(R2, validation="")]], ids=["partiel", "ajout", "hors scope"])
def test_a_requirement_import_gives_the_announced_coverage(base, rows):
    """L'import d'un fichier d'exigences donne la couverture annoncée.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_060."""
    content = requirements_file(*rows)
    report = check(base, "requirements", content)
    load(base, "requirements", content)
    assert reported(report, 2) == coverage(base)


def test_the_plan_to_import_again_is_announced(base):
    """Un import d'exigences met le plan du tome à réimporter : la couverture du plan annoncée en tient compte.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_036."""
    report = check(base, "requirements", requirements_file(requirement_row(R1, "Changé")))
    assert "plan du tome tome1 à réimporter après cet import : plan.docx" in report.part(NAMES["requirements"])
    assert report.coverage(1)["Plan d'acceptation"] == "3 / 4 (75 %)"
    assert report.coverage(2)["Plan d'acceptation"].startswith("0 / ")


def test_a_refused_requirements_file_does_not_touch_the_tome(base):
    """Un fichier sans exigence de la release est rejeté : il n'annonce ni exigence retirée, ni plan à réimporter.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_011."""
    part = check(base, "requirements", requirements_file(requirement_row(R1, releases="B"))).part(NAMES["requirements"])
    assert "à réimporter" not in part and "Différences avec le tome" not in part and "seront retirées" not in part


def test_a_file_after_a_refused_one_is_judged_on_the_unchanged_base(base):
    """Un STDHL rejeté ne compte pas pour le suivant : l'exigence qu'il citait reste spécifiée pour la première fois.
    Exigences : NXV_VERIF_REQ_008, NXV_VERIF_REQ_011."""
    report = Report(base.file_check.check_stdhl([("a.docx", stdhl_file({T2: [R2, GHOST]})),
                                                 ("b.docx", stdhl_file({T2: [R2]}))]))
    assert report.severities("b.docx", f"par aucun STDHL déjà importé : {R2}") == ["Information"]


def test_a_requirement_lost_between_two_robot_files_is_announced(base):
    """Deux fiches du même test : la dernière remplace la première, et l'exigence perdue est signalée.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_060."""
    names = [f"2026-0{k}-01_{T2}.robot" for k in (1, 2)]
    report = Report(base.file_check.check_robot([(names[0], robot_file({"cas 1": R2})),
                                                 (names[1], robot_file({"cas 1": R4}))]))
    assert any("aucune fiche Robot" in text and R2 in text for _, text, _ in report.problems(names[1]))


def test_the_requirements_of_a_refused_robot_file_are_not_said_missing(base):
    """Une exigence citée par une fiche Robot rejetée n'est pas annoncée comme absente de ces fichiers.
    Exigence : NXV_VERIF_REQ_005."""
    name = f"{T2}.robot"
    problems = check(base, "robot", robot_file({"cas 1": f"{R2} {GHOST}"}), name).problems(name)
    assert not any("aucune fiche Robot" in text and R2 in text for _, text, _ in problems)


@pytest.mark.parametrize("kind, files", [
    ("stdhl", [("a.docx", stdhl_file({T1: [R2]})), ("b.docx", stdhl_file({T2: [R1]})),
               ("a.docx", stdhl_file({T1: [R4]}))]),
    ("robot", [(f"{T2}.robot", robot_file({"cas 1": R2})), (f"2026-01-01_{T1}.robot", robot_file({"cas 1": R4}))]),
    ("plans", [("a.docx", plan_file(plan_row(R4))), ("b.docx", plan_file(plan_row(GHOST)))]),
    ("fiches", [("a.xml", results_file((T1, "cas 1", [R2], ["PASSED"]))), ("b.xml", results_file((T1, "x", [R3], []))),
                ("resultats.xml", results_file((T2, "cas 1", [R4], ["PASSED"])))]),
], ids=["stdhl", "robot", "plans", "fiches"])
def test_several_files_are_imported_one_after_the_other(base, kind, files):
    """Chaque fichier est jugé sur la base laissée par les précédents ; un fichier rejeté n'arrête pas les autres.
    Exigences : NXV_VERIF_REQ_011, NXV_IMPORT_REQ_056."""
    extra = (SYSTEM,) if kind == "fiches" else ()
    report = Report(getattr(base.file_check, f"check_{kind}")([(*f, *extra) for f in files]))
    refused = []
    for name, content in files:
        try:
            load(base, kind, content, name)
        except ValueError:
            refused.append(name)
    assert [n for n, verdict in report.verdicts() if verdict == ["Rejeté à l'import"]] == refused
    assert reported(report, 2) == coverage(base)


def test_files_are_simulated_in_name_order(base):
    """Les fichiers vérifiés ensemble sont simulés par nom, quel que soit l'ordre de la sélection.
    Exigences : NXV_VERIF_REQ_011, NXV_IMPORT_REQ_056."""
    files = [("b.xlsx", requirements_file(requirement_row(R4), requirement_row("SSS_COM_REQ_5")), "", "tome2"),
             ("a.xlsx", requirements_file(requirement_row(R4)), "", "tome2")]
    assert Report(base.file_check.check_requirements(files)).coverage()["Exigences"] == "5"


def test_a_file_name_in_conflict_is_announced_like_its_import(base):
    """La loupe annonce le rejet d'un fichier d'exigences au nom d'un fichier d'un autre tome, comme l'import le fait,
    et dans un lot, le second fichier d'un même nom destiné à un autre tome.
    Exigences : NXV_IMPORT_REQ_083, NXV_VERIF_REQ_001, NXV_VERIF_REQ_011."""
    content = requirements_file(requirement_row("SSS_COM_REQ_7"))
    found = base.file_check.check_requirements([("TOME1.xlsx", content, "", "tome3")])
    assert Report(found).verdicts() == [("TOME1.xlsx", ["Rejeté à l'import"])] and "renommer" in found["html"]
    with pytest.raises(ValueError, match="renommer"):
        load(base, "requirements", content, "TOME1.xlsx", tome="tome3")
    lot = [("n.xlsx", content, "", "tome3"), ("n.xlsx", requirements_file(requirement_row("SSS_COM_REQ_8")), "", "tome4")]
    verdicts = [v for _, v in Report(base.file_check.check_requirements(lot)).verdicts()]
    assert "Rejeté à l'import" not in verdicts[0] and verdicts[1] == ["Rejeté à l'import"]


def test_the_order_of_the_files_is_their_natural_name_order():
    """L'ordre des fichiers d'un lot : le nom, sans les majuscules, les nombres dans l'ordre naturel.
    Exigences : NXV_IMPORT_REQ_056, NXV_VERIF_REQ_011, NXV_GEN_REQ_008."""
    names = ["FCT10_002.robot", "fct2.robot", "FCT1_003.robot", "B.xml", "a.xml"]
    assert sorted(names, key=file_order) == ["a.xml", "B.xml", "FCT1_003.robot", "fct2.robot", "FCT10_002.robot"]


def test_the_check_follows_the_corrections_by_hand(base):
    """La vérification suit la règle des corrections à la main : une exigence supprimée à la main que le fichier
    contient revient ; une exigence ajoutée à la main absente du fichier est gardée. La couverture annoncée est celle
    de l'import.
    Exigences : NXV_GEN_REQ_046, NXV_GEN_REQ_053, NXV_VERIF_REQ_005."""
    rows = [requirement_row(R1), requirement_row(R2), requirement_row(R3, delegation=OTHER)]
    load(base, "requirements", requirements_file(*rows))
    base.requirements.edit("tome1", "delete", R1)
    base.requirements.edit("tome1", "add", None, {"id": GHOST, "title": "Saisie", "iadt": "T", "moc": "MOC4",
                                                  "delegation": SYSTEM}, base.config)
    content = requirements_file(*rows)
    report = check(base, "requirements", content)
    load(base, "requirements", content)
    assert reported(report, 2) == coverage(base)
    assert {r["id"] for r in base.requirements.requirements() if not r["deleted"]} >= {R1, GHOST}


@pytest.mark.parametrize("cases", [ACCEPTED, REFUSED], ids=["acceptés", "rejetés"])
def test_a_check_writes_nothing(base, cases, tmp_path):
    """La vérification ne change ni la base, ni les fichiers.
    Exigences : NXV_VERIF_REQ_001, NXV_IMPORT_REQ_062."""
    def state():
        """Le contenu de la base et la liste des fichiers du dossier."""
        with sqlite3.connect(next(tmp_path.glob("base/*.db"))) as db:
            content = list(db.iterdump())
        db.close()
        return content, sorted(p.name for p in tmp_path.rglob("*") if not p.name.endswith(("-wal", "-shm", "-journal")))

    before = state()
    for kind, content, options in cases.values():
        check(base, kind, content, **options)
    assert state() == before
