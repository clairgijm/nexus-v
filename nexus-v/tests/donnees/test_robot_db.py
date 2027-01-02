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
    Exigence : NXV_IMPORT_REQ_090."""
    assert RobotDatabase.test_name(name) == test


def test_a_file_without_name_is_refused():
    """Un nom de fichier dont aucun test ne se déduit est refusé.
    Exigence : NXV_IMPORT_REQ_090."""
    with pytest.raises(ValueError, match="nom du test introuvable"):
        RobotDatabase.test_name(".robot")


def read(text, config=None):
    """Lit une fiche Robot écrite en texte."""
    return RobotDatabase.read(text.encode(), f"{T1}.robot", config)


def test_declared_requirements_are_read_in_the_settings_documentation():
    """Les exigences de la fiche sont celles de la balise de la documentation de *** Settings ***, sur ses lignes de
    suite, jusqu'à la balise suivante ; la documentation d'un test case n'est pas lue.
    Exigence : NXV_IMPORT_REQ_066."""
    text = (f"*** Settings ***\nDocumentation    @title: essai\n...    @requirements: {R1},\n...    {R2}\n"
            f"...    @author: {R3}\nLibrary    OperatingSystem\n*** Test Cases ***\nCas 1\n"
            f"    [Documentation]    @requirements: {R3}\n    Log    essai    requirements={R1},{R2}\n")
    data = read(text)
    assert data["declared"] == [R1, R2] and [r["requirements"] for r in data["rows"]] == [[R1], [R2]]


def test_coded_requirements_are_the_requirements_parameter():
    """Les exigences codées d'un test case sont celles de l'argument requirements= de ses appels, sur la ligne de
    l'appel ou une ligne de suite, séparées par des virgules, suivies d'autres arguments ; le test case d'une
    exigence est celui qui la code.
    Exigence : NXV_IMPORT_REQ_067."""
    text = (f"*** Settings ***\nDocumentation    @requirements: {R1} {R2} {R3}\n*** Test Cases ***\n"
            f"Cas 1\n    Activer    ${{forme}}    requirements={R1}, {R2}    timeout=30\n"
            f"Cas 2\n    Vérifier    ${{voie}}\n    ...    requirements={R3}    retries=3\n")
    data = read(text)
    assert {c["name"]: c["requirements"] for c in data["cases"]} == {"Cas 1": [R1, R2], "Cas 2": [R3]}
    assert [r["test_cases"] for r in data["rows"]] == ["1 (Cas 1)", "1 (Cas 1)", "2 (Cas 2)"]


@pytest.mark.parametrize("line", [f"    Log    essai    requirements = {R1}",
                                  f"    Log    essai requirements={R1}",
                                  f"    [Documentation]    requirements={R1}",
                                  f"    Log    essai\n... requirements={R1}"],
                         ids=["espaces autour de =", "un seul espace", "réglage", "suite sans séparateur"])
def test_only_the_robot_syntax_codes_a_requirement(line):
    """Comme pour Robot Framework : pas d'espace avant le signe =, deux espaces ou plus entre les arguments, un
    réglage [Nom] n'est pas un appel, « ... » est suivi d'un séparateur.
    Exigence : NXV_IMPORT_REQ_067."""
    text = f"*** Settings ***\nDocumentation    @requirements: {R1}\n*** Test Cases ***\nCas 1\n{line}\n"
    assert read(text)["cases"][0]["requirements"] == []


def test_variables_can_hold_other_variables():
    """Une variable est remplacée par son contenu, de proche en proche, sans casse ni espaces, dans la documentation
    comme dans le paramètre des exigences.
    Exigence : NXV_IMPORT_REQ_068."""
    content = robot_file({"Cas 1": "${toutes}"}, {"TOUTES": f"${{Une Seule}}  {R2}", "une_seule": R1})
    data = RobotDatabase.read(content, f"{T1}.robot")
    assert data["declared"] == [R1, R2] and cited(content) == {"Cas 1": [R1, R2]}


def test_declared_and_coded_requirements_are_compared():
    """Une exigence déclarée qu'aucun test case ne code, ou codée sans être déclarée, est un écart.
    Exigence : NXV_IMPORT_REQ_069."""
    data = RobotDatabase.read(robot_file({"Cas 1": f"{R1} {R3}"}, declared=f"{R1} {R2}"), f"{T1}.robot")
    assert data["gaps"] == {"not_coded": [R2], "not_declared": [R3]}
    issues = RobotDatabase.gap_issues(data)
    assert R2 in issues[0] and "codée par aucun test case" in issues[0] and R3 in issues[1]
    assert [r["requirements"] for r in data["rows"]] == [[R1], [R2]]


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


def test_a_sheet_without_tag_is_reported():
    """Une fiche sans balise des exigences dans la documentation de *** Settings *** est signalée.
    Exigence : NXV_ROBOT_REQ_004."""
    data = RobotDatabase.read(b"*** Test Cases ***\nCas 1\n    Log    essai\n", f"{T1}.robot")
    assert any("pas de balise" in i and "Settings" in i for i in data["issues"])


@pytest.mark.parametrize("content, message", [(b"", "vide"), (b"texte", "introuvable"),
                                              (b"*** Test Cases ***\n", "aucun test case")], ids=repr)
def test_an_unusable_file_is_refused(content, message):
    """Un fichier vide, sans section ou sans test case est refusé.
    Exigence : NXV_IMPORT_REQ_059."""
    with pytest.raises(ValueError, match=message):
        RobotDatabase.read(content, f"{T1}.robot")


def test_the_format_comes_from_the_configuration(chain):
    """La balise, le paramètre des exigences et la section cherchés sont ceux de la configuration.
    Exigences : NXV_CONF_REQ_011, NXV_IMPORT_REQ_066, NXV_IMPORT_REQ_067."""
    chain.config.update({"robot_requirements_tag": "@exigences:", "robot_test_cases_section": "*** Essais ***",
                         "robot_requirements_param": "exigences"})
    text = (f"*** Settings ***\nDocumentation    @exigences: {R1}\n*** Essais ***\nCas 1\n"
            f"    Log    essai    exigences={R1}    requirements={R2}\n")
    data = RobotDatabase.read(text.encode(), "a.robot", chain.config)
    assert data["rows"] == [{"requirements": [R1], "test_cases": "1 (Cas 1)"}]
    assert data["cases"][0]["requirements"] == [R1]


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
    Exigences : NXV_IMPORT_REQ_060, NXV_IMPORT_REQ_088."""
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


def test_a_gap_refuses_the_sheet_unless_its_option(chain):
    """Un écart entre exigences déclarées et codées refuse la fiche ; avec l'option « Ne pas bloquer sur un écart »,
    elle est importée et l'écart est listé dans ses anomalies.
    Exigences : NXV_IMPORT_REQ_069, NXV_CONF_REQ_012."""
    chain.add_requirements(R1, R2)
    content = robot_file({"Cas 1": R1}, declared=f"{R1} {R2}")
    chain.config.update({"robot_skip_gaps": False})
    with pytest.raises(ValueError, match=f"{R2}.*Ne pas bloquer sur un écart"):
        load(chain, content)
    assert chain.files.list() == []
    chain.config.update({"robot_skip_gaps": True})
    load(chain, content)
    found, = chain.robot.documents()
    assert [(r["requirements"], r["test_cases"]) for r in found["rows"]] == [([R1], "1 (Cas 1)"), ([R2], "")]
    assert any(R2 in i and "codée par aucun test case" in i for i in found["issues"])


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
