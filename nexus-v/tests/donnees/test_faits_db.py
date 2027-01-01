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
from donnees.faits_db import SEVERITY_STATES, fact_text, severity_of, strongest

R1, R2 = "SSS_COM_REQ_1", "SSS_COM_REQ_2"


def test_facts_are_listed_with_their_requirements(chain):
    """Les faits viennent par numéro, avec leurs exigences ; plusieurs faits par exigence et l'inverse.
    Exigences : NXV_FT_REQ_003, NXV_FT_REQ_004."""
    chain.add_requirements(R1, R2)
    second = chain.faits.edit("add", number="FT-2", description="Arrêt", severity="mineur")
    first = chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
    chain.faits.assign(R1, [first, second, first])
    chain.faits.assign(R2, [first])
    found = chain.faits.to_dict()
    assert [(f["number"], f["description"], f["severity"], f["requirements"]) for f in found["faits"]] == \
        [("FT-1", "Panne", "majeur", [R1, R2]), ("FT-2", "Arrêt", "mineur", [R1])]
    assert sorted(found["by_requirement"][R1]) == sorted([first, second])


@pytest.mark.parametrize("number, message", [("", "obligatoire"), ("  ", "obligatoire"), ("ete-1", "existe déjà")])
def test_a_number_is_mandatory_and_unique(chain, number, message):
    """Le numéro est obligatoire et unique, casse et accents ignorés, à l'ajout comme à la modification.
    Exigence : NXV_FT_REQ_002."""
    chain.faits.edit("add", number="ÉTÉ-1", description="Panne", severity="majeur")
    other = chain.faits.edit("add", number="FT-2", description="Panne", severity="majeur")
    with pytest.raises(ValueError, match=message):
        chain.faits.edit("add", number=number, description="Panne", severity="majeur")
    with pytest.raises(ValueError, match=message):
        chain.faits.edit("update", other, number, "Panne", "majeur")
    assert len(chain.faits.to_dict()["faits"]) == 2


@pytest.mark.parametrize("description, severity, message", [
    ("", "majeur", "description.*obligatoire"), (" ", "Mineur", "description.*obligatoire"),
    ("Panne", "", "sévérité.*non reconnue"), ("Panne", "grave", "« grave »")])
def test_a_description_and_a_severity_are_mandatory(chain, description, severity, message):
    """La description et la sévérité (Bloquant, Majeur ou Mineur) sont obligatoires, à l'ajout comme à la
    modification.
    Exigences : NXV_FT_REQ_002, NXV_FT_REQ_009."""
    fact = chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
    with pytest.raises(ValueError, match=message):
        chain.faits.edit("add", number="FT-2", description=description, severity=severity)
    with pytest.raises(ValueError, match=message):
        chain.faits.edit("update", fact, "FT-1", description, severity)
    assert [(f["description"], f["severity"]) for f in chain.faits.to_dict()["faits"]] == [("Panne", "majeur")]


@pytest.mark.parametrize("text, key", [("Bloquant", "bloquant"), ("MAJEUR", "majeur"), (" mineur ", "mineur"),
                                       ("Mineür", "mineur"), ("", None), ("Grave", None), (None, None)])
def test_the_severity_ignores_case_and_accents(text, key):
    """La sévérité se reconnaît sans tenir compte des majuscules ni des accents.
    Exigence : NXV_FT_REQ_009."""
    assert severity_of(text) == key


def test_a_fact_is_cited_with_its_severity():
    """Un fait technique est cité avec sa sévérité ; la plus forte sévérité d'une liste de faits donne sa couleur.
    Exigence : NXV_FT_REQ_010."""
    assert fact_text({"number": "FT-1", "severity": "majeur"}) == "FT-1 (Majeur)"
    assert fact_text({"number": "FT-1", "severity": None}) == "FT-1"
    assert [strongest(facts) for facts in ([], [{"severity": "mineur"}, {"severity": "majeur"}],
                                           [{"severity": "mineur"}, {"severity": "bloquant"}],
                                           [{"severity": "mineur"}])] == [None, "majeur", "bloquant", "mineur"]
    assert SEVERITY_STATES == {"bloquant": "failed", "majeur": "partial", "mineur": "incomplete"}


def test_a_fact_can_be_changed_and_removed(chain):
    """Modifier garde les associations ; un fait ajouté à la main reste marqué « ajouté », et sa suppression le retire
    pour de bon avec ses associations.
    Exigences : NXV_FT_REQ_003, NXV_GEN_REQ_038."""
    chain.add_requirements(R1)
    fact = chain.faits.edit("add", number="ft-1", description="Panne", severity="majeur")
    chain.faits.assign(R1, [fact])
    chain.faits.edit("update", fact, "FT-1", "Corrigé", "Bloquant")
    assert chain.faits.to_dict()["faits"] == [{"id": fact, "number": "FT-1", "description": "Corrigé",
                                              "severity": "bloquant", "file_id": None, "file": "",
                                              "manual": "added", "deleted": False, "requirements": [R1]}]
    chain.faits.edit("delete", fact)
    assert chain.faits.to_dict() == {"faits": [], "by_requirement": {}}
    assert chain.requirements.requirements()[0]["facts"] == 0
    with pytest.raises(ValueError, match="introuvable"):
        chain.faits.edit("delete", fact)


def test_a_fact_from_a_file_is_kept_struck_out(chain):
    """Un fait venu d'un fichier et modifié est marqué « modifié » ; supprimé, il est gardé barré avec ses
    associations, laissé de côté par la vérification et les exigences, ne peut être ni modifié ni associé, et se
    rétablit ; l'import suivant du classeur le remet tel que le fichier le donne.
    Exigences : NXV_FT_REQ_003, NXV_GEN_REQ_037, NXV_GEN_REQ_038."""
    chain.add_requirements(R1)
    load(chain, fait_row("FT-1", "Panne", R1))
    fact = chain.faits.to_dict()["faits"][0]["id"]
    chain.faits.edit("update", fact, "FT-1", "Corrigé", "Majeur")
    assert chain.faits.to_dict()["faits"][0]["manual"] == "modified"
    assert chain.faits.edit("delete", fact) == fact
    found = chain.faits.to_dict()
    assert found["faits"][0]["deleted"] and found["faits"][0]["requirements"] == [R1]
    assert found["by_requirement"] == {} and chain.requirements.requirements()[0]["facts"] == 0
    with pytest.raises(ValueError, match="rétablir"):
        chain.faits.edit("update", fact, "FT-1", "Autre", "Majeur")
    with pytest.raises(ValueError, match="rétablir"):
        chain.faits.link(R1, "FT-1", "add")
    with pytest.raises(ValueError, match="supprimé : le rétablir"):
        chain.faits.edit("add", number="ft-1", description="Double", severity="Mineur")
    chain.faits.assign(R1, [])   # la page Exigences ne montre pas le fait supprimé : son association reste
    chain.faits.edit("restore", fact)
    assert chain.faits.to_dict()["by_requirement"] == {R1: [fact]}
    chain.faits.edit("delete", fact)
    load(chain, fait_row("FT-1", "Panne", R1))
    assert [(f["description"], f["manual"], f["deleted"]) for f in chain.faits.to_dict()["faits"]] == \
        [("Panne", None, False)]


def test_a_fact_is_linked_by_its_number(chain):
    """Un fait s'associe et se retire par son numéro, casse ignorée ; l'associer deux fois ne change rien.
    Exigence : NXV_FT_REQ_004."""
    chain.add_requirements(R1)
    chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
    for _ in range(2):
        chain.faits.link(R1, "ft-1", "add")
    assert chain.requirements.requirements()[0]["facts"] == 1
    chain.faits.link(R1, "FT-1", "remove")
    assert chain.requirements.requirements()[0]["facts"] == 0


def test_an_unknown_fact_or_requirement_is_refused(chain):
    """Une association vers un fait ou une exigence inconnus est refusée, les associations restent.
    Exigences : NXV_FT_REQ_004, NXV_CONC_REQ_017."""
    chain.add_requirements(R1)
    fact = chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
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
    fact = chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
    chain.faits.assign(R1, [fact])
    assert (chain.requirements.requirements()[0]["validation"], chain.row(R1)["validation"]) == \
        ("to_qualify", "out_of_scope")
    chain.faits.assign(R1, [])
    assert chain.row(R1)["validation"] == "to_qualify"


def test_a_requirement_that_leaves_loses_its_facts(chain):
    """Une exigence qui quitte la base perd ses faits techniques, même si elle revient.
    Exigence : NXV_FT_REQ_005."""
    chain.add_requirements(R1)
    chain.faits.assign(R1, [chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")])
    chain.requirements.remove_tome("tome1")
    chain.add_requirements(R1)
    assert chain.faits.to_dict()["by_requirement"] == {}


def load(chain, *rows, name="faits.xlsx", manual_facts=None):
    """Importe un fichier de faits techniques."""
    return chain.faits.load_file(chain.files, chain.requirements, faits_file(*rows), name, None, ["A"], chain.config,
                                 manual_facts)


def content_of(chain):
    """Les faits techniques de la base : [(numéro, description, exigences)]."""
    return [(f["number"], f["description"], f["requirements"]) for f in chain.faits.to_dict()["faits"]]


def test_facts_are_imported(chain):
    """Une ligne par fait, ses exigences séparées par une virgule, un point-virgule ou un retour à la ligne ; une
    exigence à qualifier citée compte comme hors scope ; la sévérité est lue sans tenir compte des majuscules ni des
    accents.
    Exigences : NXV_FT_REQ_001, NXV_FT_REQ_006, NXV_FT_REQ_009."""
    chain.add_requirements(R1, R2)
    result = load(chain, fait_row("FT-1", "Panne", f"{R1} ; {R2},\n{R1}", "BLOQUANT"),
                  fait_row(2, "Arrêt  du\nbanc", None, "Mineür"))
    assert (result["rows"], result["ids"]) == (2, 2)
    assert content_of(chain) == [("2", "Arrêt du banc", []), ("FT-1", "Panne", [R1, R2])]
    assert [f["severity"] for f in chain.faits.to_dict()["faits"]] == ["mineur", "bloquant"]
    assert [r["facts"] for r in chain.requirements.requirements()] == [1, 1]


@pytest.mark.parametrize("rows, message", [
    ([fait_row("")], "Numéro.*vide.*ligne 2"), ([fait_row("Été"), fait_row("ETE")], "lignes 2, 3"),
    ([fait_row("FT-1", "x", "SSS_COM_REQ_9")], "SSS_COM_REQ_9"),
    ([fait_row("FT-1"), fait_row("FT-2", " ")], "Description.*vide.*ligne 3"),
    ([fait_row("FT-1", severity="")], "Sévérité.*vide.*ligne 2"),
    ([fait_row("FT-1", severity="Grave"), fait_row("FT-2", severity="grave")], "« Grave ».*lignes 2, 3")])
def test_a_wrong_file_of_facts_is_rejected(chain, rows, message):
    """Numéro absent ou en double, description ou sévérité vide, sévérité inconnue, exigence inconnue : rien n'est
    enregistré.
    Exigences : NXV_FT_REQ_001, NXV_FT_REQ_009, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_011."""
    chain.add_requirements(R1)
    with pytest.raises(ValueError, match=message):
        load(chain, *rows)
    assert chain.files.list() == [] and content_of(chain) == []


def test_an_import_keeps_what_was_entered_by_hand(chain):
    """Un fait saisi à la main prend la description et la sévérité du fichier et lui survit ; ses associations à la
    main aussi.
    Exigences : NXV_FT_REQ_001, NXV_IMPORT_REQ_053."""
    chain.add_requirements(R1, R2)
    chain.faits.assign(R1, [chain.faits.edit("add", number="ft-1", description="Ancien", severity="majeur")])
    rows = fait_row("FT-1", "Nouveau", f"{R1}, {R2}", "Mineur"), fait_row("FT-2", "Autre", R2)
    file_id = load(chain, *rows)["file_id"]
    assert content_of(chain) == [("ft-1", "Nouveau", [R1, R2]), ("FT-2", "Autre", [R2])]
    assert chain.faits.to_dict()["faits"][0]["severity"] == "mineur"
    chain.files.remove(file_id)
    assert content_of(chain) == [("ft-1", "Nouveau", [R1])]


@pytest.mark.parametrize("name", ["faits.xlsx", "autre.xlsx"])
def test_a_new_file_replaces_the_list(chain, name):
    """Un classeur importé remplace la liste, quel que soit son nom : ses faits et leurs associations suivent, un fait
    absent est supprimé avec ses associations, une association à la main reste.
    Exigences : NXV_FT_REQ_008, NXV_IMPORT_REQ_007."""
    chain.add_requirements(R1, R2)
    first = load(chain, fait_row("FT-1", "Un", R1), fait_row("FT-2", "Deux", R1))["file_id"]
    chain.faits.link(R2, "FT-1", "add")
    result = load(chain, fait_row("FT-1", "Un bis"), name=name)
    assert (result["replaced"], result["removed_facts"]) == ([first], ["FT-2"])
    assert content_of(chain) == [("FT-1", "Un bis", [R2])]
    assert [r["name"] for r in chain.files.list(slot="ft")] == [name]


@pytest.mark.parametrize("choice, left", [("delete", ["FT-1"]), ("keep", ["FT-1", "ft-9"])])
def test_a_fact_entered_by_hand_and_absent_from_the_file(chain, choice, left):
    """Un fait saisi à la main absent du classeur n'est supprimé, avec ses associations, qu'avec l'accord de
    l'utilisateur ; sans réponse, l'import est refusé et rien n'est enregistré.
    Exigence : NXV_FT_REQ_008."""
    chain.add_requirements(R1)
    chain.faits.assign(R1, [chain.faits.edit("add", number="ft-9", description="À la main", severity="mineur")])
    content = faits_file(fait_row("FT-1", "Un", R1))
    assert [f["number"] for f in chain.faits.analyse(content, chain.config)["manual_absent"]] == ["ft-9"]
    assert chain.faits.analyse(faits_file(fait_row("FT-9")), chain.config)["manual_absent"] == []
    assert chain.faits.analyse(faits_file(fait_row("")), chain.config) == {"rows": 1, "manual_absent": []}
    with pytest.raises(ValueError, match="ft-9.*supprimer ou de les garder"):
        load(chain, fait_row("FT-1", "Un", R1))
    assert chain.files.list() == [] and content_of(chain) == [("ft-9", "À la main", [R1])]
    result = load(chain, fait_row("FT-1", "Un", R1), manual_facts=choice)
    assert result["removed_facts"] == ([] if choice == "keep" else ["ft-9"])
    assert [f["number"] for f in chain.faits.to_dict()["faits"]] == left
    assert chain.requirements.requirements()[0]["facts"] == len(left)


def test_the_facts_of_a_removed_file_go_with_it(chain):
    """Le classeur supprimé emporte ses faits et ses associations ; il n'y a plus d'autre classeur où les relire.
    Exigences : NXV_FT_REQ_008, NXV_CONC_REQ_019."""
    chain.add_requirements(R1, R2)
    load(chain, fait_row("FT-1", "Un", R1), fait_row("FT-3", "Trois", R1), name="a.xlsx")
    last = load(chain, fait_row("FT-1", "Un", f"{R1}, {R2}"), fait_row("FT-2", "Deux"), name="b.xlsx")["file_id"]
    assert content_of(chain) == [("FT-1", "Un", [R1, R2]), ("FT-2", "Deux", [])]
    lost = chain.faits.owned(last)
    chain.files.remove(last)
    assert content_of(chain) == []
    assert chain.faits.restore(chain.files, chain.config, lost) == 0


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
    chain.faits.assign(R2, [chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")])
    chain.faits.edit("add", number="FT-2", description="Panne", severity="majeur")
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
