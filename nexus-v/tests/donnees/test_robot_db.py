#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de robot_db.py : la lecture des fiches Robot, leur import et leur relecture.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from chain import OTHER_PLATFORMS, SYSTEM
from documents import robot_file
from donnees.robot_db import RobotDatabase

R1, R2, R3 = (f"SSS_COM_REQ_{k}" for k in range(1, 4))
T1 = "SYS_COM_A_1"


def load(chain, content, name=f"{T1}.robot"):
    """Importe une fiche Robot."""
    return chain.robot.load_file(chain.files, chain.requirements, content, name, None, ["A"], chain.config)


def cited(content):
    """Les exigences de chaque test case d'une fiche."""
    return {c["name"]: c["requirements"] for c in RobotDatabase.read(content, f"{T1}.robot")["cases"]}


# ---------------------------------------------------------------------------------------------------------- lecture

@pytest.mark.parametrize("name, test", [(f"{T1}.robot", T1), (f"2026-12-20_{T1}.ROBOT", T1),
                                        (f"C:\\essais\\2026-12-20-{T1}.robot", T1), ("2026_essai.robot", "2026_essai")])
def test_the_test_is_named_after_the_file(name, test):
    """Le test est le nom du fichier, sans dossier, extension ni date en tête.
    Exigence : NXV_IMPORT_REQ_043."""
    assert RobotDatabase.test_name(name) == test


def test_a_file_without_name_is_refused():
    """Un nom de fichier dont aucun test ne se déduit est refusé.
    Exigence : NXV_IMPORT_REQ_043."""
    with pytest.raises(ValueError, match="nom du test introuvable"):
        RobotDatabase.test_name(".robot")


def test_requirements_are_read_after_the_tag():
    """Les exigences sont lues en clair après la balise, jusqu'à la balise suivante.
    Exigence : NXV_IMPORT_REQ_044."""
    content = robot_file({"Cas 1": f"{R1}, {R2}", "Cas 2": f"{R2} @auteur: {R3}"})
    assert cited(content) == {"Cas 1": [R1, R2], "Cas 2": [R2]}


def test_variables_can_hold_other_variables():
    """Une variable est remplacée par son contenu, de proche en proche, sans casse ni espaces.
    Exigence : NXV_IMPORT_REQ_044."""
    content = robot_file({"Cas 1": "${toutes}"}, {"TOUTES": f"${{Une Seule}}  {R2}", "une_seule": R1})
    assert cited(content) == {"Cas 1": [R1, R2]}


def test_documentation_can_continue_on_the_next_line():
    """La liste des exigences continue sur une ligne « ... ».
    Exigence : NXV_IMPORT_REQ_044."""
    text = f"*** Test Cases ***\nCas 1\n    [Documentation]  Essai\n    ...    @requirements: {R1}\n"
    assert cited(text.encode()) == {"Cas 1": [R1]}


@pytest.mark.parametrize("cited_text, variables, issue", [
    ("${absente}", {}, "variable non définie : ${absente}"),
    ("${a}", {"a": "${b}", "b": "${a}"}, "se cite"),
    (f"{R1} bruit", {}, "ni exigence ni variable"),
    ("", {}, "aucune exigence"),
])
def test_a_wrong_list_is_reported(cited_text, variables, issue):
    """Une variable absente ou qui se cite, un mot étranger ou une liste vide sont des anomalies, pas un refus.
    Exigence : NXV_ROBOT_REQ_004."""
    data = RobotDatabase.read(robot_file({"Cas 1": cited_text}, variables), f"{T1}.robot")
    assert any(issue in i for i in data["issues"])


def test_a_case_without_tag_is_reported():
    """Un test case sans balise d'exigences est signalé.
    Exigence : NXV_ROBOT_REQ_004."""
    data = RobotDatabase.read(b"*** Test Cases ***\nCas 1\n    Log    essai\n", f"{T1}.robot")
    assert any("pas de balise" in i and "Cas 1" in i for i in data["issues"])


@pytest.mark.parametrize("content, message", [(b"", "vide"), (b"texte", "introuvable"),
                                              (b"*** Test Cases ***\n", "aucun test case")], ids=repr)
def test_an_unusable_file_is_refused(content, message):
    """Un fichier vide, sans section ou sans test case est refusé.
    Exigence : NXV_IMPORT_REQ_059."""
    with pytest.raises(ValueError, match=message):
        RobotDatabase.read(content, f"{T1}.robot")


def test_the_format_comes_from_the_configuration(chain):
    """La balise et la section cherchées sont celles de la configuration.
    Exigence : NXV_CONF_REQ_011."""
    chain.config.update({"robot_requirements_tag": "@exigences:", "robot_test_cases_section": "*** Essais ***"})
    text = f"*** Essais ***\nCas 1\n    [Documentation]    @exigences: {R1}\n"
    assert RobotDatabase.read(text.encode(), "a.robot", chain.config)["rows"][0]["requirements"] == [R1]


# ----------------------------------------------------------------------------------------------------------- import

def test_a_sheet_belongs_to_the_system_platform(chain):
    """La fiche est enregistrée comme un test de la plateforme de niveau système, avec ses test cases.
    Exigences : NXV_IMPORT_REQ_043, NXV_ROBOT_REQ_002, NXV_ROBOT_REQ_003."""
    chain.add_requirements(R1, R2)
    load(chain, robot_file({"Cas 1": f"{R1}", "Cas 2": f"{R1} {R2}"}))
    found, = chain.robot.documents()
    assert (found["test"], found["platform"], found["cases"], found["issues"]) == (T1, SYSTEM, "2 test cases", [])
    assert [(r["requirements"], r["test_cases"]) for r in found["rows"]] == \
        [([R1], "1 (Cas 1), 2 (Cas 2)"), ([R2], "2 (Cas 2)")]


def test_a_sheet_replaces_the_one_of_the_same_test(chain):
    """Une fiche remplace celle du même test, même d'un autre nom de fichier.
    Exigence : NXV_IMPORT_REQ_045."""
    chain.add_requirements(R1, R2)
    load(chain, robot_file({"Cas 1": R1}), f"2026-12-19_{T1}.robot")
    load(chain, robot_file({"Cas 1": R1}), "SYS_COM_A_2.robot")
    load(chain, robot_file({"Cas 1": R2}), f"2026-12-20_{T1}.robot")
    assert sorted((d["test"], d["rows"][0]["requirements"][0]) for d in chain.robot.documents()) == \
        [(T1, R2), ("SYS_COM_A_2", R1)]


@pytest.mark.parametrize("option, number", [("robot_skip_unknown", "SSS_COM_REQ_9"), ("robot_skip_other_platform", R2)])
def test_a_requirement_out_of_reach(chain, option, number):
    """Une exigence inconnue ou d'une autre plateforme refuse la fiche, sauf avec son option, où elle est listée.
    Exigences : NXV_IMPORT_REQ_046, NXV_IMPORT_REQ_005, NXV_CONF_REQ_012, NXV_CONF_REQ_018."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation=OTHER_PLATFORMS[0])
    content = robot_file({"Cas 1": f"{R1} {number}"})
    chain.config.update({option: False})
    with pytest.raises(ValueError, match=number):
        load(chain, content)
    assert chain.files.list() == []
    chain.config.update({option: True})
    load(chain, content)
    found, = chain.robot.documents()
    assert [r["requirements"] for r in found["rows"]] == [[R1]] and number in "\n".join(found["issues"])


def test_a_sheet_waits_for_requirements_and_platform(chain):
    """Sans exigence ou sans plateforme de niveau système, la fiche n'est pas importée.
    Exigences : NXV_IMPORT_REQ_006, NXV_IMPORT_REQ_039."""
    with pytest.raises(ValueError, match="importer d'abord"):
        load(chain, robot_file({"Cas 1": R1}))
    chain.add_requirements(R1)
    chain.config.reset("system_platform")
    with pytest.raises(ValueError, match="niveau système non réglée"):
        load(chain, robot_file({"Cas 1": R1}))


def test_a_deleted_requirement_is_unknown(chain):
    """Une exigence supprimée à la main est inconnue pour un nouvel import.
    Exigence : NXV_EXIG_REQ_010."""
    chain.add_requirements(R1, R2)
    chain.requirements.edit("tome1", "delete", R2)
    chain.config.update({"robot_skip_unknown": False})
    with pytest.raises(ValueError, match=R2):
        load(chain, robot_file({"Cas 1": f"{R1} {R2}"}))


@pytest.mark.parametrize("change", ["partie", "supprimée", "autre plateforme"])
def test_a_vanished_requirement_is_listed(chain, change):
    """Une exigence qui a quitté la base, supprimée à la main ou passée ailleurs est listée à la relecture.
    Exigences : NXV_IMPORT_REQ_012, NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, robot_file({"Cas 1": f"{R1} {R2}"}))
    if change == "partie":
        chain.requirements.remove_tome("tome2")
    elif change == "supprimée":
        chain.requirements.edit("tome2", "delete", R2)
    else:
        chain.add_requirements(R2, tome="tome2", delegation=OTHER_PLATFORMS[0])
    assert chain.robot.read_missing(chain.files, chain.config, again=True) == [f"{T1}.robot"]
    found, = chain.robot.documents()
    assert [r["requirements"] for r in found["rows"]] == [[R1]] and R2 in "\n".join(found["issues"])
