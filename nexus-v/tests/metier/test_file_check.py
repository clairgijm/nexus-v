#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de file_check.py : les problèmes signalés pour chaque type de fichier, les dérogations et le rapport
de vérification avant import.

Les résultats attendus viennent de la spécification (exigences-NEXUS-V.docx). L'accord avec l'import est contrôlé dans
test_file_check_import.py.

Exigences : NXV_CONC_REQ_033, NXV_VERIF_REQ_001, NXV_VERIF_REQ_006.
"""
import re

import pytest

from chain import OTHER_PLATFORMS, SYSTEM, planned_gap
from documents import (PLAN_HEADERS, REQUIREMENT_HEADERS, plan_file, plan_row, requirement_row, requirements_file,
                       results_file, robot_file, single_stdhl_file, stdhl_file, word, workbook)
from metier.file_check import FileCheck, listed, robot_date
from donnees.file_database import EXPECTED_TYPES, FileDatabase
from reports import BETWEEN, COVERAGE, SUMMARY, Report, table_rows, text_of

R1, R2, R3, R4, GHOST = "SSS_COM_REQ_1", "SSS_COM_REQ_2", "SSS_COM_REQ_3", "SSS_COM_REQ_4", "SSS_COM_REQ_99"
T1, T2 = "SYS_COM_A_1", "SYS_COM_A_2"
OTHER = OTHER_PLATFORMS[0]
BLOCKING, WAIVED, SETTLE, IGNORED, CHECK, INFO = ("Bloquant", "Dérogation", "À régler", "Ignoré", "À vérifier",
                                                  "Information")
OPTIONS = ("stdhl_skip_unknown", "stdhl_skip_other_platform", "stdhl2_skip_gaps", "robot_skip_unknown",
           "robot_skip_other_platform", "robot_skip_gaps", "skip_non_delegated_req")


def options(chain, on):
    """Coche ou décoche toutes les options d'import."""
    chain.config.update({option: on for option in OPTIONS})


@pytest.fixture
def base(chain):
    """R1 et R2 à qualifier, R3 déléguée ailleurs, dans tome1 ; R4, déjà qualifiée, dans tome2 ; options décochées."""
    chain.add_requirements(R1, R2)
    chain.add_requirements(R3, delegation=OTHER)
    chain.add_requirements(R4, tome="tome2", validation="qualified")
    options(chain, False)
    return chain


def check(chain, kind, *files):
    """Le rapport de vérification de fichiers (nom, octets, …)."""
    if kind == "fiches":
        files = [(*f, SYSTEM) if len(f) == 2 else f for f in files]
    return Report(getattr(chain.file_check, f"check_{kind}")(list(files)))


# ---------------------------------------------------------------------------------------------------- petits outils

def test_listed_never_cuts_the_list():
    """Les numéros sont tous donnés."""
    assert listed(str(k) for k in range(200)).count(",") == 199


@pytest.mark.parametrize("name, expected", [
    ("2026-02-01_SYS_1.robot", "2026-02-01"), ("x\\2026-02-01-a.robot", "2026-02-01"), ("SYS_2026-02-01.robot", ""),
    ("", "")])
def test_the_date_of_a_robot_file(name, expected):
    """La date en tête du nom, sans le dossier.
    Exigence : NXV_IMPORT_REQ_090."""
    assert robot_date(name) == expected


# ------------------------------------------------------------------------------------------------------- exigences

def requirements_report(chain, *rows, tome="tome1"):
    """Le rapport d'un classeur d'exigences fait de ces lignes."""
    return check(chain, "requirements", ("e.xlsx", requirements_file(*rows), "", tome))


@pytest.mark.parametrize("rows, words, expected", [
    ([requirement_row(R1), requirement_row(R1)], f"{R1} présente sur plusieurs lignes (2, 3)", SETTLE),
    ([requirement_row(R1, delegation="PLT9")], "nouvelle plateforme à ajouter : PLT9", CHECK),
    ([requirement_row(R1, moc="MOC7")], "ligne 2", BLOCKING),
    ([requirement_row(R1, iadt="")], "ligne 2", BLOCKING),
    ([requirement_row(R1, delegation="")], "ligne 2", BLOCKING),
    ([requirement_row(R1), requirement_row(R4)], f"aucune exigence du fichier n'est importée : tome2 : {R4}", BLOCKING),
    ([requirement_row(R1, releases="B")], "aucune exigence en release A", BLOCKING),
    ([requirement_row(GHOST)], f"absente de la base : {GHOST}", INFO),
    ([requirement_row(R1, "Changé")], f"au titre modifié (tome tome1) : {R1}", INFO),
    ([requirement_row(R1, validation="QUALIFIE")], "à la validation modifiée", INFO),
])
def test_the_problems_of_a_requirements_file(base, rows, words, expected):
    """Chaque problème d'un fichier d'exigences a sa sévérité.
    Exigences : NXV_VERIF_REQ_006, NXV_IMPORT_REQ_021, NXV_IMPORT_REQ_022, NXV_IMPORT_REQ_026, NXV_IMPORT_REQ_088."""
    assert requirements_report(base, *rows).severities("e.xlsx", words) == [expected]


IGNORED_LINES = [(requirement_row(R2, releases="B"), R2), (requirement_row("SSS_COM"), "SSS_COM")]


@pytest.mark.parametrize("row, words", IGNORED_LINES)
def test_an_ignored_line_is_listed(base, row, words):
    """Une ligne hors release, ou au numéro hors du format, est listée sans refuser le fichier.
    Exigence : NXV_IMPORT_REQ_020."""
    report = requirements_report(base, requirement_row(R1), row)
    assert any(words in text and "à l'import" in text for _, text, _ in report.problems("e.xlsx"))
    assert report.summary["blocking"] == 0


@pytest.mark.parametrize("row, words", IGNORED_LINES)
def test_an_ignored_line_has_its_severity(base, row, words):
    """Une ligne qui ne serait pas importée porte la sévérité Ignoré.
    Exigence : NXV_VERIF_REQ_006."""
    assert IGNORED in requirements_report(base, requirement_row(R1), row).severities("e.xlsx", words)


def test_a_line_without_title_is_ignored(base):
    """Une ligne sans titre est ignorée et listée.
    Exigence : NXV_IMPORT_REQ_028."""
    assert requirements_report(base, requirement_row(R1, "")).severities("e.xlsx", "sans titre") == [IGNORED]


def test_a_line_without_id_is_ignored(base):
    """Une ligne sans ID est ignorée et listée par son numéro de ligne, et le bilan la compte.
    Exigences : NXV_IMPORT_REQ_027, NXV_IMPORT_REQ_028."""
    report = requirements_report(base, requirement_row(R1), requirement_row(""), requirement_row(R2, ""))
    assert report.severities("e.xlsx", "1 ligne sans ID d'exigence, ignorée à l'import : ligne 3") == [IGNORED]
    assert "2 ignorées" in text_of(report.part("e.xlsx"))


def test_the_balance_of_an_import(base):
    """Le rapport compte les exigences ajoutées, mises à jour, retirées et ignorées ; rien pour un fichier rejeté.
    Exigence : NXV_IMPORT_REQ_027."""
    rows = requirement_row(R1, "Changé"), requirement_row(GHOST), requirement_row("SSS_COM_REQ_98", releases="B")
    text = text_of(requirements_report(base, *rows).part("e.xlsx"))
    assert "bilan de l'import : 1 ajoutée, 1 mise à jour, 2 retirées, 1 ignorée (0 inchangée)" in text
    assert "0 retirée" not in text
    refused = text_of(requirements_report(base, requirement_row(R1), requirement_row(R4)).part("e.xlsx"))
    assert "fichier rejeté, rien n'est importé" in refused and "bilan de l'import" not in refused


def test_the_differences_have_their_reason(base):
    """Chaque différence avec le tome est donnée avec sa raison.
    Exigence : NXV_VERIF_REQ_005."""
    base.requirements.edit("tome1", "update", R2, {"id": R2, "title": "À la main"}, base.config)
    base.add_requirements("SSS_COM_REQ_5", "SSS_COM_REQ_6", "SSS_COM_REQ_7")
    base.requirements.edit("tome1", "delete", "SSS_COM_REQ_5")
    report = requirements_report(
        base, requirement_row(R1, "Changé", validation="B"), requirement_row(R2), requirement_row(GHOST),
        requirement_row("SSS_COM_REQ_5"), requirement_row("SSS_COM_REQ_6", ""),
        requirement_row("SSS_COM_REQ_7", releases="B"))
    rows = [[text for _, text in cells] for _, cells in table_rows(report.part("e.xlsx"))]
    for expected in (["", "Validation", "à qualifier", "hors scope", "« Validation releases » du fichier : B"],
                     [R1, "Titre", "Titre", "Changé", "valeur différente dans le fichier"],
                     [R2, "Titre", "À la main", "Titre", "valeur différente dans le fichier ; la correction faite à la "
                                                         "main dans la base est remplacée"],
                     [GHOST, "Titre", "A", "absente du tome"],
                     ["SSS_COM_REQ_5", "Titre", "A", "supprimée à la main dans la base, rétablie par le fichier"],
                     [R3, "Titre", "A", "absente du fichier"],
                     ["SSS_COM_REQ_6", "Titre", "A", "sans titre dans le fichier : ligne ignorée"],
                     ["SSS_COM_REQ_7", "Titre", "A", "hors de la release de la base dans le fichier"]):
        assert expected in rows, expected


def test_a_workbook_without_a_column_is_refused(base):
    """Une colonne obligatoire absente refuse le fichier, en la nommant.
    Exigences : NXV_IMPORT_REQ_013, NXV_VERIF_REQ_006."""
    content = workbook(("Exigences", [REQUIREMENT_HEADERS[:6], requirement_row(R1)[:6]]))
    (severity, text, _), = check(base, "requirements", ("e.xlsx", content)).problems("e.xlsx")
    assert severity == BLOCKING and text.startswith("en-tête non conforme") and "Délégation" in text


def test_the_checked_sheet_is_the_chosen_one(base):
    """Pour un classeur de plusieurs feuilles, la feuille choisie est vérifiée et nommée.
    Exigences : NXV_VERIF_REQ_002, NXV_IMPORT_REQ_018."""
    content = workbook(("Une", [REQUIREMENT_HEADERS, requirement_row(R1)]),
                       ("Deux", [REQUIREMENT_HEADERS, requirement_row(GHOST)]))
    report = check(base, "requirements", ("e.xlsx", content, "Deux", "tome1"))
    assert report.severities("e.xlsx", "la feuille « Deux » a été vérifiée") == [INFO]
    assert report.severities("e.xlsx", GHOST) == [INFO]


def test_removed_requirements_are_announced(base):
    """Les exigences du tome absentes du fichier sont annoncées retirées : le fichier remplace le tome.
    Exigence : NXV_IMPORT_REQ_060."""
    report = requirements_report(base, requirement_row(R1))
    words = f"du tome tome1 absentes du fichier : {R2}, {R3}"
    assert report.severities("e.xlsx", words) == [CHECK]


def test_the_corrections_by_hand_are_announced(base):
    """Une correction faite à la main que le fichier remplace est à vérifier ; une exigence ajoutée à la main absente
    du fichier est un choix à faire à l'import.
    Exigences : NXV_GEN_REQ_046, NXV_GEN_REQ_053."""
    base.requirements.import_file(base.files, requirements_file(requirement_row(R1), requirement_row(R2),
                                                                requirement_row(R3, delegation=OTHER)),
                                  "tome1.xlsx", "tome1", config=base.config, releases=["A"], choices={})
    base.requirements.edit("tome1", "update", R2, {"id": R2, "title": "À la main"}, base.config)
    base.requirements.edit("tome1", "add", None, {"id": GHOST, "title": "Saisie", "iadt": "T", "moc": "MOC4",
                                                  "delegation": SYSTEM}, base.config)
    report = requirements_report(base, requirement_row(R1), requirement_row(R2), requirement_row(R3, delegation=OTHER))
    assert report.severities("e.xlsx", f"remplacée par le fichier : {R2}") == [CHECK]
    assert report.severities("e.xlsx", f"ajoutée à la main et absente du fichier : {GHOST}") == [SETTLE]


def test_the_differences_are_given_field_by_field(base):
    """Chaque champ modifié est donné avec sa valeur avant et après ; les exigences ajoutées et retirées sont listées.
    Exigence : NXV_VERIF_REQ_005."""
    part = requirements_report(base, requirement_row(R1, "Changé", iadt="D"), requirement_row(GHOST)).part("e.xlsx")
    assert f'<td>{R1}</td><td>Titre</td><td class="old">Titre</td><td class="new">Changé</td>' in part
    assert '<td>IADT</td><td class="old">T</td><td class="new">D</td>' in part
    assert "1 exigence ajoutée, 1 modifiée" in part and "2 retirées" in part
    assert "Exigences retirées du tome (2)" in part


def test_the_outcome_lists_imported_and_skipped_requirements(base):
    """Le bilan donne le tome, les exigences importées et celles qui ne le sont pas, avec la raison.
    Exigence : NXV_IMPORT_REQ_027."""
    part = requirements_report(base, requirement_row(R1), requirement_row(R2, releases="B")).part("e.xlsx")
    outcome = part[part.index('<table class="outcome">'):].split("</table>")[0]
    assert "Importées dans le tome tome1 (1)" in outcome and "Non importées (1)" in outcome
    assert f"hors de la release A (release B) (1) : {R2}" in outcome


def test_problems_between_requirements_files(base):
    """Un tome dans deux fichiers pose un choix ; une exigence dans deux fichiers aussi.
    Exigence : NXV_VERIF_REQ_005."""
    files = [(name, requirements_file(requirement_row(R1)), "", "tome1") for name in ("a.xlsx", "b.xlsx")]
    report = check(base, "requirements", *files)
    assert report.severities(BETWEEN, f"dans plusieurs fichiers (a.xlsx et b.xlsx) : {R1}") == [SETTLE]
    assert report.severities(BETWEEN, "tome tome1 concerné par 2 fichiers") == [SETTLE]


# ------------------------------------------------------------------------------------------------------------ plans

P1, P2, P3 = plan_row(R1), plan_row(R2), plan_row(R3, delegation=OTHER)


@pytest.mark.parametrize("rows, words", [
    ([P1, P2], f"1 exigence du tome tome1 absente du plan : {R3}"),
    ([P1, P2, P3, plan_row(GHOST)], f"1 numéro qui n'est pas une exigence de la base : {GHOST}"),
    ([P1, P2, P3, plan_row(R4, validation="qualifiée")], f"1 exigence d'un autre tome que tome1 (tome2) : {R4}"),
    ([P1, P2, P3, P1], f"1 exigence citée plus d'une fois dans le plan : {R1}"),
    ([P1, plan_row(R2, iadt="D"), P3], f"{R2} : « D » au lieu de « T »"),
    ([P1, plan_row(R2, validation="hors scope"), P3], f"{R2} : "),
])
def test_each_difference_of_a_plan_is_blocking(base, rows, words):
    """Chaque différence avec les exigences du tome est Bloquant, avec l'exigence concernée.
    Exigences : NXV_IMPORT_REQ_034, NXV_VERIF_REQ_005."""
    report = check(base, "plans", ("plan.docx", plan_file(*rows)))
    assert report.severities("plan.docx", words) == [BLOCKING] and len(report.problems("plan.docx")) == 1


def test_the_place_of_a_plan_difference(base):
    """L'emplacement donne le tableau et les lignes.
    Exigence : NXV_VERIF_REQ_005."""
    report = check(base, "plans", ("plan.docx", plan_file(P1, P2, P3, P1)))
    assert "tableau 1, lignes 2, 5" in report.part("plan.docx")


@pytest.mark.parametrize("content, words", [
    (b"pas un document", "fichier illisible ou rejeté"),
    (word("Sans tableau"), "fichier illisible ou rejeté"),
    (plan_file(plan_row(GHOST)), "aucune exigence du plan n'est dans la base"),
    (word([PLAN_HEADERS, P1, P2, P3], [PLAN_HEADERS[:3], P1[:3]]), "tableau de plan incomplet"),
], ids=["illisible", "sans tableau", "inconnu", "incomplet"])
def test_a_plan_that_cannot_be_compared_is_blocking(base, content, words):
    """Un plan illisible, sans exigence de la base ou au tableau incomplet est rejeté, avec la cause.
    Exigences : NXV_IMPORT_REQ_034, NXV_IMPORT_REQ_059."""
    assert check(base, "plans", ("plan.docx", content)).severities("plan.docx", words) == [BLOCKING]


def test_a_plan_replaces_the_plan_of_its_tome(base):
    """Un plan accepté annonce celui qu'il remplace ; deux plans d'un tome sont tous les deux rejetés.
    Exigence : NXV_IMPORT_REQ_060."""
    base.add_plan(R1, R2, R3)
    content = plan_file(P1, P2, P3)
    assert check(base, "plans", ("neuf.docx", content)).problems("neuf.docx") == \
        [(INFO, "remplace le plan du tome tome1 déjà importé : plan-tome1.docx", "")]
    report = check(base, "plans", ("a.docx", content), ("b.docx", content))
    assert [report.severities(n, "concerné par 2 plans") for n in ("a.docx", "b.docx")] == [[BLOCKING], [BLOCKING]]


# ------------------------------------------------------------------------------------------------------------ STDHL

def stdhl_report(chain, tests, name="s.docx"):
    """Le rapport d'un STDHL de format 1."""
    return check(chain, "stdhl", (name, stdhl_file(tests)))


def test_the_requirements_no_stdhl_would_cite(base):
    """Les exigences de la plateforme de niveau système qu'aucun STDHL ne citerait sont listées tome par tome, celles
    spécifiées pour la première fois aussi ; une exigence qualifiée ou déléguée ailleurs n'est pas attendue.
    Exigence : NXV_VERIF_REQ_008."""
    base.add_requirements("SSS_COM_REQ_5", tome="tome2")
    report = stdhl_report(base, {T1: [R1]})
    missing = [text for severity, text, _ in report.problems("s.docx") if severity == CHECK]
    assert [(t.split(" citée")[0], t[t.rindex(" : ") + 3:]) for t in missing] == \
        [("1 exigence de TOP du tome tome1", R2), ("1 exigence de TOP du tome tome2", "SSS_COM_REQ_5")]
    assert report.severities("s.docx", "tome tome1 : 1 exigence citée par ce fichier et par aucun STDHL déjà importé : "
                             + R1) == [INFO]


def test_a_stdhl_of_the_same_name(base):
    """Un STDHL de même nom est remplacé : ce qu'il n'apporte plus est signalé, et les tests modifiés aussi.
    Exigences : NXV_VERIF_REQ_008, NXV_IMPORT_REQ_060."""
    base.add_stdhl({T1: [R1, R2]}, name="s.docx")
    report = stdhl_report(base, {T2: [R1]})
    assert report.severities("s.docx", "un fichier STDHL de même nom est déjà importé") == [INFO]
    assert report.severities("s.docx", f"plus par aucun après l'import : {R2}") == [CHECK]
    assert report.severities("s.docx", f"au test demandé modifié : {R1}") == [INFO]


def test_a_requirement_in_several_stdhl_is_accepted(base):
    """Une exigence citée par deux STDHL ne donne aucun problème entre les fichiers ; le même fichier deux fois, si.
    Exigence : NXV_IMPORT_REQ_040."""
    files = [("a.docx", stdhl_file({T1: [R1, R2]})), ("b.docx", stdhl_file({T2: [R1, R2]}))]
    assert not check(base, "stdhl", *files).part(BETWEEN)
    assert check(base, "stdhl", files[0], files[0]).severities(BETWEEN, "a.docx sélectionné plusieurs fois") == [SETTLE]


def test_the_anomalies_of_a_stdhl(base):
    """Une exigence qualifiée est signalée, une exigence sans test aussi, un document illisible est rejeté.
    Exigences : NXV_TRACE_REQ_004, NXV_VERIF_REQ_006."""
    report = stdhl_report(base, {"Paragraphe sans nom de test": [R1, R4]})
    assert report.severities("s.docx", "sans test SYS_") == [CHECK]
    assert report.severities("s.docx", f"1 exigence qualifiée citée par ce STDHL : {R4}") == [INFO]
    assert check(base, "stdhl", ("s.docx", b"rien")).severities("s.docx", "fichier illisible ou rejeté") == [BLOCKING]


# ------------------------------------------------------------------------------------------------------------ Robot

def robot_report(chain, cited, name=f"{T1}.robot"):
    """Le rapport d'une fiche Robot d'un test case."""
    return check(chain, "robot", (name, robot_file({"cas 1": cited})))


def test_a_robot_file_against_the_stdhl(base):
    """Les exigences demandées par le STDHL et non citées sont à vérifier, celles en plus pour information ; sans le
    STDHL dans le processus, rien n'est comparé.
    Exigence : NXV_VERIF_REQ_006."""
    name = f"{T1}.robot"
    assert robot_report(base, R1).severities(name, f"test {T1} demandé par aucun STDHL") == [INFO]
    base.add_stdhl({T1: [R2, R4]})
    report = robot_report(base, R1)
    assert report.severities(name, f"par le STDHL pour le test {T1} et citée par aucun test case : {R2}") == [CHECK]
    assert report.severities(name, f"que le STDHL ne demande pas pour le test {T1} : {R1}") == [INFO]
    base.config.update({"process_stdhl": False})
    assert not robot_report(base, R1).severities(name, "STDHL")


@pytest.mark.parametrize("date, expected", [("2026-01-01", CHECK), ("2026-03-01", INFO)])
def test_an_older_robot_file_is_announced(base, date, expected):
    """La fiche Robot du même test est remplacée ; le rapport prévient quand la fiche importée est plus récente.
    Exigence : NXV_IMPORT_REQ_060."""
    base.add_robot(T1, R1)
    with base.sql.transaction() as db:
        db.execute("UPDATE files SET name = ? WHERE source = 'robot'", (f"2026-02-01_{T1}.robot",))
    name = f"{date}_{T1}.robot"
    assert robot_report(base, R1, name).severities(name, f"la fiche Robot du test {T1}") == [expected]


def test_the_requirements_no_robot_file_would_cite(base):
    """Les exigences à qualifier de la plateforme de niveau système non codées sont listées, celles perdues aussi ; deux
    fiches du même test sont signalées.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_060."""
    base.add_robot(T1, R1)
    report = robot_report(base, R4)
    assert report.severities(f"{T1}.robot", f"ni celles déjà importées ni ces fichiers : {R2}") == [CHECK]
    assert report.severities(f"{T1}.robot", f"plus par aucune après l'import : {R1}") == [CHECK]
    content = robot_file({"cas 1": R1})
    report = check(base, "robot", (f"{T1}.robot", content), (f"2026-01-01_{T1}.robot", content))
    assert report.severities(BETWEEN, f"test {T1} donné par plusieurs fichiers") == [CHECK]
    assert check(base, "robot", ("x.robot", b"rien")).severities("x.robot", "fichier rejeté") == [BLOCKING]


# ---------------------------------------------------------------------------------------------- fichiers de résultats

def results_report(chain, *cases, platform=SYSTEM):
    """Le rapport d'un fichier de résultats."""
    return check(chain, "fiches", ("r.xml", results_file(*cases), platform))


def test_the_information_of_a_results_file(base):
    """Tests et test cases non demandés, échoués, non exécutés ou sans titre : signalés pour information.
    Exigences : NXV_IMPORT_REQ_047, NXV_IMPORT_REQ_050."""
    base.stdhl.load_file(base.files, base.requirements, single_stdhl_file({T1: ([R1], {1: [R1]})}), "u.docx", None,
                         ["A"], base.config)
    report = results_report(base, (T1, "TEST CASE #1", [R1], ["FAILED"]), (T1, "cas 7", [R1], []),
                            (T2, "cas 1", [R4], ["PASSED"]), (T1, "", [R1], ["PASSED"]))
    for words in (f"1 test qu'aucun STDHL ne demande, importé : {T2}", f"1 test case FAILED : {T1} / TEST CASE #1",
                  f"1 test case non exécuté : {T1} / cas 7", "1 test case sans titre, ignoré", "du STDHL de leur test",
                  f"1 exigence qualifiée citée par ces fichiers : {R4}"):
        assert report.severities("r.xml", words) == [INFO], words
    assert report.summary["blocking"] == 0


def test_an_unknown_number_of_another_platform_is_ignored(base):
    """Un ID inconnu refuse le fichier de la plateforme de niveau système ; ailleurs, il est ignoré et signalé.
    Exigence : NXV_IMPORT_REQ_005."""
    words = f"1 numéro absent de la base des exigences : {GHOST}"
    assert results_report(base, (T1, "x", [R1, GHOST], [])).severities("r.xml", words) == [BLOCKING]
    assert results_report(base, (T1, "x", [R3, GHOST], []), platform=OTHER).severities("r.xml", words) == [INFO]


def test_the_tests_still_missing(base):
    """Après l'import, une exigence sans tous les tests demandés par le STDHL est à vérifier, avec les tests manquants.
    Exigences : NXV_TRACE_REQ_018, NXV_VERIF_REQ_005."""
    base.add_stdhl({T1: [R1], T2: [R1]})
    report = results_report(base, (T1, "x", [R1], ["PASSED"]))
    assert report.severities("r.xml", f"après import (PARTIEL) : {R1} ({T2})") == [CHECK]


def test_an_unknown_result_is_announced(base):
    """Un résultat autre que PASSED, FAILED ou NOT RUN est signalé.
    Exigence : NXV_IMPORT_REQ_051."""
    assert CHECK in results_report(base, (T1, "x", [R1], ["SKIPPED"])).severities("r.xml", "SKIPPED")


@pytest.mark.parametrize("value", ["NOT RUN", "not_run", "Passed", "FAILED", ""])
def test_a_known_result_is_not_announced(base, value):
    """PASSED, FAILED, NOT RUN (quelle que soit la casse) et un résultat vide ne sont pas signalés comme inconnus.
    Exigence : NXV_IMPORT_REQ_051."""
    assert results_report(base, (T1, "x", [R1], [value])).severities("r.xml", "résultat inconnu") == []


@pytest.mark.parametrize("platform", ["", "PLT9"])
def test_a_results_file_needs_a_known_platform(base, platform):
    """Sans plateforme, ou avec une plateforme absente de la configuration, rien n'est vérifié.
    Exigences : NXV_IMPORT_REQ_047, NXV_IMPORT_REQ_091."""
    with pytest.raises(ValueError, match="plateforme"):
        base.file_check.check_fiches([("r.xml", results_file((T1, "x", [R1], [])), platform)])


def test_results_files_that_cannot_be_read(base):
    """Un XML mal formé est rejeté ; le même fichier choisi deux fois est signalé.
    Exigences : NXV_IMPORT_REQ_059, NXV_VERIF_REQ_005."""
    assert [p[0] for p in check(base, "fiches", ("r.xml", b"<a>")).problems("r.xml")] == [BLOCKING]
    twice = [("r.xml", results_file((T1, "x", [R1], [])))] * 2
    assert check(base, "fiches", *twice).severities(BETWEEN, "r.xml sélectionné plusieurs fois") == [SETTLE]


@pytest.mark.parametrize("kind, name", [
    ("requirements", "r.docx"), ("plans", "p.xlsx"), ("stdhl", "s.xml"), ("robot", f"{T1}.txt"), ("fiches", "r.robot"),
    ("justifs", "j.docx"), ("faits", "f.XML")])
def test_a_file_of_another_type_is_refused_with_the_expected_type(base, kind, name):
    """Un fichier dont l'extension n'est pas celle de sa boîte est rejeté, avec le type que la boîte attend ; les
    majuscules de l'extension ne comptent pas.
    Exigence : NXV_IMPORT_REQ_058."""
    box, what, extensions = EXPECTED_TYPES[kind]
    problems = check(base, kind, (name, b"x")).problems(name)
    assert [text for severity, text, _ in problems if severity == BLOCKING] == [
        f"type de fichier erroné : « {name} » n'est pas {what} ; la boîte {box} attend un fichier "
        + " ou ".join(extensions)]
    for extension in extensions:   # l'extension attendue, en majuscules ou non, n'est pas refusée
        FileDatabase.expect_type(kind, "a" + extension.upper())


@pytest.mark.parametrize("kind, name, content, words", [
    ("robot", f"{T1}.robot", word(), "n'est pas une fiche Robot"),
    ("fiches", "r.xml", b"pas du XML", "n'est pas un fichier de résultats XML")], ids=["Robot", "Résultats"])
def test_a_content_of_another_type_says_the_expected_type(base, kind, name, content, words):
    """Un fichier qui a l'extension de sa boîte mais un autre contenu est rejeté, en disant le type attendu.
    Exigence : NXV_IMPORT_REQ_058."""
    assert check(base, kind, (name, content)).severities(name, words) == [BLOCKING]


# Un fichier composé OLE : la forme d'un fichier Office protégé par un mot de passe (il porte le flux EncryptedPackage)
# ou d'un ancien format (.xls, .doc). Imitation : la signature et le nom du flux suffisent à la lecture.
OLE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + bytes(504)
PROTECTED, OLD = OLE + "EncryptedPackage".encode("utf-16-le") + bytes(64), OLE + bytes(600)
OFFICE = {"requirements": ("r.xlsx", "Excel"), "plans": ("p.docx", "Word"), "stdhl": ("s.docx", "Word"),
          "justifs": ("j.xlsx", "Excel"), "faits": ("f.xlsx", "Excel")}


@pytest.mark.parametrize("kind", [*OFFICE, "robot", "fiches"])
def test_an_empty_file_is_refused_with_its_cause(base, kind):
    """Un fichier vide est rejeté en le disant, et la correction demande de choisir le bon fichier.
    Exigence : NXV_IMPORT_REQ_059."""
    name = {"robot": f"{T1}.robot", "fiches": "r.xml"}.get(kind) or OFFICE[kind][0]
    blocking = [(t, f) for s, t, f in check(base, kind, (name, b"")).problems(name) if s == BLOCKING]
    assert len(blocking) == 1 and "fichier vide" in blocking[0][0] and "choisir le bon fichier" in blocking[0][1]


@pytest.mark.parametrize("kind", OFFICE)
@pytest.mark.parametrize("content, cause, fix", [
    (PROTECTED, "protégé par un mot de passe", "retirer le mot de passe dans {}"),
    (OLD, "97-2003", "l'ouvrir dans {} et l'enregistrer au format")], ids=["mot de passe", "ancien format"])
def test_a_protected_or_old_office_file_is_named_as_such(base, kind, content, cause, fix):
    """Un classeur ou un document Word protégé par un mot de passe, ou d'un ancien format, est rejeté avec sa cause et
    ce qu'il faut faire, dans l'application du fichier.
    Exigence : NXV_IMPORT_REQ_059."""
    name, application = OFFICE[kind]
    blocking = [(t, f) for s, t, f in check(base, kind, (name, content)).problems(name) if s == BLOCKING]
    assert len(blocking) == 1 and cause in blocking[0][0] and fix.format(application) in blocking[0][1]


# ------------------------------------------------------------------------------------------------------ dérogations

UNKNOWN, ELSEWHERE = "Ignorer les exigences inconnues", "Ignorer les exigences d'une autre plateforme"
WAIVABLE = {
    "stdhl_skip_unknown": ("stdhl", "s.docx", stdhl_file({T1: [R1, GHOST]}), UNKNOWN, GHOST),
    "stdhl_skip_other_platform": ("stdhl", "s.docx", stdhl_file({T1: [R1, R3]}), ELSEWHERE, R3),
    "stdhl2_skip_gaps": ("stdhl", "s.docx", single_stdhl_file({T1: ([R1, R2], {1: [R1]})}),
                         "Ne pas bloquer sur un écart", R2),
    "robot_skip_unknown": ("robot", f"{T1}.robot", robot_file({"x": f"{R1} {GHOST}"}), UNKNOWN, GHOST),
    "robot_skip_other_platform": ("robot", f"{T1}.robot", robot_file({"x": f"{R1} {R3}"}), ELSEWHERE, R3),
    "robot_skip_gaps": ("robot", f"{T1}.robot", robot_file({"x": R1}, declared=f"{R1} {R2}"),
                        "Ne pas bloquer sur un écart", R2),
    "skip_non_delegated_req": ("fiches", "r.xml", results_file((T1, "x", [R1, R3], ["PASSED"])),
                               "Ignorer les exigences non déléguées", R3),
}


@pytest.mark.parametrize("option", WAIVABLE)
def test_a_rule_is_waived_only_by_its_own_option(base, option):
    """Décochée, la règle refuse le fichier, même avec toutes les autres options ; cochée, elle donne une dérogation qui
    nomme l'option et l'exigence non importée, et l'import accepte le fichier.
    Exigences : NXV_CONF_REQ_012, NXV_CONF_REQ_018, NXV_VERIF_REQ_006, NXV_VERIF_REQ_012."""
    kind, name, content, label, number = WAIVABLE[option]
    options(base, True)
    base.config.update({option: False})
    problems = check(base, kind, (name, content)).problems(name)
    assert [number in text for severity, text, _ in problems if severity == BLOCKING] == [True]
    assert WAIVED not in [severity for severity, _, _ in problems]
    options(base, False)
    base.config.update({option: True})
    report = check(base, kind, (name, content))
    text, = [t for severity, t, _ in report.problems(name) if severity == WAIVED]
    assert f"dérogation accordée par l'option « {label} »" in text and number in text
    assert report.summary["blocking"] == 0 and report.counts()[0][:2] == [0, 1]
    extra = {"platform": SYSTEM} if kind == "fiches" else {}
    getattr(base, kind).load_file(base.files, base.requirements, content, name, None, ["A"], base.config, **extra)


def test_a_waived_requirement_is_not_counted_as_specified(base):
    """Une exigence d'une autre plateforme ignorée par dérogation n'est pas comptée parmi celles que le STDHL apporte.
    Exigences : NXV_VERIF_REQ_008, NXV_VERIF_REQ_012."""
    base.config.update({"stdhl_skip_other_platform": True})
    texts = [t for severity, t, _ in stdhl_report(base, {T1: [R1, R3]}).problems("s.docx") if severity == INFO]
    assert texts and not any(R3 in t for t in texts)


def test_other_blocking_rules_cannot_be_waived(base):
    """Toutes les options cochées, une autre règle bloquante refuse toujours le fichier.
    Exigence : NXV_CONF_REQ_018."""
    options(base, True)
    for kind, name, content in (("plans", "p.docx", plan_file(P1)), ("stdhl", "s.docx", word("vide")),
                                ("robot", "x.robot", b""),
                                ("fiches", "r.xml", results_file((T1, "x", [R1, GHOST], []))),
                                ("requirements", "e.xlsx", requirements_file(requirement_row(R1, moc="MOC7")))):
        assert check(base, kind, (name, content)).summary["blocking"] > 0, kind


def test_a_waiver_stands_out_in_the_report(base):
    """La dérogation est sur fond orange clair, juste après les problèmes bloquants, comptée en tête et par fichier ; la
    couleur reste à l'impression.
    Exigences : NXV_VERIF_REQ_013, NXV_VERIF_REQ_015."""
    base.config.update({"stdhl_skip_unknown": True})
    report = stdhl_report(base, {T1: [R1, R3, GHOST]})
    assert [severity for severity, _, _ in report.problems("s.docx")][:2] == [BLOCKING, WAIVED]
    assert '<tr class="waived"><td><span class="badge derogation">Dérogation</span>' in report.part("s.docx")
    assert report.html.count('<tr class="waived">') == 1
    summary = report.part(SUMMARY)
    assert summary.index("<b>1 dérogation</b> à une règle bloquante") < summary.index("<table>")
    assert report.counts()[0][:2] == [1, 1]
    style = report.html.split("</style>")[0]
    assert "tr.waived td, td.waived, .waived-note { background: var(--st-partial-bg); }" in style
    assert re.search(r"tr\.waived td[^}]*print-color-adjust: exact", style)
    assert 'class="waived-note"' not in stdhl_report(base, {T1: [R1]}).html


def test_a_waiver_is_counted_among_the_importable_files(base):
    """Le nombre de fichiers avec dérogation est donné parmi ceux qui sont importables.
    Exigence : NXV_VERIF_REQ_016."""
    base.config.update({"stdhl_skip_unknown": True})
    report = check(base, "stdhl", ("a.docx", stdhl_file({T1: [R1, GHOST]})), ("b.docx", stdhl_file({T1: [R1]})),
                   ("c.docx", b""))
    assert [verdict for _, (verdict,) in report.verdicts()][2] == "Rejeté à l'import"
    assert report.summary["text"].startswith("3 fichiers vérifiés : 1 rejeté, 0 avec des choix à faire, 2 ")
    assert "dont 1 avec dérogation" in report.summary["text"]


def test_the_verdict_of_a_waived_file(base):
    """Le résultat d'un fichier avec dérogation est « Importable, avec dérogation ».
    Exigence : NXV_VERIF_REQ_014."""
    base.config.update({"stdhl_skip_unknown": True})
    assert stdhl_report(base, {T1: [R1, GHOST]}).verdicts() == [("s.docx", ["Importable, avec dérogation"])]


# ---------------------------------------------------------------------------------------------------------- rapport

@pytest.mark.parametrize("severities, expected", [
    ([], "info"), (["info", "verifier"], "verifier"), (["verifier", "ignore"], "ignore"),
    (["ignore", "regler"], "regler"),
    (["regler", "derogation"], "derogation"), (["derogation", "bloquant"], "bloquant"),
])
def test_the_verdict_is_the_worst_severity(severities, expected):
    """Le résultat d'un fichier est sa sévérité la plus grave.
    Exigence : NXV_VERIF_REQ_006."""
    verdict, counts = FileCheck._verdict([{"severity": s} for s in severities])
    assert verdict == expected and sum(counts.values()) == len(severities)


def test_the_report_is_autonomous(base):
    """Le rapport s'ouvre sans le serveur : ni script, ni lien, ni image à chercher ailleurs ; les textes sont échappés.
    Exigence : NXV_VERIF_REQ_004."""
    result = base.file_check.check_stdhl([("<b>&.docx", stdhl_file({T1: [R1]}))])
    assert not re.search(r'<script|<link|@import|(?:src|href)="(?!data:|#)', result["html"])
    assert "&lt;b&gt;&amp;.docx" in result["html"] and "<b>&.docx" not in result["html"]
    assert re.fullmatch(r"verification-stdhl-\d{4}-\d\d-\d\d-\d{4}\.html", result["file_name"])


def test_the_report_gives_its_summary(base):
    """La synthèse dit comment l'import est simulé, puis donne par fichier ses tomes, son résultat et ses problèmes.
    Exigence : NXV_VERIF_REQ_005."""
    report = check(base, "plans", ("plan.docx", plan_file(P1, plan_row(R4, validation="qualifiée"))))
    assert "Hypothèse : chaque plan accepté remplace les plans de son tome" in report.part(SUMMARY)
    assert report.counts() == [[2, 0, 0, 0, 0, 0]] and "<td>tome1</td>" in report.part(SUMMARY)
    assert "Rien n'a été importé" in report.summary["text"]


def test_the_summary_counts_every_severity(base):
    """La synthèse donne, par fichier, le nombre de problèmes de chaque sévérité, Information comprise.
    Exigences : NXV_VERIF_REQ_005, NXV_VERIF_REQ_006."""
    report = stdhl_report(base, {T1: [R1, R4], "Paragraphe sans nom de test": [R2, GHOST]})
    assert "<th>Informations</th>" in report.part(SUMMARY)
    found = [severity for severity, _, _ in report.problems("s.docx")]
    assert report.counts() == [[found.count(s) for s in (BLOCKING, WAIVED, SETTLE, IGNORED, CHECK, INFO)]]
    assert report.counts()[0][0] == 1 and report.counts()[0][-1] >= 2


def test_the_coverage_shows_its_trend(base):
    """Une hausse est en vert, une baisse en orange ; une étape sans fichier avant ni après n'a pas de ligne.
    Exigence : NXV_VERIF_REQ_007."""
    base.add_stdhl({T1: [R1, R2]}, name="s.docx")
    assert stdhl_report(base, {T1: [R1]}).trends()["STDHL"] == "down"
    assert stdhl_report(base, {T1: [R1, R2]}, name="b.docx").trends()["STDHL"] == ""
    report = robot_report(base, R1)
    assert report.trends()["Robot"] == "up" and report.coverage(1)["Robot"] == "—"
    assert "Résultats" not in report.coverage()
    assert "td.up { background: var(--st-passed-bg); } td.down { background: var(--st-partial-bg); }" in report.html


def tile(value, expected=None, waiting=False):
    """Une tuile de l'accueil."""
    return {"value": value, "expected": expected, "waiting": waiting}


@pytest.mark.parametrize("before, after, expected", [
    (tile(1, 2), tile(2, 4), ""), (tile(1, 3), tile(1, 2), "up"), (tile(1, 200), tile(1, 201), "down"),
    (tile(5), tile(4), "down"), (tile(0, 0), tile(0, 1), "down"), (tile(0, waiting=True), tile(1, 2), "up"),
    (tile(1, 2), tile(0, waiting=True), "down"), (tile(0, waiting=True), tile(0, 2), ""), (None, tile(1), ""),
])
def test_the_trend_of_a_stage(before, after, expected):
    """Une couverture se compare par son taux exact ; une étape qui apparaît est une hausse, l'inverse une baisse.
    Exigence : NXV_VERIF_REQ_007."""
    assert FileCheck._trend(before, after) == expected


def test_the_spread_of_the_requirements(base):
    """La répartition par IADT, MOC et validation est donnée avant et après ; le MOC seulement quand il est utilisé.
    Exigence : NXV_VERIF_REQ_005."""
    row = requirement_row(R1, iadt="D")
    report = requirements_report(base, row)
    assert report.coverage(1)["Exigences par IADT"] == "T 4"
    assert sorted(report.coverage(2)["Exigences par IADT"].split(" · ")) == ["D 1", "T 1"]
    assert report.coverage(1)["Exigences par validation"] == "à qualifier 3 · qualifiée 1"
    assert "Exigences par MOC" in report.coverage()
    base.requirements.edit("tome1", "delete", R2)     # supprimée à la main, elle ne compte plus
    assert requirements_report(base, row).coverage(1)["Exigences par IADT"] == "T 3"
    base.config.update({"use_moc": False})
    assert "Exigences par MOC" not in requirements_report(base, row).coverage()


def test_a_first_requirements_file(chain):
    """Sur une base vide, la vérification d'un premier fichier d'exigences donne la couverture à venir.
    Exigences : NXV_VERIF_REQ_001, NXV_IMPORT_REQ_006."""
    report = requirements_report(chain, requirement_row(R1), tome="neuf")
    assert report.part(COVERAGE) and report.summary["blocking"] == 0
    assert "Importées dans le tome neuf (1)" in report.part("e.xlsx")
