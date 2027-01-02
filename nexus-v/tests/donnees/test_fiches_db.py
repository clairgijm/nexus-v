#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de fiches_db.py : la lecture des fichiers de résultats XML, leur import, les résultats changés à la
main et la relecture.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from chain import OTHER_PLATFORMS, SYSTEM
from documents import results_file, single_stdhl_file
from donnees.fiches_db import FichesDatabase

R1, R2, R3 = (f"SSS_COM_REQ_{k}" for k in range(1, 4))
T1, T2 = "SYS_COM_A_1", "SYS_COM_A_2"
OTHER = OTHER_PLATFORMS[0]


def load(chain, content, name="resultats.xml", platform=SYSTEM):
    """Importe un fichier de résultats."""
    return chain.fiches.load_file(chain.files, chain.requirements, content, name, None, ["A"], chain.config,
                                  platform=platform)


def results(chain):
    """Les résultats enregistrés : {(test, test case): résultat}."""
    return {(r["test"], r["test_case"]): r["result"] for d in chain.fiches.documents() for r in d["rows"]}


# ---------------------------------------------------------------------------------------------------------- lecture

@pytest.mark.parametrize("steps, expected", [
    (["PASSED", "PASSED"], "PASSED"), (["PASSED", "FAILED"], "FAILED"), (["passed"], "PASSED"), ([], "NOT_RUN"),
    (["NOT RUN"], "NOT_RUN"), (["SKIPPED"], "NOT_RUN"),
])
def test_the_result_of_a_test_case(steps, expected):
    """FAILED dès qu'une étape échoue, PASSED si les étapes exécutées passent, sinon NOT RUN, valeur inconnue comprise.
    Exigences : NXV_IMPORT_REQ_047, NXV_IMPORT_REQ_051."""
    assert FichesDatabase.read_xml(results_file((T1, "cas 1", [R1], steps)))["rows"] == \
        [{"test": T1, "test_case": "cas 1", "requirements": [R1], "result": expected}]


def test_requirements_come_from_the_test_the_case_and_its_steps():
    """Les exigences du test, du test case et de ses étapes comptent, quels que soient la casse et l'espace de noms.
    Exigence : NXV_IMPORT_REQ_047."""
    prop = lambda name, value: f'<properties><Property name="{name}">{value}</Property></properties>'
    content = (f'<c:a xmlns:c="urn:x"><c:testsuite>{prop("title", T1)}{prop("VerifiedRequirements", R1)}<c:TestCase>'
               f'{prop("Title", "cas 1")}{prop("verifiedrequirements", R2)}<c:TestStep>'
               f'{prop("VerifiedRequirements", f"{R3}, {R1}")}</c:TestStep></c:TestCase></c:testsuite></c:a>')
    row, = FichesDatabase.read_xml(content.encode())["rows"]
    assert row["test"] == T1 and sorted(row["requirements"]) == [R1, R2, R3]


@pytest.mark.parametrize("content, message", [(b"", "fichier vide"), (b"<a>", "XML mal"), (b"<a/>", "aucun num")], ids=repr)
def test_an_unusable_file_is_refused(content, message):
    """Un fichier vide, mal formé ou sans exigence est refusé.
    Exigence : NXV_IMPORT_REQ_059."""
    with pytest.raises(ValueError, match=message):
        FichesDatabase.readable(content)


def test_the_names_of_the_tags_come_from_the_configuration(chain):
    """Les balises et les propriétés cherchées sont celles de la configuration.
    Exigence : NXV_CONF_REQ_011."""
    chain.config.update({"test_tag": "Suite", "result_property": "Verdict"})
    content = results_file((T1, "cas 1", [R1], ["FAILED"]))
    content = content.replace(b"TestSuite", b"Suite").replace(b"RunResult", b"Verdict")
    assert FichesDatabase.read_xml(content, chain.config)["rows"][0]["result"] == "FAILED"


# ----------------------------------------------------------------------------------------------------------- import

def test_results_are_stored_by_test_case(chain):
    """Chaque test case garde son résultat et ses exigences, sous sa plateforme ; le fichier n'a pas de tome.
    Exigences : NXV_IMPORT_REQ_047, NXV_RESULT_REQ_002."""
    chain.add_requirements(R1, R2)
    load(chain, results_file((T1, "cas 1", [R1, R2], ["PASSED"]), (T1, "cas 2", [R1], ["FAILED"])))
    found, = chain.fiches.documents()
    assert (found["platform"], found["tome"], found["ids"]) == (SYSTEM, None, [R1, R2])
    assert found["tests"] == [{"test": T1, "result": "FAILED", "cases": [
        {"test_case": "cas 1", "result": "PASSED", "requirements": [R1, R2]},
        {"test_case": "cas 2", "result": "FAILED", "requirements": [R1]}]}]


def test_the_platform_is_mandatory(chain):
    """La plateforme d'où vient le fichier est demandée, et doit exister.
    Exigences : NXV_IMPORT_REQ_047, NXV_IMPORT_REQ_091."""
    chain.add_requirements(R1)
    content = results_file((T1, "cas 1", [R1], ["PASSED"]))
    for platform, message in (("", "indiquer la plateforme"), ("INCONNUE", "absente de la configuration")):
        with pytest.raises(ValueError, match=message):
            load(chain, content, platform=platform)
    assert chain.files.list() == []


def test_an_unknown_number_depends_on_the_platform(chain):
    """Un ID inconnu refuse le fichier de la plateforme de niveau système ; ailleurs il est ignoré et rendu.
    Exigences : NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_062."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation=OTHER)
    with pytest.raises(ValueError, match="SSS_COM_REQ_9"):
        load(chain, results_file((T1, "cas 1", [R1, "SSS_COM_REQ_9"], ["PASSED"])))
    assert chain.files.list() == []
    loaded = load(chain, results_file((T1, "cas 1", [R2, "SSS_COM_REQ_9"], ["PASSED"])), platform=OTHER)
    assert loaded["unknown"] == ["SSS_COM_REQ_9"] and chain.fiches.documents()[0]["ids"] == [R2]


@pytest.mark.parametrize("platform", [SYSTEM, OTHER])
def test_a_requirement_of_another_platform(chain, platform):
    """Une exigence non déléguée à la plateforme du fichier le refuse, sauf avec l'option, où elle est ignorée.
    Exigences : NXV_IMPORT_REQ_049, NXV_CONF_REQ_012, NXV_CONF_REQ_018."""
    chain.add_requirements(R1, delegation=platform)
    chain.add_requirements(R2, delegation=OTHER_PLATFORMS[1])
    content = results_file((T1, "cas 1", [R1, R2], ["PASSED"]))
    chain.config.update({"skip_non_delegated_req": False})
    with pytest.raises(ValueError, match=f"autre plateforme que {platform} : {R2}"):
        load(chain, content, platform=platform)
    chain.config.update({"skip_non_delegated_req": True})
    assert load(chain, content, platform=platform)["delegated"] == [R2]
    assert chain.fiches.documents()[0]["ids"] == [R1]


def test_tests_nobody_asked_for_are_loaded_and_reported(chain):
    """Un test ou un test case hors STDHL est importé ; il n'est signalé que pour la plateforme de niveau système.
    Exigence : NXV_IMPORT_REQ_050."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation=OTHER)
    chain.stdhl.load_file(chain.files, chain.requirements, single_stdhl_file({T1: ([R1], {1: [R1]})}), "s.docx", None,
                          ["A"], chain.config)
    loaded = load(chain, results_file((T1, "TEST CASE #1", [R1], ["PASSED"]), (T1, "TEST CASE #2", [R1], ["PASSED"]),
                                      (T2, "cas 1", [R1], ["PASSED"])))
    assert loaded["unasked_tests"] == [T2] and loaded["unasked_cases"] == [f"{T1} / TEST CASE #2"]
    assert len(results(chain)) == 3
    other = load(chain, results_file((T2, "cas 1", [R2], ["PASSED"])), "autre.xml", OTHER)
    assert other["unasked_tests"] == [] and len(chain.fiches.documents()) == 2


def test_the_same_test_in_two_files_stays_twice(chain):
    """Un test présent dans deux fichiers est donné pour chacun, avec son résultat.
    Exigence : NXV_IMPORT_REQ_088."""
    chain.add_requirements(R1)
    load(chain, results_file((T1, "cas 1", [R1], ["PASSED"])), "un.xml")
    load(chain, results_file((T1, "cas 1", [R1], ["FAILED"])), "deux.xml")
    assert [(d["name"], d["tests"][0]["result"]) for d in chain.fiches.documents()] == \
        [("un.xml", "PASSED"), ("deux.xml", "FAILED")]


def test_a_deleted_requirement_is_unknown(chain):
    """Une exigence supprimée à la main est inconnue pour un nouvel import : le fichier est refusé.
    Exigence : NXV_EXIG_REQ_010."""
    chain.add_requirements(R1, R2)
    chain.requirements.edit("tome1", "delete", R2)
    with pytest.raises(ValueError, match=R2):
        load(chain, results_file((T1, "cas 1", [R1, R2], ["PASSED"])))


def test_a_restored_requirement_finds_its_results_again(chain):
    """Supprimée puis rétablie, une exigence garde ses résultats, celui changé à la main compris.
    Exigences : NXV_GEN_REQ_037, NXV_GEN_REQ_046."""
    chain.add_requirements(R1)
    file_id = load(chain, results_file((T1, "cas 1", [R1], ["FAILED"])))["file_id"]
    chain.fiches.set_result(file_id, T1, "cas 1", "PASSED")
    for action in ("delete", "restore"):
        chain.requirements.edit("tome1", action, R1)
        chain.fiches.read_missing(chain.files, chain.config, again=True)
    assert results(chain) == {(T1, "cas 1"): "PASSED"}


# ------------------------------------------------------------------------------------------------- résultat d'un test

@pytest.mark.parametrize("cases, expected", [
    (["PASSED", "FAILED", "NOT_RUN"], "FAILED"), (["PASSED", "PASSED"], "PASSED"), (["NOT_RUN"], "NOT_RUN"),
    (["PASSED", "NOT_RUN"], "PARTIAL"),
])
def test_the_result_of_a_test(cases, expected):
    """FAILED dès un échec, NOT RUN si rien n'est exécuté, PARTIALLY PASSED si une partie l'est, PASSED sinon.
    Exigence : NXV_RESULT_REQ_003."""
    assert FichesDatabase.test_result(cases).startswith(expected)


def test_a_result_can_be_changed_by_hand(chain):
    """Le résultat d'un test case change pour toutes ses exigences, et le résultat du test suit.
    Exigence : NXV_RESULT_REQ_004."""
    chain.add_requirements(R1, R2)
    file_id = load(chain, results_file((T1, "cas 1", [R1, R2], ["FAILED"])))["file_id"]
    assert chain.fiches.set_result(file_id, T1, "cas 1", "PASSED") == ["FAILED"]
    found, = chain.fiches.documents()[0]["tests"]
    assert found["result"] == "PASSED" and found["cases"][0]["requirements"] == [R1, R2]
    with pytest.raises(ValueError, match="résultat inconnu"):
        chain.fiches.set_result(file_id, T1, "cas 1", "AUTRE")
    with pytest.raises(ValueError, match="introuvable"):
        chain.fiches.set_result(file_id, T1, "cas 9", "PASSED")


# ------------------------------------------------------------------------------------------------------- relecture

def test_a_changed_result_stays_until_the_next_import(chain):
    """Le résultat changé à la main reste à la relecture ; un nouvel import rend celui du fichier.
    Exigences : NXV_GEN_REQ_046, NXV_IMPORT_REQ_012."""
    chain.add_requirements(R1)
    content = results_file((T1, "cas 1", [R1], ["FAILED"]))
    chain.fiches.set_result(load(chain, content)["file_id"], T1, "cas 1", "PASSED")
    assert chain.fiches.read_missing(chain.files, chain.config, again=True) == ["resultats.xml"]
    assert results(chain) == {(T1, "cas 1"): "PASSED"}
    load(chain, content)
    assert results(chain) == {(T1, "cas 1"): "FAILED"}


def test_a_changed_result_stays_when_the_requirements_change(chain):
    """Les exigences d'un tome réécrites par un import, un résultat changé à la main reste.
    Exigences : NXV_GEN_REQ_046, NXV_IMPORT_REQ_012."""
    chain.add_requirements(R1)
    file_id = load(chain, results_file((T1, "cas 1", [R1], ["FAILED"])))["file_id"]
    chain.fiches.set_result(file_id, T1, "cas 1", "PASSED")
    marks = chain.fiches.marks()
    chain.add_requirements(R1, title="Changé")
    chain.fiches.read_missing(chain.files, chain.config, again=True)
    chain.fiches.restore_marks(marks)
    assert results(chain) == {(T1, "cas 1"): "PASSED"}


def test_a_vanished_requirement_leaves_the_file_loaded(chain):
    """Une exigence qui a quitté la base est ignorée à la relecture ; le fichier reste importé.
    Exigence : NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, results_file((T1, "cas 1", [R1, R2], ["PASSED"])))
    chain.requirements.remove_tome("tome2")
    chain.fiches.read_missing(chain.files, chain.config, again=True)
    assert chain.fiches.documents()[0]["ids"] == [R1]


def test_a_vanished_requirement_is_listed(chain):
    """Une exigence qui a quitté la base est listée dans les anomalies du fichier.
    Exigence : NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, results_file((T1, "cas 1", [R1, R2], ["PASSED"])))
    chain.requirements.remove_tome("tome2")
    chain.fiches.read_missing(chain.files, chain.config, again=True)
    assert R2 in "\n".join(chain.fiches.documents()[0].get("issues", []))


def test_a_requirement_moved_to_another_platform_is_listed(chain):
    """Une exigence passée à une autre plateforme que celle du fichier est retirée à la relecture et listée dans ses
    anomalies ; le fichier reste importé.
    Exigence : NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1, R2)
    load(chain, results_file((T1, "cas 1", [R1, R2], ["PASSED"])))
    assert chain.fiches.documents()[0]["issues"] == []
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation=OTHER_PLATFORMS[0])
    chain.fiches.read_missing(chain.files, chain.config, again=True)
    document, = chain.fiches.documents()
    assert document["ids"] == [R1] and document["issues"] == [
        f"1 exigence déléguée à une autre plateforme que {SYSTEM}, non importée : {R2}"]


def test_the_requirements_ignored_at_import_are_listed(chain):
    """Une exigence inconnue ignorée à l'import (fichier d'une autre plateforme) est listée dans les anomalies.
    Exigence : NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1, delegation=OTHER_PLATFORMS[0])
    load(chain, results_file((T1, "cas 1", [R1, R2], ["PASSED"])), platform=OTHER_PLATFORMS[0])
    assert chain.fiches.documents()[0]["issues"] == [f"1 exigence absente de la base, non importée : {R2}"]
