#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de stdhl_db.py : la lecture des STDHL des deux formats, leur import, les corrections à la main et la
relecture.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from chain import OTHER_PLATFORMS
from documents import STDHL_HEADERS, single_stdhl_file, stdhl_file, word

R1, R2, R3 = (f"SSS_COM_REQ_{k}" for k in range(1, 4))
T1, T2 = "SYS_COM_A_1", "SYS_COM_A_2"


def load(chain, content, name="stdhl.docx"):
    """Importe un STDHL."""
    return chain.stdhl.load_file(chain.files, chain.requirements, content, name, "tome1", ["A"], chain.config)


def rows(chain, with_deleted=False):
    """Les lignes de tous les STDHL : [(exigence, test)]."""
    return [(r["requirements"][0], r["test"]) for d in chain.stdhl.documents(with_deleted) for r in d["rows"]]


def issues(chain):
    """Les anomalies de tous les STDHL, en un texte."""
    return "\n".join(i for d in chain.stdhl.documents() for i in d["issues"])


# ---------------------------------------------------------------------------------------------------------- lecture

def test_format_1_links_each_table_to_its_test(chain):
    """Au format 1, les exigences d'un tableau vont au test dont le titre le précède ; le STDHL n'a pas de tome.
    Exigences : NXV_IMPORT_REQ_037, NXV_IMPORT_REQ_038."""
    chain.add_requirements(R1, R2)
    assert load(chain, stdhl_file({T1: [R1, f"{R1}, {R2}"], T2: [R2]}))["format"] == "par tome"
    assert rows(chain) == [(R1, T1), (R2, T1), (R2, T2)]
    assert chain.stdhl.documents()[0]["tome"] is None and issues(chain) == ""


def test_format_2_reads_the_test_cases(chain):
    """Au format 2, un test couvre les exigences de ses test cases, et ceux-ci sont gardés.
    Exigence : NXV_IMPORT_REQ_037."""
    chain.add_requirements(R1, R2)
    assert load(chain, single_stdhl_file({T1: ([R1, R2], {1: [R1], 2: [R2]})}))["format"] == "unique"
    assert rows(chain) == [(R1, T1), (R2, T1)]
    assert [c["test_case"] for c in chain.sql.query("SELECT test_case FROM fe_test_case ORDER BY id")] == \
        ["TEST CASE #1", "TEST CASE #2"]


@pytest.mark.parametrize("listed, cited", [([R1, R2], [R1]), ([R1], [R1, R2])])
def test_a_gap_between_a_test_and_its_cases(chain, listed, cited):
    """Un écart entre un test et ses test cases refuse le fichier, sauf avec l'option, où il reste signalé.
    Exigences : NXV_IMPORT_REQ_042, NXV_CONF_REQ_012, NXV_CONF_REQ_018."""
    chain.add_requirements(R1, R2)
    content = single_stdhl_file({T1: (listed, {1: cited})})
    chain.config.update({"stdhl2_skip_gaps": False})
    with pytest.raises(ValueError, match=f"test {T1} : {R2}"):
        load(chain, content)
    assert chain.files.list() == []
    chain.config.update({"stdhl2_skip_gaps": True})
    assert [g["requirement"] for g in chain.stdhl.analyse(content, "s.docx", chain.config)["gaps"]] == [R2]
    load(chain, content)
    assert [r for r, _ in rows(chain)] == cited


def test_a_table_before_any_test_is_reported(chain):
    """Un tableau sans test avant lui est gardé sans test, et signalé."""
    chain.add_requirements(R1)
    load(chain, word([STDHL_HEADERS, ("a", "b", R1)]))
    assert rows(chain) == [(R1, "")] and "sans fiche SYS_" in issues(chain)


def test_an_incomplete_table_is_reported(chain):
    """Un tableau sans toutes ses colonnes est laissé de côté et signalé."""
    chain.add_requirements(R1, R2)
    load(chain, word(T1, [STDHL_HEADERS, ("a", "b", R1)], [("Exigences associées",), (R2,)]))
    assert rows(chain) == [(R1, T1)] and "« Résultat attendu »" in issues(chain)


def test_a_document_without_test_is_refused(chain):
    """Un document sans tableau ni test est refusé.
    Exigence : NXV_IMPORT_REQ_059."""
    chain.add_requirements(R1)
    with pytest.raises(ValueError, match="aucun tableau STDHL"):
        load(chain, word("Texte"))


# ------------------------------------------------------------------------------------- exigences inconnues, plateforme

@pytest.mark.parametrize("option, number", [("stdhl_skip_unknown", "SSS_COM_REQ_9"), ("stdhl_skip_other_platform", R2)])
def test_a_requirement_out_of_reach_refuses_the_file(chain, option, number):
    """Une exigence inconnue ou d'une autre plateforme refuse le STDHL ; avec son option, elle est listée.
    Exigences : NXV_IMPORT_REQ_041, NXV_IMPORT_REQ_005, NXV_CONF_REQ_012, NXV_CONF_REQ_018."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, delegation=OTHER_PLATFORMS[0])
    content = stdhl_file({T1: [R1, number]})
    chain.config.update({option: False})
    with pytest.raises(ValueError, match=number):
        load(chain, content)
    assert chain.files.list() == []
    chain.config.update({option: True})
    load(chain, content)
    assert rows(chain) == [(R1, T1)] and number in issues(chain)


def test_the_system_platform_must_be_set(chain):
    """Sans plateforme de niveau système, le STDHL n'est pas importé.
    Exigence : NXV_IMPORT_REQ_039."""
    chain.add_requirements(R1)
    chain.config.reset("system_platform")
    with pytest.raises(ValueError, match="plateforme de niveau système non réglée"):
        load(chain, stdhl_file({T1: [R1]}))


def test_several_stdhl_add_their_tests(chain):
    """Une exigence citée par plusieurs STDHL est acceptée sans message, les tests s'additionnent.
    Exigence : NXV_IMPORT_REQ_040."""
    chain.add_requirements(R1)
    load(chain, stdhl_file({T1: [R1]}), "un.docx")
    load(chain, stdhl_file({T2: [R1]}), "deux.docx")
    assert rows(chain) == [(R1, T1), (R1, T2)] and issues(chain) == ""


def test_the_same_name_replaces_the_document(chain):
    """Un STDHL de même nom remplace l'ancien ; refusé, il laisse l'ancien.
    Exigence : NXV_IMPORT_REQ_060."""
    chain.add_requirements(R1)
    load(chain, stdhl_file({T1: [R1]}))
    with pytest.raises(ValueError):
        load(chain, word("Texte"))
    assert rows(chain) == [(R1, T1)]
    load(chain, stdhl_file({T2: [R1]}))
    assert rows(chain) == [(R1, T2)] and len(chain.files.list("stdhl")) == 1


def test_a_deleted_requirement_is_unknown(chain):
    """Une exigence supprimée à la main est inconnue pour un nouvel import.
    Exigence : NXV_EXIG_REQ_010."""
    chain.add_requirements(R1, R2)
    chain.requirements.edit("tome1", "delete", R2)
    chain.config.update({"stdhl_skip_unknown": False})
    with pytest.raises(ValueError, match=R2):
        load(chain, stdhl_file({T1: [R1, R2]}))


# ------------------------------------------------------------------------------------------------ corrections à la main

def loaded(chain):
    """Un STDHL importé où le test 1 couvre R1 ; renvoie son numéro."""
    chain.add_requirements(R1, R2)
    chain.add_requirements(R3, delegation=OTHER_PLATFORMS[0])
    return load(chain, stdhl_file({T1: [R1]}))["file_id"]


def test_a_line_cannot_be_added_but_is_removed_and_restored(chain):
    """Une ligne ne s'ajoute pas à la main dans un STDHL ; une ligne se supprime, gardée barrée, et se rétablit ; une
    ligne issue d'une correction aussi.
    Exigences : NXV_GEN_REQ_045, NXV_GEN_REQ_037, NXV_GEN_REQ_051."""
    file_id = loaded(chain)
    edit = lambda *args, **more: chain.stdhl.edit(file_id, *args, config=chain.config, **more)
    with pytest.raises(ValueError, match="ne s'ajoute pas à la main"):
        edit("add", R2, T2)
    edit("update", R1, T1, R2, T2)
    edit("delete", R2, T2)
    assert rows(chain) == [] and rows(chain, with_deleted=True) == [(R1, T1), (R2, T2)]
    edit("restore", R1, T1)
    assert rows(chain) == [(R1, T1)]


def test_changing_a_line_keeps_the_old_one_crossed_out(chain):
    """Une ligne du document modifiée reste barrée à côté de la nouvelle.
    Exigence : NXV_GEN_REQ_037."""
    file_id = loaded(chain)
    chain.stdhl.edit(file_id, "update", R1, T1, R1, T2, chain.config)
    assert rows(chain) == [(R1, T2)] and len(rows(chain, with_deleted=True)) == 2
    assert chain.stdhl.edit(file_id, "update", R1, T2, R1, T2, chain.config) == {"updated": False}


@pytest.mark.parametrize("number, test, message", [
    ("SSS_COM_REQ_9", T2, "inconnue"), (R3, T2, "déléguée à PLT1"), (R1, T1, "déjà dans ce STDHL")])
def test_a_wrong_line_is_refused(chain, number, test, message):
    """Une ligne corrigée cite une exigence connue, de la plateforme de niveau système, une seule fois.
    Exigence : NXV_GEN_REQ_037."""
    file_id = loaded(chain)
    chain.stdhl.edit(file_id, "update", R1, T1, R1, T2, config=chain.config)   # R1 / T1 barrée, R1 / T2 en plus
    chain.stdhl.edit(file_id, "restore", R1, T1, config=chain.config)
    with pytest.raises(ValueError, match=message):
        chain.stdhl.edit(file_id, "update", R1, T2, number, test, config=chain.config)
    with pytest.raises(ValueError, match="STDHL inconnu"):
        chain.stdhl.edit(999, "delete", R2, T2, config=chain.config)
    assert rows(chain) == [(R1, T1), (R1, T2)]


def test_a_refused_change_keeps_the_line(chain):
    """Une modification refusée laisse la ligne d'origine.
    Exigence : NXV_CONC_REQ_013."""
    file_id = loaded(chain)
    with pytest.raises(ValueError):
        chain.stdhl.edit(file_id, "update", R1, T1, R3, T1, chain.config)
    assert rows(chain) == [(R1, T1)]


# ------------------------------------------------------------------------------------------------------- relecture

def test_corrections_stay_when_the_file_is_read_again(chain):
    """La relecture du document garde les lignes corrigées et les lignes supprimées.
    Exigences : NXV_IMPORT_REQ_012, NXV_GEN_REQ_037."""
    file_id = loaded(chain)
    chain.stdhl.edit(file_id, "update", R1, T1, R2, T2, config=chain.config)
    assert chain.stdhl.read_missing(chain.files, chain.config, again=True) == ["stdhl.docx"]
    assert rows(chain) == [(R2, T2)] and len(rows(chain, with_deleted=True)) == 2


def test_corrections_stay_when_the_requirements_change(chain):
    """Les exigences réécrites, les corrections mises de côté sont remises.
    Exigences : NXV_IMPORT_REQ_012, NXV_GEN_REQ_037."""
    file_id = loaded(chain)
    chain.stdhl.edit(file_id, "update", R1, T1, R2, T2, config=chain.config)
    marks = chain.stdhl.marks()
    chain.add_requirements(R1, R2)
    chain.stdhl.read_missing(chain.files, chain.config, again=True)
    chain.stdhl.restore_marks(marks)
    assert rows(chain) == [(R2, T2)] and len(rows(chain, with_deleted=True)) == 2


def test_a_vanished_requirement_is_listed(chain):
    """Une exigence qui a quitté la base est listée dans les anomalies ; le STDHL reste.
    Exigence : NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, stdhl_file({T1: [R1, R2]}))
    chain.requirements.remove_tome("tome2")
    chain.stdhl.read_missing(chain.files, chain.config, again=True)
    assert rows(chain) == [(R1, T1)] and R2 in issues(chain)


@pytest.mark.parametrize("skip", [True, False])
def test_a_requirement_moved_to_another_platform_is_listed(chain, skip):
    """Une exigence passée à une autre plateforme est retirée et listée à la relecture, que l'option soit cochée ou non.
    Exigence : NXV_IMPORT_REQ_064."""
    chain.add_requirements(R1, R2)
    load(chain, stdhl_file({T1: [R1, R2]}))
    chain.config.update({"stdhl_skip_other_platform": skip})
    chain.add_requirements(R2, delegation=OTHER_PLATFORMS[0])
    chain.stdhl.read_missing(chain.files, chain.config, again=True)
    assert rows(chain) == [(R1, T1)] and R2 in issues(chain)


def test_a_deleted_requirement_is_listed(chain):
    """Une exigence supprimée à la main n'est plus connue : sa ligne est ignorée et listée à la relecture.
    Exigences : NXV_IMPORT_REQ_064, NXV_EXIG_REQ_010."""
    chain.add_requirements(R1, R2)
    load(chain, stdhl_file({T1: [R1, R2]}))
    chain.requirements.edit("tome1", "delete", R2)
    chain.stdhl.read_missing(chain.files, chain.config, again=True)
    assert rows(chain) == [(R1, T1)] and R2 in issues(chain)
