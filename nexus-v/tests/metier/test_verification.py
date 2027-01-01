#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de verification.py : le contrôle de traçabilité, le verdict, les tuiles, les camemberts, le schéma
d'une exigence et le rapport Excel.

Les résultats attendus viennent de la spécification (exigences-NEXUS-V.docx), pas du programme. Un écart déjà connu et
prévu dans un lot est marqué planned_gap.

Exigence : NXV_CONC_REQ_033.
"""
import io

import openpyxl
import pytest

from chain import SYSTEM, planned_gap
from metier.couleurs import excel
from metier.verification import (COVERED, ENDED_OUT, ENDED_QUALIFIED, FAILED, MISSING, NO_DOC, NOT_ASKED, NOT_COVERED,
                                 NOT_RUN, OK, OTHER, OUT_OF_SCOPE, PARTIAL, PASSED, PENDING, QUALIFIED, RESERVED,
                                 STAGE_FICHES, STAGE_PLAN, STAGE_ROBOT, STAGE_STDHL, STALE, STATUS_LABELS, TEST_MISSING,
                                 TO_JUSTIFY, Verification, by_name, percent, result_parts, unique)

R1, R2, R3, R4 = (f"SSS_REQ_{k}" for k in range(1, 5))
T1, T2, T3 = "SYS_COM_1", "SYS_COM_2", "SYS_COM_3"


def justify(chain, number, conform):
    """Saisit un justificatif d'une exigence."""
    chain.justifs.edit("add", values={"requirement": number, "method": "A", "reference": "DOC-1", "date": "2026-12-01",
                                      "conclusion": "conforme" if conform else "non conforme"})


def chart(charts, title):
    """Les parts d'un camembert ou d'une barre : {libellé: nombre d'exigences}."""
    found = next(c for c in charts if c["title"] == title)
    return {p["label"]: p["count"] for p in found["parts"]}


# ---------------------------------------------------------------------------------------------------- petits outils

def test_unique_keeps_order_and_drops_empty_values():
    """Les valeurs vides et les doublons partent, l'ordre reste."""
    assert unique(["b", "", "a", None, "b"]) == ["b", "a"]


def test_by_name_sorts_numbers_naturally():
    """tome2 vient avant tome10 ; la casse et les accents ne comptent pas.
    Exigence : NXV_GEN_REQ_008."""
    assert sorted(["tome10", "Tome2", "tome1"], key=by_name) == ["tome1", "Tome2", "tome10"]
    assert by_name("Été") == by_name("ete")


@pytest.mark.parametrize("part, total, expected", [(0, 0, 0), (0, 3, 0), (1, 3, 33), (2, 3, 67), (1, 200, 1),
                                                   (3, 3, 100)])
def test_percent_rounds_half_up(part, total, expected):
    """Un pourcentage est entier, une moitié arrondie au-dessus ; aucun total : 0."""
    assert percent(part, total) == expected


def test_result_parts_counts_unknown_results_as_not_run():
    """Une exigence sans résultat compte dans NOT RUN.
    Exigence : NXV_TRACE_REQ_009."""
    parts = dict(result_parts([{"fiche_result": v} for v in (PASSED, PARTIAL, FAILED, NOT_RUN, None)]))
    assert {k: len(v) for k, v in parts.items()} == {PASSED: 1, PARTIAL: 1, FAILED: 1, NOT_RUN: 2}


# ------------------------------------------------------------------------------------------------ étapes du processus

def test_run_without_requirement_has_nothing_to_check(chain):
    """Une base sans exigence n'a rien à vérifier."""
    assert chain.run() == {"message": ""}


def test_stages_follow_the_process_order(chain):
    """Plan d'acceptation, STDHL, Robot, puis les résultats.
    Exigence : NXV_PROCESS_REQ_001."""
    assert chain.verification.stages() == [STAGE_PLAN, STAGE_STDHL, STAGE_ROBOT, STAGE_FICHES]


def test_last_stage_is_named_results(chain):
    """La dernière étape s'appelle Résultats.
    Exigence : NXV_PROCESS_REQ_001."""
    assert chain.verification.stages()[-1] == "Résultats"


@pytest.mark.parametrize("setting, stage", [("process_plan", STAGE_PLAN), ("process_stdhl", STAGE_STDHL),
                                            ("process_robot", STAGE_ROBOT)])
def test_stage_left_out_is_ignored_and_comes_back(chain, setting, stage):
    """Une étape retirée du processus n'est plus contrôlée ; retenue à nouveau, elle revient avec ses données.
    Exigences : NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_003, NXV_PROCESS_REQ_009, NXV_PROCESS_REQ_010."""
    chain.add_requirements(R1)
    chain.add_plan(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.config.set(setting, False)
    assert stage not in chain.run()["names"]
    assert len(chain.row(R1)["statuses"]) == 3
    chain.config.set(setting, True)
    assert chain.status(R1, stage) == OK


def test_without_stdhl_stage_asked_tests_are_ignored(chain):
    """Sans l'étape STDHL, les résultats ne sont plus comparés aux tests qu'il demande.
    Exigence : NXV_PROCESS_REQ_003."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert chain.status(R1, STAGE_FICHES) == TEST_MISSING
    chain.config.set("process_stdhl", False)
    assert chain.status(R1, STAGE_FICHES) == OK


def test_deleted_requirement_is_not_checked(chain):
    """Une exigence supprimée à la main ne compte plus dans le contrôle.
    Exigence : NXV_EXIG_REQ_010."""
    chain.add_requirements(R1, R2)
    with chain.sql.transaction() as db:
        db.execute("UPDATE requirements SET deleted = 1 WHERE req_id = ?", (R2,))
    assert [r["id"] for r in chain.run()["rows"]] == [R1]


# ---------------------------------------------------------------------------------------------- statuts des exigences

def test_stages_without_file_are_pending(chain):
    """Sans aucun fichier importé, chaque étape est à importer et l'exigence n'est pas en défaut.
    Exigences : NXV_TRACE_REQ_002, NXV_TRACE_REQ_003, NXV_TRACE_REQ_010."""
    chain.add_requirements(R1)
    row = chain.row(R1)
    assert row["statuses"] == [PENDING] * 4
    assert row["lost_at"] == ""


def test_complete_chain_is_ok_everywhere(chain):
    """Une exigence citée par chaque document est OK à chaque étape.
    Exigences : NXV_TRACE_REQ_005, NXV_TRACE_REQ_006, NXV_TRACE_REQ_007, NXV_TRACE_REQ_008."""
    chain.add_requirements(R1)
    chain.add_plan(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    row = chain.row(R1)
    assert row["statuses"] == [OK] * 4
    assert (row["lost_at"], row["fiche_result"]) == ("", PASSED)


def test_requirement_cited_nowhere_is_missing_everywhere(chain):
    """Une exigence attendue qu'aucun document ne cite est MANQUANT aux étapes STDHL, Robot et Résultats.
    Exigences : NXV_TRACE_REQ_006, NXV_TRACE_REQ_007, NXV_TRACE_REQ_008, NXV_TRACE_REQ_012."""
    chain.add_requirements(R1, R2)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert [chain.status(R2, s) for s in (STAGE_STDHL, STAGE_ROBOT, STAGE_FICHES)] == [MISSING] * 3


def test_stale_plan_must_be_imported_again(chain):
    """Un plan importé avant le dernier changement des exigences de son tome est à réimporter : l'exigence est en
    défaut.
    Exigences : NXV_TRACE_REQ_003, NXV_TRACE_REQ_005, NXV_IMPORT_REQ_036."""
    chain.add_requirements(R1)
    chain.add_plan(R1, stale=True)
    assert chain.status(R1, STAGE_PLAN) == STALE
    assert chain.row(R1)["lost_at"] == STAGE_PLAN


def test_plan_of_another_tome_does_not_count(chain):
    """Le plan d'un tome ne vaut que pour les exigences de ce tome.
    Exigence : NXV_TRACE_REQ_005."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    chain.add_plan(R1)
    assert chain.status(R1, STAGE_PLAN) == OK
    assert chain.status(R2, STAGE_PLAN) != OK
    assert chain.row(R2)["lost_at"] == STAGE_PLAN


def test_tome_without_plan_has_no_document(chain):
    """Des plans sont importés, mais aucun pour ce tome : DOC NON IMPORTÉ.
    Exigence : NXV_TRACE_REQ_010."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    chain.add_plan(R1)
    assert chain.status(R2, STAGE_PLAN) == NO_DOC


def test_platform_without_results_has_no_document(chain):
    """Des résultats sont importés, mais aucun pour la plateforme de l'exigence : DOC NON IMPORTÉ.
    Exigence : NXV_TRACE_REQ_010."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation="PLT1")
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert chain.status(R2, STAGE_FICHES) == NO_DOC


@pytest.mark.parametrize("validation, status", [("qualified", QUALIFIED), ("out_of_scope", OUT_OF_SCOPE)])
def test_ended_requirement_is_not_expected(chain, validation, status):
    """Une exigence qualifiée ou hors scope n'est attendue ni dans les STDHL, ni dans les fiches Robot, ni dans les
    résultats.
    Exigences : NXV_TRACE_REQ_004, NXV_TRACE_REQ_010."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, validation=validation)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    row = chain.row(R2)
    assert row["statuses"][1:] == [status] * 3
    assert (row["lost_at"], row["covered_by"], row["fiche_result"]) == ("", None, None)


def add_fact(chain, number):
    """Associe un nouveau fait technique à l'exigence, directement dans la base ; renvoie son id."""
    with chain.sql.transaction() as db:
        fact = db.execute("INSERT INTO faits_techniques (number, description, severity) "
                          "VALUES ('FT-1', 'Fait', 'majeur')").lastrowid
        db.execute("INSERT INTO exi_ft (requirement_id, fait_id) SELECT id, ? FROM requirements WHERE req_id = ?",
                   (fact, number))
    return fact


def test_fact_puts_a_requirement_out_of_scope_until_removed(chain):
    """Une exigence à qualifier associée à un fait technique est hors scope ; sans son dernier fait, elle est de nouveau
    attendue.
    Exigence : NXV_FT_REQ_006."""
    chain.add_requirements(R1, R2)
    chain.add_results((T1, "cas", [R2], "PASSED"))
    fact = add_fact(chain, R1)
    assert chain.status(R1, STAGE_FICHES) == OUT_OF_SCOPE
    with chain.sql.transaction() as db:
        db.execute("DELETE FROM faits_techniques WHERE id = ?", (fact,))
    assert chain.status(R1, STAGE_FICHES) == MISSING


def test_fact_keeps_a_qualified_requirement_qualified(chain):
    """Une exigence déjà qualifiée le reste, même associée à un fait technique.
    Exigence : NXV_FT_REQ_007."""
    chain.add_requirements(R1, validation="qualified")
    add_fact(chain, R1)
    assert chain.status(R1, STAGE_STDHL) == QUALIFIED


def test_other_platform_is_not_expected_in_stdhl_nor_robot(chain):
    """Le STDHL et les fiches Robot ne concernent que la plateforme de niveau système ; les résultats, toutes.
    Exigences : NXV_TRACE_REQ_006, NXV_TRACE_REQ_008, NXV_TRACE_REQ_010."""
    chain.add_requirements(R1, delegation="PLT1")
    chain.add_results((T1, "cas", [R1], "PASSED"), platform="PLT1")
    assert [chain.status(R1, s) for s in (STAGE_STDHL, STAGE_ROBOT, STAGE_FICHES)] == [OTHER, OTHER, OK]


def test_results_of_another_platform_do_not_cover(chain):
    """Seuls les résultats de la plateforme de délégation couvrent une exigence.
    Exigence : NXV_TRACE_REQ_008."""
    chain.add_requirements(R1, delegation="PLT1")
    chain.add_results((T1, "cas", [R1], "PASSED"), platform="PLT2")
    assert chain.status(R1, STAGE_FICHES) != OK
    assert (chain.row(R1)["covered_by"], chain.row(R1)["fiche_result"]) == ([], "NOT RUN")


@pytest.mark.parametrize("stage", [STAGE_ROBOT, STAGE_FICHES])
def test_asked_test_missing_is_partial(chain, stage):
    """Un des deux tests demandés par le STDHL manque : PARTIEL, et l'exigence est en défaut.
    Exigences : NXV_TRACE_REQ_003, NXV_TRACE_REQ_007, NXV_TRACE_REQ_008, NXV_TRACE_REQ_011."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert chain.status(R1, stage) == TEST_MISSING
    row = chain.row(R1)
    assert row["lost_at"] == STAGE_ROBOT
    assert (row["tests_asked"], row["tests_found"], row["tests_absent"]) == ([T1, T2], [T1], [T2])
    assert (row["tests_coded"], row["tests_uncoded"]) == ([T1], [T2])


@pytest.mark.parametrize("stage", [STAGE_ROBOT, STAGE_FICHES])
def test_no_asked_test_found_is_missing(chain, stage):
    """Aucun test demandé ne cite l'exigence, seul un autre test la cite : MANQUANT.
    Exigence : NXV_TRACE_REQ_011."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T2, R1)
    chain.add_results((T2, "cas", [R1], "PASSED"))
    assert chain.status(R1, stage) == MISSING


def test_tests_nobody_asked_do_not_matter(chain):
    """Des tests en plus de ceux que le STDHL demande ne gênent pas.
    Exigences : NXV_TRACE_REQ_007, NXV_TRACE_REQ_008."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1]})
    for test in (T1, T3):
        chain.add_robot(test, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"), (T3, "cas", [R1], "PASSED"))
    assert [chain.status(R1, s) for s in (STAGE_ROBOT, STAGE_FICHES)] == [OK, OK]


def test_several_stdhl_add_up(chain):
    """Les tests demandés par plusieurs STDHL pour une même exigence s'additionnent.
    Exigence : NXV_IMPORT_REQ_040."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1]}, "un.docx")
    chain.add_stdhl({T2: [R1]}, "deux.docx")
    assert chain.row(R1)["tests_asked"] == [T1, T2]


def test_asked_tests_only_bind_the_system_platform(chain):
    """Une exigence d'une autre plateforme est couverte par ses résultats, quels que soient les tests du STDHL.
    Exigence : NXV_TRACE_REQ_008."""
    chain.add_requirements(R1, delegation="PLT1")
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_results(("ESSAI", "cas", [R1], "PASSED"), platform="PLT1")
    assert chain.status(R1, STAGE_FICHES) == OK


def test_requirement_is_lost_at_its_first_defect(chain):
    """L'étape de perte est la première étape en défaut, dans l'ordre du processus.
    Exigence : NXV_TRACE_REQ_016."""
    chain.add_requirements(R1, R2)
    chain.add_plan(R1, R2)
    chain.add_stdhl({T1: [R1, R2]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert chain.row(R2)["lost_at"] == STAGE_ROBOT
    assert dict(chain.run()["lost"]) == {STAGE_PLAN: 0, STAGE_STDHL: 0, STAGE_ROBOT: 1, STAGE_FICHES: 0}


@pytest.mark.parametrize("iadt", ["A", "I"])
def test_analysis_and_inspection_are_not_mandatory(chain, iadt):
    """Au niveau système, une exigence à qualifier par Analyse ou Inspection n'est pas en défaut sans document.
    Exigence : NXV_TRACE_REQ_013."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, iadt=iadt)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert chain.row(R2)["lost_at"] == ""


def test_justification_status_exists():
    """Le statut À JUSTIFIER fait partie des statuts.
    Exigences : NXV_TRACE_REQ_002, NXV_TRACE_REQ_014."""
    assert "À JUSTIFIER" in STATUS_LABELS.values()


@pytest.mark.parametrize("label", ["OK", "MANQUANT", "PARTIEL", "QUALIFIÉE", "HORS SCOPE", "AUTRE PLATEFORME",
                                   "PLAN À RÉIMPORTER", "DOC NON IMPORTÉ", "À IMPORTER"])
def test_status_labels(label):
    """Les libellés des statuts sont ceux de la spécification.
    Exigence : NXV_TRACE_REQ_002."""
    assert label in STATUS_LABELS.values()


# --------------------------------------------------------------------------------------------- résultat des exigences

@pytest.mark.parametrize("results, expected", [
    (["PASSED", "PASSED"], PASSED),
    (["PASSED", "FAILED"], FAILED),
    (["NOT_RUN", "FAILED"], FAILED),
    (["NOT_RUN", "NOT_RUN"], NOT_RUN),
    (["PASSED", "NOT_RUN"], PARTIAL)])
def test_result_from_test_cases(chain, results, expected):
    """Le résultat d'une exigence d'après les test cases qui la citent, sans test manquant.
    Exigences : NXV_TRACE_REQ_009, NXV_TRACE_REQ_017."""
    chain.add_requirements(R1)
    chain.add_results(*((T1, f"cas {k}", [R1], r) for k, r in enumerate(results)))
    assert chain.row(R1)["fiche_result"] == expected


@pytest.mark.parametrize("result, expected", [("PASSED", PARTIAL), ("FAILED", FAILED), ("NOT_RUN", NOT_RUN)])
def test_result_with_an_asked_test_missing(chain, result, expected):
    """Un test demandé manque : PARTIALLY PASSED quand ceux trouvés sont passés, FAILED dès qu'un a échoué.
    Exigence : NXV_TRACE_REQ_009."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_results((T1, "cas", [R1], result))
    assert chain.row(R1)["fiche_result"] == expected


def test_only_the_test_cases_citing_the_requirement_count(chain):
    """Un test case FAILED qui ne cite pas l'exigence ne change pas son résultat, même dans un de ses tests.
    Exigence : NXV_TRACE_REQ_018."""
    chain.add_requirements(R1, R2)
    chain.add_results((T1, "cas 1", [R1], "PASSED"), (T1, "cas 2", [R2], "FAILED"))
    assert (chain.row(R1)["fiche_result"], chain.row(R2)["fiche_result"]) == (PASSED, FAILED)


@pytest.mark.parametrize("second, expected", [("PASSED", PASSED), ("NOT_RUN", NOT_RUN), ("FAILED", FAILED)])
def test_worst_result_of_several_files_is_kept(chain, second, expected):
    """Un même test dans deux fichiers de résultats : le résultat le plus défavorable est retenu.
    Exigence : NXV_TRACE_REQ_019."""
    chain.add_requirements(R1)
    chain.add_results((T1, "cas", [R1], "PASSED"), name="un.xml")
    chain.add_results((T1, "cas", [R1], second), name="deux.xml")
    assert chain.row(R1)["fiche_result"] == expected


# ------------------------------------------------------------------------------------------------- étapes des tomes

def test_tome_steps_are_judged_one_by_one(chain):
    """Une étape terminée l'est même quand une étape précédente ne l'est pas ; chaque tome est jugé seul.
    Exigences : NXV_TRACE_REQ_021, NXV_TRACE_REQ_024."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    chain.add_plan(R1, stale=True)
    chain.add_stdhl({T1: [R1]})
    chain.add_results((T1, "cas", [R1], "PASSED"))
    steps = Verification.tome_steps(chain.run(), {"plan", "stdhl", "fiches"})
    assert steps == {"tome1": ["stdhl", "fiches"], "tome2": []}


def test_tome_step_without_file_is_never_done(chain):
    """Une étape sans fichier importé n'est jamais terminée, même quand aucune exigence n'y est attendue.
    Exigence : NXV_TRACE_REQ_021."""
    chain.add_requirements(R1, validation="qualified")
    assert Verification.tome_steps(chain.run(), set()) == {"tome1": []}
    assert Verification.tome_steps(chain.run(), {"stdhl"}) == {"tome1": ["stdhl"]}


# ------------------------------------------------------------------------------------------------- verdict et tuiles

def test_verdict_is_green_when_everything_is_consistent(chain):
    """Tout est cité et passé : le verdict est vert.
    Exigences : NXV_STAT_REQ_001, NXV_STAT_REQ_008."""
    chain.add_requirements(R1)
    chain.add_plan(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    assert chain.run()["verdict"]["kind"] == "ok"


@pytest.mark.parametrize("conform, kind, result", [(None, "ko", "NOT RUN"), (True, "ok", "PASSED"),
                                                   (False, "ko", "FAILED")])
def test_analysis_waits_for_its_justification(chain, conform, kind, result):
    """Une exigence à justifier empêche le verdict vert sans être en défaut ; un justificatif conforme le permet, un non
    conforme est un échec.
    Exigences : NXV_TRACE_REQ_014, NXV_TRACE_REQ_015, NXV_STAT_REQ_008, NXV_JUSTIF_REQ_005."""
    chain.config.update({"process_plan": False, "process_stdhl": False, "process_robot": False})
    chain.add_requirements(R1)
    chain.add_requirements(R2, iadt="A")
    chain.add_results((T1, "cas", [R1], "PASSED"))
    if conform is not None:
        justify(chain, R2, conform)
    found, row = chain.run(), chain.row(R2)
    assert (found["verdict"]["kind"], row["fiche_result"], row["lost_at"]) == (kind, result, "")
    assert chain.status(R2, STAGE_FICHES) == (TO_JUSTIFY if conform is None else OK)
    assert found["justifications"] == {"done": [R2] if conform is not None else [],
                                       "todo": [R2] if conform is None else [],
                                       "review": []}


def test_justifications_not_used(chain):
    """Justificatifs non utilisés : ignorés, rien n'est à justifier et le verdict vert n'en dépend plus ; de nouveau
    utilisés, ils reviennent.
    Exigence : NXV_PROCESS_REQ_008."""
    chain.config.update({"process_plan": False, "process_stdhl": False, "process_robot": False, "use_justifs": False})
    chain.add_requirements(R1)
    chain.add_requirements(R2, R3, iadt="A")
    chain.add_results((T1, "cas", [R1], "PASSED"))
    justify(chain, R2, False)
    found = chain.run()
    assert (found["verdict"]["kind"], found["justifications"]) == ("ok", {"done": [], "todo": [], "review": []})
    assert [chain.status(i, STAGE_FICHES) for i in (R1, R2, R3)] == [OK, NOT_ASKED, NOT_ASKED]
    assert found["tiles"][-1] == {"label": STAGE_FICHES, "value": 1, "expected": 1, "percent": 100}
    chain.config.set("use_justifs", True)
    assert chain.run()["justifications"] == {"done": [R2], "todo": [R3], "review": []}


def test_technical_facts_not_used(chain):
    """Faits techniques non utilisés : ils ne mettent plus d'exigence hors scope, quittent l'export et restent dans la
    base ; de nouveau utilisés, ils reviennent.
    Exigence : NXV_PROCESS_REQ_007."""
    def seen():
        """La validation qui compte, les en-têtes de l'export et le nombre de faits gardés."""
        book = openpyxl.load_workbook(io.BytesIO(chain.requirements.export_by_platform({}, chain.config)[1]))
        return (chain.row(R1)["validation"], "Faits techniques" in [c.value for c in book.worksheets[0][1]],
                len(chain.faits.to_dict()["faits"]))

    chain.add_requirements(R1)
    chain.faits.assign(R1, [chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")])
    assert seen() == ("out_of_scope", True, 1)
    chain.config.set("use_faits", False)
    assert seen() == ("to_qualify", False, 1)
    chain.config.set("use_faits", True)
    assert seen() == ("out_of_scope", True, 1)


@pytest.mark.parametrize("tests, conform, expected", [("PASSED", False, "FAILED"), ("FAILED", True, "FAILED"),
                                                      ("NOT_RUN", True, "NOT RUN"), ("PASSED", True, "PASSED")])
def test_the_worst_of_tests_and_justifications_is_kept(chain, tests, conform, expected):
    """Des tests et un justificatif couvrent l'exigence : le résultat le plus défavorable est retenu.
    Exigences : NXV_TRACE_REQ_013, NXV_TRACE_REQ_015."""
    chain.add_requirements(R1, iadt="I")
    chain.add_results((T1, "cas", [R1], tests))
    justify(chain, R1, conform)
    assert chain.row(R1)["fiche_result"] == expected


def test_a_justification_does_not_cover_a_requirement_to_test(chain):
    """Une exigence par Test n'est pas couverte par un justificatif.
    Exigence : NXV_TRACE_REQ_015."""
    chain.add_requirements(R1)
    justify(chain, R1, True)
    assert (chain.row(R1)["justified"], chain.row(R1)["fiche_result"]) == (False, "NOT RUN")


def test_an_optional_document_still_counts(chain):
    """Non attendue aux étapes STDHL et Robot, une exigence par Analyse y est OK quand un document la cite.
    Exigence : NXV_TRACE_REQ_013."""
    chain.add_requirements(R1, R2, iadt="A")
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    assert [chain.status(i, STAGE_STDHL) for i in (R1, R2)] == [OK, NOT_ASKED]
    assert [chain.status(i, STAGE_ROBOT) for i in (R1, R2)] == [OK, NOT_ASKED]
    tiles = {t["label"]: (t.get("value"), t.get("expected")) for t in chain.run()["tiles"]}
    assert tiles[STAGE_STDHL] == (1, 1)


def test_the_worst_of_two_files_is_kept(chain):
    """Le même test dans deux fichiers de résultats : le résultat le plus défavorable.
    Exigence : NXV_TRACE_REQ_019."""
    chain.add_requirements(R1)
    chain.add_results((T1, "cas", [R1], "PASSED"), name="a.xml")
    chain.add_results((T1, "cas", [R1], "FAILED"), name="b.xml")
    assert chain.row(R1)["fiche_result"] == "FAILED"


def test_verdict_is_red_and_counts_the_defects(chain):
    """Un défaut : verdict rouge, avec le nombre d'exigences en défaut et les étapes sans fichier.
    Exigence : NXV_STAT_REQ_001."""
    chain.add_requirements(R1, R2)
    chain.add_stdhl({T1: [R1]})
    result = chain.run()
    assert (result["verdict"]["kind"], result["defects"]) == ("ko", 1)
    assert "1 exigence sur 2" in result["verdict"]["text"]
    assert result["waiting"] == [STAGE_PLAN, STAGE_ROBOT, STAGE_FICHES]
    assert all(stage in result["verdict"]["text"] for stage in result["waiting"])


def test_verdict_is_red_while_a_stage_has_no_file(chain):
    """Aucun défaut, mais des étapes sans fichier : le verdict est rouge.
    Exigence : NXV_STAT_REQ_008."""
    chain.add_requirements(R1)
    assert chain.run()["verdict"]["kind"] == "ko"


def test_failed_test_prevents_the_green_verdict(chain):
    """Un test FAILED empêche le verdict vert, même quand toutes les étapes sont OK.
    Exigence : NXV_STAT_REQ_008."""
    chain.add_requirements(R1)
    chain.add_plan(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "FAILED"))
    assert chain.run()["verdict"]["kind"] != "ok"


def test_tiles_count_expected_requirements_only(chain):
    """Une tuile donne les exigences correctes sur les attendues ; celles qualifiées, hors scope ou d'une autre
    plateforme n'y sont pas attendues.
    Exigences : NXV_STAT_REQ_002, NXV_STAT_REQ_009."""
    chain.add_requirements(R1, R2)
    chain.add_requirements(R3, delegation="PLT1")
    chain.add_requirements(R4, validation="qualified")
    chain.add_stdhl({T1: [R1]})
    chain.add_results((T1, "cas", [R1], "PASSED"))
    total, plan, stdhl, robot, results = chain.run()["tiles"]
    assert total["value"] == 4
    assert plan == {"label": STAGE_PLAN, "waiting": True} and robot == {"label": STAGE_ROBOT, "waiting": True}
    assert (stdhl["value"], stdhl["expected"], stdhl["percent"]) == (1, 2, 50)
    assert (results["value"], results["expected"], results["percent"]) == (1, 3, 33)


# ------------------------------------------------------------------------------------------- camemberts et statistiques

@pytest.fixture
def mixed(chain):
    """Une chaîne avec chaque cas : passée, échouée, non couverte, d'une autre plateforme, qualifiée, hors scope."""
    chain.add_requirements(R1, R2, R3)
    chain.add_requirements(R4, delegation="PLT1", iadt="D")
    chain.add_requirements("SSS_REQ_5", validation="qualified", tome="tome2")
    chain.add_requirements("SSS_REQ_6", validation="out_of_scope", tome="tome2")
    chain.add_results((T1, "cas 1", [R1], "PASSED"), (T1, "cas 2", [R2], "FAILED"))
    chain.add_results(("ESSAI", "cas", [R4], "NOT_RUN"), platform="PLT1", name="plt1.xml")
    return chain


def test_home_charts(mixed):
    """Les six camemberts de l'accueil et leurs parts.
    Exigences : NXV_STAT_REQ_003, NXV_STAT_REQ_009, NXV_STAT_REQ_013."""
    charts = mixed.run()["charts"]
    assert len(charts) == 6
    assert chart(charts, "Exis par plateforme") == {SYSTEM: 5, "PLT1": 1}
    assert chart(charts, "Exis par IADT") == {"Test": 3, "Démonstration": 1, ENDED_QUALIFIED: 1, ENDED_OUT: 1}
    assert chart(charts, "Exis par MOC") == {"MOC4": 6}
    assert chart(charts, "Couverture résultats") == {SYSTEM: 2, "PLT1": 1, NOT_RUN: 1}
    assert chart(charts, "Résultats globaux") == {PASSED: 1, FAILED: 1, NOT_RUN: 2}
    assert chart(charts, f"Résultats {SYSTEM}") == {PASSED: 1, FAILED: 1, NOT_COVERED: 1}


def test_moc_chart_disappears_with_the_moc(mixed):
    """Sans MOC utilisé, pas de camembert des MOC.
    Exigences : NXV_STAT_REQ_003, NXV_PROCESS_REQ_005."""
    mixed.config.set("use_moc", False)
    assert "Exis par MOC" not in [c["title"] for c in mixed.run()["charts"]]


def test_hidden_chart_is_left_out(mixed):
    """Un camembert masqué dans la configuration n'est pas donné à la page.
    Exigence : NXV_STAT_REQ_004."""
    mixed.config.set("show_iadt_chart", False)
    assert "Exis par IADT" not in [c["title"] for c in mixed.run()["charts"]]


def test_result_charts_need_a_results_file(chain):
    """Sans fichier de résultats, ni couverture, ni résultats, ni barres des fiches."""
    chain.add_requirements(R1)
    result = chain.run()
    assert [c["title"] for c in result["charts"]] == ["Exis par plateforme", "Exis par IADT", "Exis par MOC"]
    assert not any(result[k] for k in ("tome_charts", "platform_charts", "result_charts", "result_tome_charts",
                                       "platform_tome_charts"))


def test_small_parts_are_grouped(chain):
    """Au-delà du maximum réglé, les plus petites parts vont dans « Autres », avec leurs exigences ; les parts réservées
    n'y vont jamais.
    Exigences : NXV_STAT_REQ_010, NXV_CONF_REQ_019."""
    chain.config.set("chart_max_parts", 2)
    parts = [(name, [{"id": f"{name}{k}"} for k in range(n)])
             for name, n in (("a", 4), ("b", 2), ("c", 1), (NOT_RUN, 1))]
    # noinspection PyProtectedMember
    made = chain.verification._chart("Titre", "", parts)["parts"]
    assert [(p["label"], p["count"], p["percent"]) for p in made] == [("a", 4, 50), ("Autres", 3, 38), (NOT_RUN, 1, 13)]
    assert made[1]["ids"] == ["b0", "b1", "c0"]


def test_result_colors_are_reserved(mixed):
    """Vert pour PASSED et Couvert, rouge pour FAILED et Absent, gris pour NOT RUN, vert clair pour PARTIALLY PASSED.
    Exigence : NXV_STAT_REQ_006."""
    assert RESERVED[PASSED] == RESERVED[COVERED] != RESERVED[PARTIAL]
    assert RESERVED[FAILED] == RESERVED["Absent"] != RESERVED[NOT_RUN]
    found = next(c for c in mixed.run()["charts"] if c["title"] == "Résultats globaux")
    assert {p["label"]: p["color"] for p in found["parts"]} == {k: RESERVED[k] for k in (PASSED, FAILED, NOT_RUN)}


def test_ended_parts_have_their_own_color(mixed):
    """Les parts qualifiée et hors scope ont chacune la couleur de leur état.
    Exigence : NXV_STAT_REQ_013."""
    found = next(c for c in mixed.run()["charts"] if c["title"] == "Exis par IADT")
    colors = {p["label"]: p.get("color") for p in found["parts"]}
    assert (colors[ENDED_QUALIFIED], colors[ENDED_OUT]) == ("var(--st-qualified)", "var(--st-out-of-scope)")


def test_statistics_bars(mixed):
    """Les barres de la page Statistiques : par tome, par plateforme, et d'une plateforme par tome.
    Exigence : NXV_STAT_REQ_011."""
    result = mixed.run()
    assert chart(result["tome_charts"], "Tome tome1") == {SYSTEM: 2, "PLT1": 1, NOT_RUN: 1}
    assert chart(result["result_tome_charts"], "Tome tome1") == {PASSED: 1, FAILED: 1, NOT_RUN: 2}
    assert chart(result["result_tome_charts"], "Tome tome2") == {ENDED_QUALIFIED: 1, ENDED_OUT: 1}
    assert chart(result["platform_charts"], f"Plateforme {SYSTEM}") == {COVERED: 2, NOT_RUN: 1}
    assert chart(result["result_charts"], f"Plateforme {SYSTEM}") == {PASSED: 1, FAILED: 1, NOT_RUN: 1}
    own = [c for c in result["platform_tome_charts"] if c["platform"] == SYSTEM]
    assert chart(own, "Tome tome1") == {PASSED: 1, FAILED: 1, NOT_COVERED: 1}


# --------------------------------------------------------------------------------------------- schéma d'une exigence

def test_trace_links_the_documents(chain):
    """Le schéma relie l'exigence à son plan, au STDHL, à la fiche Robot, puis au test case.
    Exigences : NXV_TRACE_REQ_020, NXV_SCHEMA_REQ_002."""
    chain.add_requirements(R1)
    chain.add_plan(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    trace = chain.verification.trace(R1)
    assert trace["links"] == [["req", "p0"], ["p0", "s0"], ["s0", "r0"], ["r0", "c0"]]
    assert [s["label"] for s in trace["statuses"]] == ["OK"] * 4
    assert (trace["cases"][0]["result"], trace["cases"][0]["delegated"]) == ("PASSED", True)


def test_trace_shows_the_missing_test(chain):
    """Un test demandé sans fiche Robot ni résultat est montré comme absent.
    Exigences : NXV_TRACE_REQ_020, NXV_SCHEMA_REQ_004."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas", [R1], "PASSED"))
    trace = chain.verification.trace(R1)
    assert {s["test"]: s["found"] for s in trace["stdhl"]} == {T1: True, T2: False}
    assert [r["test"] for r in trace["robot"] if r.get("absent")] == [T2]


def test_trace_shows_only_the_stages_kept(chain):
    """Le schéma n'a ni STDHL ni Robot pour une exigence d'une autre plateforme, ni les étapes retirées du processus.
    Exigence : NXV_PROCESS_REQ_011."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation="PLT1")
    assert [s["stage"] for s in chain.verification.trace(R2)["statuses"]] == [STAGE_PLAN, STAGE_FICHES]
    chain.config.set("process_robot", False)
    assert [s["stage"] for s in chain.verification.trace(R1)["statuses"]] == [STAGE_PLAN, STAGE_STDHL, STAGE_FICHES]


def test_trace_refuses_an_unknown_requirement(chain):
    """Un ID absent de la base est refusé, avec son nom."""
    with pytest.raises(ValueError, match="SSS_REQ_99"):
        chain.verification.trace("SSS_REQ_99")


# ------------------------------------------------------------------------------------------------------ rapport Excel

def read_report(chain):
    """Le rapport complet relu : (nom du fichier, feuille, en-têtes, {exigence: {en-tête: cellule}})."""
    name, content = chain.verification.report()
    sheet = openpyxl.load_workbook(io.BytesIO(content))["Traçabilité"]
    heads = [c.value for c in sheet[1]]
    return name, sheet, heads, {row[0].value: dict(zip(heads, row)) for row in sheet.iter_rows(min_row=2)}


def test_report_has_one_line_per_requirement(chain):
    """Une ligne par exigence : ses statuts, l'étape de perte, son plan, ses tests et ses résultats.
    Exigences : NXV_EXPORT_REQ_001, NXV_EXPORT_REQ_004."""
    chain.add_requirements(R1, R2)
    chain.add_plan(R1, R2)
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_results((T1, "cas", [R1], "PASSED"))
    name, sheet, _, lines = read_report(chain)
    assert name.startswith("NEXUS-V_rapport_") and name.endswith(".xlsx")
    assert list(lines) == [R1, R2]
    line = {head: cell.value for head, cell in lines[R1].items()}
    assert (line[STAGE_PLAN], line[STAGE_FICHES], line["Perdue à l'étape"]) == ("OK", "PARTIEL", STAGE_FICHES)
    assert (line["Résultat des tests"], line["Résultat par plateforme"]) == (PARTIAL, f"{SYSTEM} : {PARTIAL}")
    assert line["Plan d'acceptation (lignes)"].startswith("plan-tome1.docx")
    assert (line["Tests demandés (STDHL)"], line["Tests des résultats"]) == (f"{T1}, {T2}", T1)
    assert line["Tests manquants"] == T2
    assert sheet.freeze_panes == "A2" and sheet.auto_filter.ref == sheet.dimensions


def test_report_colors_the_results(chain):
    """Le résultat d'une exigence est sur le fond de sa couleur.
    Exigence : NXV_EXPORT_REQ_003."""
    chain.add_requirements(R1, R2)
    chain.add_results((T1, "cas 1", [R1], "PASSED"), (T1, "cas 2", [R2], "FAILED"))
    lines = read_report(chain)[3]
    passed, failed = (lines[r]["Résultat des tests"].fill.fgColor.rgb[-6:] for r in (R1, R2))
    assert (passed, failed) == (excel(chain.config, "passed")[0], excel(chain.config, "failed")[0])


def test_report_colors_the_statuses(chain):
    """Dans le rapport, un statut OK est sur fond vert, une exigence absente des résultats sur fond rouge.
    Exigence : NXV_EXPORT_REQ_003."""
    chain.add_requirements(R1, R2)
    chain.add_results((T1, "cas 1", [R1], "PASSED"))
    lines = read_report(chain)[3]
    assert [lines[r][STAGE_FICHES].value for r in (R1, R2)] == ["OK", "MANQUANT"]
    assert [lines[r][STAGE_FICHES].fill.fgColor.rgb[-6:] for r in (R1, R2)] == \
        [excel(chain.config, state)[0] for state in ("passed", "failed")]


@planned_gap(7, "NXV_EXPORT_REQ_003", "ces lignes ne sont pas colorées dans le rapport complet")
@pytest.mark.parametrize("validation", ["qualified", "out_of_scope"])
def test_report_colors_ended_requirements(chain, validation):
    """Dans le rapport, une exigence hors scope est en orange clair, une qualifiée en vert clair.
    Exigence : NXV_EXPORT_REQ_003."""
    chain.add_requirements(R1, validation=validation)
    assert read_report(chain)[3][R1]["Exigence"].fill.fill_type == "solid"


def test_report_never_writes_a_formula(chain):
    """Un titre qui commence par « = » reste un texte.
    Exigence : NXV_EXPORT_REQ_008."""
    chain.add_requirements(R1, title="=1+1")
    cell = read_report(chain)[3][R1]["Titre"]
    assert (cell.value, cell.data_type) == ("=1+1", "s")


def test_report_drops_columns_not_used(chain):
    """Sans MOC ni étape Robot, leurs colonnes ne sont pas dans le rapport.
    Exigences : NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_005."""
    chain.add_requirements(R1)
    chain.config.update({"use_moc": False, "process_robot": False})
    assert not {"MOC", STAGE_ROBOT, "Tests Robot", "Tests sans fiche Robot"} & set(read_report(chain)[2])


@pytest.mark.parametrize("setting, gone", [
    ("process_plan", {STAGE_PLAN, "Plan d'acceptation (lignes)"}),
    ("process_stdhl", {STAGE_STDHL, "Tests demandés (STDHL)", "Tests sans fiche Robot", "Tests manquants"}),
    ("process_robot", {STAGE_ROBOT, "Tests Robot", "Tests sans fiche Robot"})])
def test_report_drops_the_columns_of_a_stage_left_out(chain, setting, gone):
    """Une étape retirée emporte toutes ses colonnes du rapport, et seulement elles.
    Exigences : NXV_PROCESS_REQ_003, NXV_PROCESS_REQ_009, NXV_PROCESS_REQ_010."""
    chain.add_requirements(R1)
    before = set(read_report(chain)[2])
    chain.config.set(setting, False)
    assert before - set(read_report(chain)[2]) == gone


def test_report_without_requirement_is_refused(chain):
    """Il n'y a pas de rapport sans exigence."""
    with pytest.raises(ValueError, match="aucune exigence"):
        chain.verification.report()
