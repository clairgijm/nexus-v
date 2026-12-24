#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de faits_db.py : les faits techniques et leurs associations aux exigences.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from documents import fait_row, faits_file, requirement_row, requirements_file

R1, R2 = "SSS_COM_REQ_1", "SSS_COM_REQ_2"


def test_facts_are_listed_with_their_requirements(chain):
    """Les faits viennent par numéro, avec leurs exigences ; plusieurs faits par exigence et l'inverse.
    Exigences : NXV_FT_REQ_003, NXV_FT_REQ_004."""
    chain.add_requirements(R1, R2)
    second, first = chain.faits.edit("add", number="FT-2"), chain.faits.edit("add", number="FT-1", title="Panne")
    chain.faits.assign(R1, [first, second, first])
    chain.faits.assign(R2, [first])
    found = chain.faits.to_dict()
    assert [(f["number"], f["title"], f["requirements"]) for f in found["faits"]] == \
        [("FT-1", "Panne", [R1, R2]), ("FT-2", "", [R1])]
    assert sorted(found["by_requirement"][R1]) == sorted([first, second])


@pytest.mark.parametrize("number, message", [("", "obligatoire"), ("  ", "obligatoire"), ("ete-1", "existe déjà")])
def test_a_number_is_mandatory_and_unique(chain, number, message):
    """Le numéro est obligatoire et unique, casse et accents ignorés, à l'ajout comme à la modification.
    Exigence : NXV_FT_REQ_002."""
    chain.faits.edit("add", number="ÉTÉ-1")
    other = chain.faits.edit("add", number="FT-2")
    with pytest.raises(ValueError, match=message):
        chain.faits.edit("add", number=number)
    with pytest.raises(ValueError, match=message):
        chain.faits.edit("update", other, number)
    assert len(chain.faits.to_dict()["faits"]) == 2


def test_a_fact_can_be_changed_and_removed(chain):
    """Modifier garde les associations, supprimer les retire.
    Exigence : NXV_FT_REQ_003."""
    chain.add_requirements(R1)
    fact = chain.faits.edit("add", number="ft-1")
    chain.faits.assign(R1, [fact])
    chain.faits.edit("update", fact, "FT-1", "Corrigé")
    assert chain.faits.to_dict()["faits"] == \
        [{"id": fact, "number": "FT-1", "title": "Corrigé", "file_id": None, "file": "", "requirements": [R1]}]
    chain.faits.edit("delete", fact)
    assert chain.faits.to_dict() == {"faits": [], "by_requirement": {}}
    assert chain.requirements.requirements()[0]["facts"] == 0
    with pytest.raises(ValueError, match="introuvable"):
        chain.faits.edit("delete", fact)


def test_a_fact_is_linked_by_its_number(chain):
    """Un fait s'associe et se retire par son numéro, casse ignorée ; l'associer deux fois ne change rien.
    Exigence : NXV_FT_REQ_004."""
    chain.add_requirements(R1)
    chain.faits.edit("add", number="FT-1")
    for _ in range(2):
        chain.faits.link(R1, "ft-1", "add")
    assert chain.requirements.requirements()[0]["facts"] == 1
    chain.faits.link(R1, "FT-1", "remove")
    assert chain.requirements.requirements()[0]["facts"] == 0


def test_an_unknown_fact_or_requirement_is_refused(chain):
    """Une association vers un fait ou une exigence inconnus est refusée, les associations restent.
    Exigences : NXV_FT_REQ_004, NXV_CONC_REQ_017."""
    chain.add_requirements(R1)
    fact = chain.faits.edit("add", number="FT-1")
    chain.faits.assign(R1, [fact])
    for number, facts, message in ((R2, [fact], "exigence inconnue"), (R1, [999], "inconnu : 999"),
                                   (R1, ["x"], "liste d'id")):
        with pytest.raises(ValueError, match=message):
            chain.faits.assign(number, facts)
    with pytest.raises(ValueError, match="inconnu"):
        chain.faits.link(R1, "FT-9", "add")
    assert chain.faits.to_dict()["by_requirement"] == {R1: [fact]}


def test_removing_the_last_fact_gives_back_the_validation(chain):
    """La validation enregistrée ne change pas avec un fait technique.
    Exigence : NXV_FT_REQ_006."""
    chain.add_requirements(R1)
    fact = chain.faits.edit("add", number="FT-1")
    chain.faits.assign(R1, [fact])
    assert (chain.requirements.requirements()[0]["validation"], chain.row(R1)["validation"]) == \
        ("to_qualify", "out_of_scope")
    chain.faits.assign(R1, [])
    assert chain.row(R1)["validation"] == "to_qualify"


def test_a_requirement_that_leaves_loses_its_facts(chain):
    """Une exigence qui quitte la base perd ses faits techniques, même si elle revient.
    Exigence : NXV_FT_REQ_005."""
    chain.add_requirements(R1)
    chain.faits.assign(R1, [chain.faits.edit("add", number="FT-1")])
    chain.requirements.remove_tome("tome1")
    chain.add_requirements(R1)
    assert chain.faits.to_dict()["by_requirement"] == {}


def load(chain, *rows, name="faits.xlsx"):
    """Importe un fichier de faits techniques."""
    return chain.faits.load_file(chain.files, chain.requirements, faits_file(*rows), name, None, ["A"], chain.config)


def content_of(chain):
    """Les faits techniques de la base : [(numéro, titre, exigences)]."""
    return [(f["number"], f["title"], f["requirements"]) for f in chain.faits.to_dict()["faits"]]


def test_facts_are_imported(chain):
    """Une ligne par fait, ses exigences séparées par une virgule, un point-virgule ou un retour à la ligne ; une
    exigence à qualifier citée compte comme hors scope.
    Exigences : NXV_FT_REQ_001, NXV_FT_REQ_006."""
    chain.add_requirements(R1, R2)
    result = load(chain, fait_row("FT-1", "Panne", f"{R1} ; {R2},\n{R1}"), fait_row(2, "", None))
    assert (result["rows"], result["ids"]) == (2, 2)
    assert content_of(chain) == [("2", "", []), ("FT-1", "Panne", [R1, R2])]
    assert [r["facts"] for r in chain.requirements.requirements()] == [1, 1]


@pytest.mark.parametrize("rows, message", [
    ([fait_row("")], "Numéro.*vide.*ligne 2"), ([fait_row("Été"), fait_row("ETE")], "lignes 2, 3"),
    ([fait_row("FT-1", "x", "SSS_COM_REQ_9")], "SSS_COM_REQ_9")])
def test_a_wrong_file_of_facts_is_rejected(chain, rows, message):
    """Numéro absent ou en double, exigence inconnue : rien n'est enregistré.
    Exigences : NXV_FT_REQ_001, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_011."""
    chain.add_requirements(R1)
    with pytest.raises(ValueError, match=message):
        load(chain, *rows)
    assert chain.files.list() == [] and content_of(chain) == []


def test_an_import_keeps_what_was_entered_by_hand(chain):
    """Un fait saisi à la main prend le titre du fichier et lui survit ; ses associations à la main aussi.
    Exigences : NXV_FT_REQ_001, NXV_IMPORT_REQ_053."""
    chain.add_requirements(R1, R2)
    chain.faits.assign(R1, [chain.faits.edit("add", number="ft-1", title="Ancien")])
    file_id = load(chain, fait_row("FT-1", "Nouveau", f"{R1}, {R2}"), fait_row("FT-2", "Autre", R2))["file_id"]
    assert content_of(chain) == [("ft-1", "Nouveau", [R1, R2]), ("FT-2", "Autre", [R2])]
    chain.files.remove(file_id)
    assert content_of(chain) == [("ft-1", "Nouveau", [R1])]


def test_a_new_version_of_the_file_replaces_it(chain):
    """Un fichier de même nom remplace le précédent : ses faits et ses associations suivent, une association à la main
    reste.
    Exigence : NXV_IMPORT_REQ_007."""
    chain.add_requirements(R1, R2)
    load(chain, fait_row("FT-1", "Un", R1), fait_row("FT-2", "Deux", R1))
    chain.faits.link(R2, "FT-1", "add")
    assert len(load(chain, fait_row("FT-1", "Un bis"))["replaced"]) == 1
    assert content_of(chain) == [("FT-1", "Un bis", [R2])]


def test_a_fact_given_by_two_files_stays(chain):
    """Un fait donné par deux fichiers reste, avec ses exigences, quand le dernier importé est supprimé.
    Exigence : NXV_CONC_REQ_019."""
    chain.add_requirements(R1, R2)
    load(chain, fait_row("FT-1", "Un", R1), fait_row("FT-3", "Trois", R1), name="a.xlsx")
    last = load(chain, fait_row("FT-1", "Un", f"{R1}, {R2}"), fait_row("FT-2", "Deux"), name="b.xlsx")["file_id"]
    lost = chain.faits.owned(last)
    chain.files.remove(last)
    assert content_of(chain) == [("FT-3", "Trois", [R1])]
    assert chain.faits.restore(chain.files, chain.config, lost) == 2
    assert chain.faits.restore(chain.files, chain.config) == 0
    assert content_of(chain) == [("FT-1", "Un", [R1]), ("FT-3", "Trois", [R1])]


def test_a_requirement_back_in_the_base_gets_its_facts(chain):
    """Une exigence qui revient dans la base retrouve les faits que les fichiers importés lui donnent.
    Exigence : NXV_CONC_REQ_019."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, fait_row("FT-1", "Un", f"{R1}, {R2}"))
    chain.requirements.remove_tome("tome2")
    chain.add_requirements(R2, tome="tome2")
    assert chain.faits.restore(chain.files, chain.config, requirements=[R2]) == 1
    assert content_of(chain) == [("FT-1", "Un", [R1, R2])]


@pytest.mark.parametrize("choices, left", [({"orphan_facts": "delete"}, ["FT-2"]),
                                           ({"orphan_facts": "keep"}, ["FT-1", "FT-2"]), (None, ["FT-1", "FT-2"])])
def test_a_fact_left_without_requirement_by_an_import(chain, choices, left):
    """Le remplacement d'un tome laisse un fait sans exigence : il n'est supprimé qu'avec l'accord de l'utilisateur,
    sans réponse la page ne peut pas importer. Un fait d'une autre exigence, ou qui n'en avait pas, n'est pas concerné.
    Exigence : NXV_EXIG_REQ_008."""
    chain.add_requirements(R1, R2)
    chain.faits.assign(R2, [chain.faits.edit("add", number="FT-1")])
    chain.faits.edit("add", number="FT-2")
    content = requirements_file(requirement_row(R1))
    args = (chain.files, content, "e.xlsx", "tome1", "replace", None, chain.config, ["A"])
    analysis = chain.requirements.analyse(content, None, "tome1", "replace", chain.config, ["A"])
    assert [f["number"] for f in analysis["orphan_facts"]] == ["FT-1"]
    assert chain.requirements.analyse(content, None, "tome1", "complement", chain.config, ["A"])["orphan_facts"] == []
    with pytest.raises(ValueError, match="FT-1"):
        chain.requirements.import_file(*args, {})
    assert len(chain.requirements.requirements()) == 2
    summary = chain.requirements.import_file(*args, choices)
    assert summary["removed_facts"] == ([] if len(left) == 2 else ["FT-1"])
    assert [f["number"] for f in chain.faits.to_dict()["faits"]] == left
