"""Tests unitaires de faits_db.py : les faits techniques et leurs associations aux exigences.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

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
    assert chain.faits.to_dict()["faits"] == [{"id": fact, "number": "FT-1", "title": "Corrigé", "requirements": [R1]}]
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
