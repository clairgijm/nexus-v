#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de plans_db.py : la lecture d'un plan d'acceptation et sa comparaison aux exigences de son tome.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from documents import PLAN_HEADERS, plan_file, plan_row, word
from donnees.plans_db import PlansDatabase, natural_key

R1, R2, R3 = (f"SSS_COM_REQ_{k}" for k in range(1, 4))


def load(chain, content, name="plan.docx"):
    """Importe un plan d'acceptation."""
    return chain.plans.load_file(chain.files, chain.requirements, content, name, None, ["A"], chain.config)


def test_natural_key_sorts_numbers():
    """VS2 vient avant VS10.
    Exigence : NXV_GEN_REQ_008."""
    assert sorted(["VS10", "vs2"], key=natural_key) == ["vs2", "VS10"]


def test_an_accepted_plan_keeps_its_traceability(chain):
    """Un plan conforme ne garde que sa traçabilité : pour chaque exigence, le plan, le tableau et la ligne.
    Exigences : NXV_IMPORT_REQ_032, NXV_IMPORT_REQ_033, NXV_IMPORT_REQ_034."""
    chain.add_requirements(R1, R2)
    before = chain.requirements.requirements()
    loaded = load(chain, word("Plan", [PLAN_HEADERS, plan_row(f"{R1} Démarrer")], [PLAN_HEADERS, plan_row(R2)]))
    assert loaded["tome"] == "tome1"
    assert [(t["requirement"], t["name"], t["places"]) for t in chain.plans.traces()] == \
        [(R1, "plan.docx", "tableau 1, ligne 2"), (R2, "plan.docx", "tableau 2, ligne 2")]
    assert chain.requirements.requirements() == before


def test_each_validation_has_its_text(chain):
    """Les trois validations sont comparées à leur texte dans le plan, sans casse ni accents.
    Exigences : NXV_IMPORT_REQ_034, NXV_CONF_REQ_011."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, validation="qualified")
    chain.add_requirements(R3, validation="out_of_scope")
    load(chain, plan_file(plan_row(R1, validation="A QUALIFIER"), plan_row(R2, validation="Déjà qualifiée"),
                          plan_row(R3, validation="hors scope")))
    assert len(chain.plans.traces()) == 3


@pytest.mark.parametrize("rows, message", [
    ([plan_row(R1)], f"{R2} : exigence du tome absente du plan"),
    ([plan_row(R1), plan_row(R2), plan_row("SSS_COM_REQ_9")], "SSS_COM_REQ_9 : pas une exigence de la base"),
    ([plan_row(R1), plan_row(R2), plan_row(R2)], f"{R2} : citée 2 fois dans le plan (tableau 1, lignes 3, 4)"),
    ([plan_row(R1), plan_row(R2), plan_row(R3)], f"{R3} : exigence du tome tome2"),
    ([plan_row(R1), plan_row(R2, iadt="D")], f"{R2} : IADT « D » dans le plan, « T » attendu"),
    ([plan_row(R1), plan_row(R2, moc="MOC5")], f"{R2} : MOC « MOC5 » dans le plan, « MOC4 » attendu"),
    ([plan_row(R1), plan_row(R2, moc="")], f"{R2} : MOC « vide » dans le plan"),
    ([plan_row(R1), plan_row(R2, delegation="PLT1")], f"{R2} : délégation « PLT1 » dans le plan, « TOP » attendu"),
    ([plan_row(R1), plan_row(R2, validation="hors scope")], f"{R2} : validation « hors scope » dans le plan"),
])
def test_any_difference_refuses_the_plan(chain, rows, message):
    """Chaque différence avec les exigences du tome refuse le plan et est nommée ; rien n'est enregistré.
    Exigences : NXV_IMPORT_REQ_034, NXV_IMPORT_REQ_031, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_062."""
    chain.add_requirements(R1, R2)
    chain.add_requirements(R3, tome="tome2")
    with pytest.raises(ValueError) as refused:
        load(chain, plan_file(*rows))
    assert message in str(refused.value)
    assert "1 différence avec" in str(refused.value)
    assert chain.files.list() == [] and chain.plans.traces() == []


def test_every_difference_is_listed(chain):
    """Le refus donne toutes les différences, pas seulement la première.
    Exigence : NXV_IMPORT_REQ_034."""
    chain.add_requirements(R1, R2, R3)
    found = chain.plans.analyse(plan_file(plan_row(R1, iadt="D", moc="MOC5"), plan_row(R2)), chain.config)
    assert found["tome_name"] == "tome1" and len(found["differences"]) == 3


def test_an_incomplete_table_refuses_the_plan(chain):
    """Un tableau sans toutes ses colonnes refuse le plan et nomme la colonne.
    Exigence : NXV_IMPORT_REQ_034."""
    chain.add_requirements(R1)
    rows = [line[:-1] for line in (PLAN_HEADERS, plan_row(R1))]
    with pytest.raises(ValueError, match="incomplet.*« Validation »"):
        load(chain, word([PLAN_HEADERS, plan_row(R1)], rows))


def test_a_document_without_plan_is_refused(chain):
    """Un document sans tableau de plan est refusé.
    Exigence : NXV_IMPORT_REQ_059."""
    chain.add_requirements(R1)
    with pytest.raises(ValueError, match="aucun tableau de plan"):
        load(chain, word("Texte", [["a", "b"]]))


def test_a_plan_waits_for_its_requirements(chain):
    """Sans exigence dans la base, ou sans exigence connue dans le plan, l'import est refusé.
    Exigences : NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_006."""
    with pytest.raises(ValueError, match="importer d'abord"):
        load(chain, plan_file(plan_row(R1)))
    chain.add_requirements(R2)
    with pytest.raises(ValueError, match="importer d'abord"):
        load(chain, plan_file(plan_row(R1)))


def test_the_moc_is_not_compared_when_unused(chain):
    """Sans MOC utilisé, sa colonne peut manquer et n'est pas comparée.
    Exigence : NXV_PROCESS_REQ_005."""
    chain.add_requirements(R1)
    chain.config.update({"use_moc": False})
    load(chain, word([line[:3] + line[4:] for line in (PLAN_HEADERS, plan_row(R1))]))
    assert len(chain.plans.traces()) == 1


def test_the_plan_is_compared_to_the_stored_validation(chain):
    """Un fait technique ne change pas la validation à laquelle le plan est comparé.
    Exigence : NXV_FT_REQ_007."""
    chain.add_requirements(R1)
    chain.faits.assign(R1, [chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")])
    load(chain, plan_file(plan_row(R1, validation="à qualifier")))
    assert len(chain.plans.traces(R1)) == 1


def test_a_deleted_requirement_is_unknown_to_the_plan(chain):
    """Une exigence supprimée à la main n'est plus attendue dans le plan, et y est inconnue.
    Exigence : NXV_EXIG_REQ_010."""
    chain.add_requirements(R1, R2)
    chain.requirements.edit("tome1", "delete", R2)
    with pytest.raises(ValueError, match=f"{R2} : pas une exigence"):
        load(chain, plan_file(plan_row(R1), plan_row(R2)))
    load(chain, plan_file(plan_row(R1)))


def test_a_plan_replaces_the_one_of_its_tome(chain):
    """Un plan accepté remplace celui du tome, même d'un autre nom ; un plan refusé laisse l'ancien.
    Exigences : NXV_IMPORT_REQ_035, NXV_IMPORT_REQ_060."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, plan_file(plan_row(R2)), "autre.docx")
    load(chain, plan_file(plan_row(R1)), "un.docx")
    with pytest.raises(ValueError):
        load(chain, plan_file(plan_row(R1, iadt="D")), "deux.docx")
    assert [p["name"] for p in chain.plans.plans()] == ["autre.docx", "un.docx"]
    load(chain, plan_file(plan_row(R1)), "deux.docx")
    assert [p["name"] for p in chain.plans.plans()] == ["autre.docx", "deux.docx"]


def test_a_plan_becomes_stale_with_its_tome(chain):
    """Seul le plan du tome dont les exigences changent est à réimporter, et le redevient à jour une fois réimporté.
    Exigences : NXV_IMPORT_REQ_012, NXV_IMPORT_REQ_036."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2")
    load(chain, plan_file(plan_row(R1)), "un.docx")
    load(chain, plan_file(plan_row(R2)), "deux.docx")
    chain.plans.mark_stale(["tome1"])
    assert {p["name"]: p["stale"] for p in chain.plans.plans()} == {"un.docx": True, "deux.docx": False}
    load(chain, plan_file(plan_row(R1)), "un.docx")
    assert not any(p["stale"] for p in chain.plans.plans())


def test_traces_come_back_after_the_requirements_changed(chain):
    """Les exigences réécrites, la relecture du plan retrouve ses lignes.
    Exigence : NXV_IMPORT_REQ_012."""
    chain.add_requirements(R1)
    load(chain, plan_file(plan_row(R1)))
    chain.add_requirements(R1, title="Changé")
    assert chain.plans.traces() == []
    assert chain.plans.read_missing(chain.files, chain.config) == ["plan.docx"]
    assert [t["requirement"] for t in chain.plans.traces()] == [R1]


def test_cited_tome_takes_the_most_cited():
    """Le tome d'un plan est celui de la plupart de ses exigences ; aucun s'il n'en cite aucune connue.
    Exigences : NXV_IMPORT_REQ_031, NXV_IMPORT_REQ_033."""
    entries = [{"requirement": r} for r in (R1, R2, R3, "X")]
    assert PlansDatabase.cited_tome(entries, {R1: "a", R2: "b", R3: "b"}) == "b"
    assert PlansDatabase.cited_tome(entries, {}) is None
