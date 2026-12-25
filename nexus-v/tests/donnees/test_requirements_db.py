#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de requirements_db.py : la lecture du classeur d'exigences, son import, les corrections à la main,
les répartitions et l'export.

Exigence : NXV_CONC_REQ_033.
"""
import io

import openpyxl
import pytest

from chain import OTHER_PLATFORMS, SYSTEM, planned_gap
from documents import REQUIREMENT_HEADERS, requirement_row, requirements_file, workbook
from donnees.configuration import DEFAULT_CONFIG
from metier.couleurs import excel
from donnees.requirements_db import RequirementsDatabase, effective_validation, sheet_title

R1, R2, R3, R4 = (f"SSS_COM_REQ_{k}" for k in range(1, 5))


def load(chain, *rows, tome="tome1", mode="replace", name="exigences.xlsx", **options):
    """Importe un classeur d'exigences fait de ces lignes ; la release de la base est choisie."""
    return chain.requirements.import_file(chain.files, requirements_file(*rows), name, tome, mode,
                                          config=chain.config, **{"releases": ["A"], **options})


def stored(chain, tome="tome1"):
    """Les exigences d'un tome : {ID: exigence}."""
    found = chain.requirements.get(tome)
    return {r["id"]: r for r in found["requirements"]} if found else {}


# --------------------------------------------------------------------------------------------- lecture du classeur

def test_every_field_is_read(chain):
    """Chaque champ d'une ligne est lu.
    Exigences : NXV_IMPORT_REQ_013, NXV_IMPORT_REQ_014, NXV_IMPORT_REQ_024."""
    load(chain, requirement_row(R1, "Démarrer", iadt="A", moc="MOC2", delegation="PLT1", key="OUI", special="non"))
    r = stored(chain)[R1]
    assert (r["title"], r["releases"], r["iadt"], r["moc"], r["delegation"], r["validation"]) == \
        ("Démarrer", ["A"], "A", "MOC2", "PLT1", "to_qualify")
    assert (r["is_key"], r["is_special"]) == (True, False)


def test_columns_are_found_by_their_header(chain):
    """Les colonnes sont lues dans n'importe quel ordre, une colonne en trop est ignorée.
    Exigence : NXV_IMPORT_REQ_013."""
    row = dict(zip(REQUIREMENT_HEADERS, requirement_row(R1, "Démarrer")))
    headers = ["En trop", *reversed(REQUIREMENT_HEADERS)]
    content = workbook(("F", [headers, [row.get(h, "bruit") for h in headers]]))
    read = RequirementsDatabase.read_excel(content, config=chain.config)["requirements"][0]
    assert (read["id"], read["title"], read["iadt"], read["moc"]) == (R1, "Démarrer", "T", "MOC4")


def test_column_labels_come_from_the_configuration(chain):
    """Un libellé de colonne changé dans la configuration est celui cherché.
    Exigence : NXV_IMPORT_REQ_015."""
    headers = {("Intitulé" if h == "Titre" else h): f for h, f in chain.config.get("headers_requirements").items()}
    chain.config.update({"headers_requirements": headers})
    with pytest.raises(ValueError, match="« Intitulé »"):
        load(chain, requirement_row(R1))


@pytest.mark.parametrize("missing", ["ID", "Titre", "Specification releases", "Validation releases", "IADT", "MOC",
                                     "Délégation"])
def test_a_missing_column_refuses_the_file(chain, missing):
    """Chaque colonne attendue absente refuse le fichier et est nommée.
    Exigence : NXV_IMPORT_REQ_013."""
    k = REQUIREMENT_HEADERS.index(missing)
    rows = [list(line[:k]) + list(line[k + 1:]) for line in (REQUIREMENT_HEADERS, requirement_row(R1))]
    with pytest.raises(ValueError, match=f"colonne manquante : « {missing} »"):
        RequirementsDatabase.read_excel(workbook(("F", rows)), config=chain.config)


@planned_gap(3, "NXV_IMPORT_REQ_024", "Clé et Spéciale ne sont jamais obligatoires")
def test_key_and_special_columns_are_mandatory(chain):
    """Un fichier sans la colonne Clé est refusé.
    Exigence : NXV_IMPORT_REQ_024."""
    rows = [line[:7] for line in (REQUIREMENT_HEADERS, requirement_row(R1))]
    refused = False
    try:
        RequirementsDatabase.read_excel(workbook(("F", rows)), config=chain.config)
    except ValueError:
        refused = True
    assert refused


def test_the_moc_column_is_not_needed_without_moc(chain):
    """Sans MOC utilisé, la colonne MOC n'est ni demandée ni lue.
    Exigence : NXV_PROCESS_REQ_005."""
    chain.config.update({"use_moc": False})
    rows = [line[:5] + line[6:] for line in (REQUIREMENT_HEADERS, requirement_row(R1))]
    chain.requirements.import_file(chain.files, workbook(("F", rows)), "f.xlsx", "tome1", config=chain.config)
    assert stored(chain)[R1]["moc"] == ""


def test_the_id_format_comes_from_the_configuration(chain):
    """Un ID hors de l'expression régulière est ignoré et listé ; l'expression vient de la configuration.
    Exigences : NXV_IMPORT_REQ_016, NXV_IMPORT_REQ_020."""
    summary = load(chain, requirement_row(R1), requirement_row("EXG-7"))
    assert list(stored(chain)) == [R1] and summary["rejected_numbers"] == ["EXG-7"]
    chain.config.update({"requirement_regex": r"EXG-\d+"})
    load(chain, requirement_row(R1), requirement_row("EXG-7"))
    assert list(stored(chain)) == ["EXG-7"]


def test_the_sheet_is_chosen(chain):
    """Un classeur de plusieurs feuilles ne donne d'abord que leurs noms ; la feuille choisie est lue.
    Exigence : NXV_IMPORT_REQ_018."""
    content = workbook(("Un", [REQUIREMENT_HEADERS, requirement_row(R1)]),
                       ("Deux", [REQUIREMENT_HEADERS, requirement_row(R2)]))
    asked = chain.requirements.analyse(content, config=chain.config)
    assert asked["sheets"] == ["Un", "Deux"] and asked["sheet"] is None
    chosen = chain.requirements.analyse(content, "Deux", config=chain.config)
    assert [r["id"] for r in chosen["requirements"]] == [R2]
    with pytest.raises(ValueError, match="introuvable"):
        chain.requirements.analyse(content, "Trois", config=chain.config)


@pytest.mark.parametrize("content, message", [(b"", "fichier vide"), (b"pas un classeur", ".xlsx")], ids=repr)
def test_an_unreadable_workbook_is_refused(content, message):
    """Un fichier vide est refusé en le disant ; un fichier qui n'est pas un classeur, en disant les formats attendus.
    Exigences : NXV_IMPORT_REQ_058, NXV_IMPORT_REQ_059."""
    with pytest.raises(ValueError, match=message):
        RequirementsDatabase.sheet_names(content)


def test_a_row_without_title_is_ignored(chain):
    """Une ligne sans titre est ignorée.
    Exigence : NXV_IMPORT_REQ_028."""
    load(chain, requirement_row(R1), requirement_row(R2, title=""))
    assert list(stored(chain)) == [R1]


def test_incomplete_rows_are_listed(chain):
    """Une ligne sans ID ou sans titre est ignorée et donnée avec son numéro de ligne ; une ligne vide ne l'est pas.
    Exigence : NXV_IMPORT_REQ_028."""
    summary = load(chain, requirement_row(R1), requirement_row(R2, title="  "), requirement_row(""), [""] * 7,
                   requirement_row(R3))
    assert summary["incomplete"] == [{"row": 3, "id": R2}, {"row": 4, "id": ""}]
    assert list(stored(chain)) == [R1, R3]


def test_tomes_and_platforms_are_sorted_by_name(chain):
    """Les tomes et les plateformes sont par ordre alphabétique, les numéros dans l'ordre naturel (2 avant 10), quel que
    soit leur ordre d'ajout.
    Exigence : NXV_GEN_REQ_008."""
    chain.config.update({"platforms": [SYSTEM, "PLT10", "PLT2", "PLT1"]})
    chain.add_requirements("SSS_COM_REQ_10", "SSS_COM_REQ_9", tome="tome10", delegation="PLT10")
    chain.add_requirements(R2, tome="tome2", delegation="PLT2")
    chain.add_requirements(R1, tome="Alpha")
    tomes, platforms = ["Alpha", "tome2", "tome10"], ["PLT1", "PLT2", "PLT10", SYSTEM]
    db = chain.requirements
    assert chain.config.get("tomes") == db.tomes() == list(db.to_dict()["tomes"]) == tomes
    assert [d["tome"] for d in db.distribution()] == [d["name"] for d in db.delegation_shares()] == tomes
    assert chain.config.get("platforms") == platforms
    assert [d["name"] for d in db.platform_shares()] == platforms[1:]
    assert [r["id"] for r in db.requirements(["tome10"])] == ["SSS_COM_REQ_9", "SSS_COM_REQ_10"]


# ------------------------------------------------------------------------------------------- releases et validation

def test_rows_of_another_release_are_ignored(chain):
    """Une ligne qui n'est pas de la release de la base est ignorée et comptée.
    Exigences : NXV_IMPORT_REQ_020, NXV_IMPORT_REQ_029."""
    summary = load(chain, requirement_row(R1, releases="B, a"), requirement_row(R2, releases="B"),
                   requirement_row(R3, releases=""))
    assert list(stored(chain)) == [R1] and summary["rejected"] == 2


def test_the_release_separator_comes_from_the_configuration(chain):
    """Le séparateur des releases est celui de la configuration.
    Exigences : NXV_IMPORT_REQ_029, NXV_CONF_REQ_011."""
    chain.config.update({"release_separator_regex": "/"})
    load(chain, requirement_row(R1, releases="B/A", validation="B / qualifié"))
    assert stored(chain)[R1]["validation"] == "qualified"


@pytest.mark.parametrize("cell, expected", [
    ("A", "to_qualify"), (" b ,  a ", "to_qualify"), ("QUALIFIE", "qualified"), ("A, Qualifié", "qualified"),
    ("qualifie,B", "qualified"), ("B", "out_of_scope"), ("", "out_of_scope"), ("AB", "out_of_scope"),
])
def test_validation_comes_from_the_releases(chain, cell, expected):
    """À qualifier si la release y figure, qualifiée dès que QUALIFIE y est, hors scope sinon.
    Exigences : NXV_IMPORT_REQ_023, NXV_IMPORT_REQ_030."""
    load(chain, requirement_row(R1, validation=cell))
    assert stored(chain)[R1]["validation"] == expected


# ------------------------------------------------------------------------------------------------ valeurs obligatoires

@pytest.mark.parametrize("fields, message", [
    ({"iadt": ""}, "IADT vide"), ({"moc": ""}, "MOC vide"), ({"delegation": ""}, "délégation vide"),
    ({"iadt": "X"}, "IADT « X » absent"), ({"moc": "MOC99"}, "MOC « MOC99 » absent"),
    ({"iadt": "T, D"}, "plusieurs valeurs IADT"), ({"moc": "MOC4 MOC5"}, "plusieurs valeurs MOC"),
    ({"delegation": "TOP, PLT1"}, "plusieurs valeurs délégation"), ({"moc": "MOC7"}, "non attendu"),
])
def test_a_wrong_reference_refuses_the_file(chain, fields, message):
    """Une valeur vide, inconnue, multiple ou contraire aux règles refuse tout le fichier, sans rien copier.
    Exigences : NXV_IMPORT_REQ_021, NXV_IMPORT_REQ_011, NXV_IMPORT_REQ_062."""
    with pytest.raises(ValueError, match=message):
        load(chain, requirement_row(R1), requirement_row(R2, **fields))
    assert stored(chain) == {} and chain.files.list() == []


def test_an_iadt_without_rule_accepts_no_moc():
    """Une configuration ancienne où un IADT n'a pas de règle : ses exigences sont rejetées, pas acceptées avec
    n'importe quel MOC.
    Exigence : NXV_IMPORT_REQ_065."""
    config = {**DEFAULT_CONFIG, "iadt_moc_rules": {"T": ["MOC4"]}}
    row = {"id": "SSS_T1_REQ_001", "row": 2, "iadt": "D", "moc": "MOC4", "delegation": SYSTEM,
           "validation_releases": ["A"]}
    with pytest.raises(ValueError, match="aucun MOC attendu pour l'IADT « D »"):
        RequirementsDatabase.check_reference([row], config)


def test_values_are_written_as_in_the_configuration(chain):
    """Une casse différente est acceptée, la valeur enregistrée est celle de la configuration.
    Exigence : NXV_IMPORT_REQ_021."""
    load(chain, requirement_row(R1, iadt="t", moc="moc4", delegation="top"))
    r = stored(chain)[R1]
    assert (r["iadt"], r["moc"], r["delegation"]) == ("T", "MOC4", SYSTEM)


def test_a_new_platform_is_proposed_then_added(chain):
    """Une plateforme inconnue est proposée avec ses exigences ; refusée, rien n'est enregistré ; acceptée, ajoutée.
    Exigence : NXV_IMPORT_REQ_022."""
    content = requirements_file(requirement_row(R1, delegation="NEUVE"), requirement_row(R2, delegation="neuve"))
    assert chain.requirements.analyse(content, config=chain.config)["new_platforms"] == {"NEUVE": [R1, R2]}
    with pytest.raises(ValueError, match="non acceptée"):
        load(chain, requirement_row(R1, delegation="NEUVE"), choices={"platforms": []})
    assert "NEUVE" not in chain.config.get("platforms") and chain.files.list() == []
    load(chain, requirement_row(R1, delegation="NEUVE"), choices={"platforms": ["NEUVE"]})
    assert "NEUVE" in chain.config.get("platforms") and stored(chain)[R1]["delegation"] == "NEUVE"


# ------------------------------------------------------------------------------------------------ ID en double, tomes

def test_a_repeated_id_asks_for_the_row(chain):
    """Un ID sur deux lignes refuse l'import tant que la ligne n'est pas choisie, puis importe celle-ci.
    Exigences : NXV_IMPORT_REQ_025, NXV_IMPORT_REQ_008."""
    rows = requirement_row(R1, "Premier"), requirement_row(R1, "Second")
    found = chain.requirements.analyse(requirements_file(*rows), tome="tome1", config=chain.config)["repeated"]
    assert [(r["id"], [line["title"] for line in r["rows"]], r["chosen"]) for r in found] == \
        [(R1, ["Premier", "Second"], None)]
    with pytest.raises(ValueError, match="conflit"):
        load(chain, *rows)
    load(chain, *rows, choices={"row": {R1: 3}})
    assert stored(chain)[R1]["title"] == "Second"


def test_a_requirement_of_another_tome_refuses_the_file(chain):
    """Un ID déjà dans un autre tome refuse le fichier, en nommant le tome.
    Exigence : NXV_IMPORT_REQ_026."""
    load(chain, requirement_row(R1))
    with pytest.raises(ValueError, match=r"autre tome .*\(tome1\) : " + R1):
        load(chain, requirement_row(R1), requirement_row(R2), tome="tome2", mode="complement", name="tome2.xlsx")
    assert stored(chain, "tome2") == {} and len(chain.files.list()) == 1


@pytest.mark.parametrize("name, tome, mode", [
    ("tome1.xlsx", "tome2", "replace"),          # le nom d'un fichier d'un autre tome
    ("TOME1.XLSX", "tome2", "complement"),       # sans tenir compte des majuscules
    ("plus.xlsx", "tome2", "replace"),           # le nom d'un complément d'un autre tome
    ("tome1.xlsx", "tome1", "complement"),       # un complément au nom du premier import de son tome
], ids=["autre tome", "majuscules", "complément d'un autre tome", "complément au nom du premier import"])
def test_a_file_name_in_conflict_is_refused(chain, name, tome, mode):
    """Un fichier d'exigences au nom d'un fichier d'un autre tome, ou un complément au nom du premier import de son tome,
    est rejeté avec un message qui demande de le renommer ; rien n'est importé.
    Exigence : NXV_IMPORT_REQ_061."""
    load(chain, requirement_row(R1), name="tome1.xlsx")
    load(chain, requirement_row(R2), mode="complement", name="plus.xlsx")
    with pytest.raises(ValueError, match="renommer"):
        load(chain, requirement_row(R3), tome=tome, mode=mode, name=name)
    assert len(chain.files.list()) == 2 and R3 not in {r["id"] for r in chain.requirements.requirements()}


def test_the_names_that_do_not_conflict(chain):
    """Réimporter un tome sous le même nom, ou compléter un tome sous le nom d'un de ses compléments, reste possible.
    Exigence : NXV_IMPORT_REQ_061."""
    load(chain, requirement_row(R1), name="tome1.xlsx")
    load(chain, requirement_row(R2), mode="complement", name="plus.xlsx")
    load(chain, requirement_row(R2), mode="complement", name="plus.xlsx")
    load(chain, requirement_row(R1), name="tome1.xlsx")
    assert [f["name"] for f in chain.files.list()] == ["tome1.xlsx"]


def test_replacing_a_tome(chain):
    """Un remplacement donne au tome exactement le fichier et retire les anciens fichiers.
    Exigences : NXV_IMPORT_REQ_019, NXV_IMPORT_REQ_027."""
    load(chain, requirement_row(R1), requirement_row(R2, "Ancien"), name="un.xlsx")
    summary = load(chain, requirement_row(R2, "Nouveau"), requirement_row(R3), name="deux.xlsx")
    assert {i: r["title"] for i, r in stored(chain).items()} == {R2: "Nouveau", R3: "Titre"}
    assert (summary["added"], summary["updated"], summary["removed"]) == (1, 1, 1)
    assert summary["removed_files"] == ["un.xlsx"]
    assert [f["name"] for f in chain.files.list()] == ["deux.xlsx"]


def test_completing_a_tome(chain):
    """Un complément ajoute et met à jour, sans rien retirer.
    Exigences : NXV_IMPORT_REQ_019, NXV_IMPORT_REQ_027."""
    load(chain, requirement_row(R1), requirement_row(R2, "Ancien"), name="un.xlsx")
    summary = load(chain, requirement_row(R2, "Nouveau"), requirement_row(R3), name="deux.xlsx", mode="complement")
    assert {i: r["title"] for i, r in stored(chain).items()} == {R1: "Titre", R2: "Nouveau", R3: "Titre"}
    assert (summary["added"], summary["updated"], summary["removed"]) == (1, 1, 0)
    assert len(chain.files.list()) == 2


def test_the_differences_are_shown_before_the_import(chain):
    """La liste à approuver donne les ajouts, chaque champ modifié et les retraits, sans rien enregistrer.
    Exigences : NXV_IMPORT_REQ_019, NXV_IMPORT_REQ_008."""
    load(chain, requirement_row(R1), requirement_row(R2))
    content = requirements_file(requirement_row(R2, validation="QUALIFIE", key="oui"), requirement_row(R3))
    diff = chain.requirements.analyse(content, tome="tome1", config=chain.config)["diff"]
    assert [r["id"] for r in diff["added"]] == [R3] and [r["id"] for r in diff["removed"]] == [R1]
    assert diff["updated"] == [{"id": R2, "changes": [
        {"field": "validation", "before": "à qualifier", "after": "qualifiée"},
        {"field": "is_key", "before": "non", "after": "oui"}]}]
    complement = chain.requirements.analyse(content, tome="tome1", mode="complement", config=chain.config)["diff"]
    assert complement["removed"] == [] and list(stored(chain)) == [R1, R2]


@pytest.mark.parametrize("tome, rows, mode", [("", [R1], "replace"), ("tome1", [], "replace"), ("tome1", [R1], "x")])
def test_an_incomplete_import_is_refused(chain, tome, rows, mode):
    """Sans tome, sans exigence ou avec un mode inconnu, rien n'est enregistré.
    Exigence : NXV_IMPORT_REQ_017."""
    with pytest.raises(ValueError):
        chain.requirements.import_requirements(tome, [{"id": i} for i in rows], mode)
    assert chain.requirements.requirements() == []


# --------------------------------------------------------------------------------------------- corrections à la main

def values(**fields):
    """Une exigence saisie dans la page."""
    return {"id": R2, "title": "Titre", "iadt": "T", "moc": "MOC4", "delegation": SYSTEM, "validation": "to_qualify",
            **fields}


def test_corrections_are_marked(chain):
    """Une exigence ajoutée ou modifiée est marquée ; enregistrée sans changement, elle ne l'est pas.
    Exigence : NXV_EXIG_REQ_006."""
    load(chain, requirement_row(R1))
    edit = lambda *args: chain.requirements.edit("tome1", *args, config=chain.config)
    edit("update", R1, values(id=R1))
    assert stored(chain)[R1]["manual"] is None
    edit("add", None, values())
    edit("update", R1, values(id=R1, title="Corrigé"))
    assert {i: (r["title"], r["manual"]) for i, r in stored(chain).items()} == \
        {R1: ("Corrigé", "modified"), R2: ("Titre", "added")}
    edit("update", R2, values(title="Repris"))
    assert stored(chain)[R2]["manual"] == "added"


def test_a_deleted_requirement_can_be_restored(chain):
    """Une exigence importée supprimée reste, barrée, et se rétablit ; entre-temps elle ne se modifie pas.
    Exigence : NXV_EXIG_REQ_006."""
    load(chain, requirement_row(R1))
    chain.requirements.edit("tome1", "delete", R1)
    assert stored(chain)[R1]["deleted"] is True
    with pytest.raises(ValueError, match="la rétablir"):
        chain.requirements.edit("tome1", "update", R1, values(id=R1, title="X"), chain.config)
    chain.requirements.edit("tome1", "restore", R1)
    assert stored(chain)[R1]["deleted"] is False


@pytest.mark.parametrize("fields, message", [
    ({"id": R1}, "existe déjà"), ({"id": "EXG-1"}, "hors du format"), ({"title": " "}, "pas de titre"),
    ({"iadt": ""}, "IADT vide"), ({"moc": ""}, "MOC vide"), ({"moc": "MOC7"}, "non attendu"),
    ({"delegation": ""}, "délégation vide"), ({"delegation": "INCONNUE"}, "absente de la configuration"),
])
def test_manual_input_follows_the_rules_of_the_import(chain, fields, message):
    """Une saisie contraire aux règles de l'import est refusée, en ajout comme en modification.
    Exigence : NXV_EXIG_REQ_009."""
    load(chain, requirement_row(R1))
    load(chain, requirement_row(R3), tome="tome2", name="b.xlsx")
    for action, old in (("add", None), ("update", R3)):
        with pytest.raises(ValueError, match=message):
            chain.requirements.edit("tome2", action, old, values(**fields), chain.config)
    assert list(stored(chain, "tome2")) == [R3] and stored(chain, "tome2")[R3]["manual"] is None


def test_a_replacement_overwrites_the_corrections(chain):
    """Un remplacement rend les valeurs du fichier ; les faits techniques restent.
    Exigences : NXV_EXIG_REQ_007, NXV_FT_REQ_005."""
    load(chain, requirement_row(R1), requirement_row(R3))
    fact = chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
    chain.faits.assign(R1, [fact])
    chain.faits.assign(R3, [fact])
    chain.requirements.edit("tome1", "update", R1, values(id=R1, title="Corrigé"), chain.config)
    chain.requirements.edit("tome1", "add", None, values(), chain.config)
    load(chain, requirement_row(R1))
    assert {i: (r["title"], r["manual"]) for i, r in stored(chain).items()} == {R1: ("Titre", None)}
    assert chain.faits.to_dict()["by_requirement"] == {R1: [fact]}


def test_a_complement_keeps_the_marks_of_the_others(chain):
    """Un complément qui ne cite pas une exigence corrigée à la main lui laisse sa valeur et sa marque.
    Exigences : NXV_EXIG_REQ_006, NXV_EXIG_REQ_007."""
    load(chain, requirement_row(R1))
    chain.requirements.edit("tome1", "update", R1, values(id=R1, title="Corrigé"), chain.config)
    load(chain, requirement_row(R3), mode="complement", name="b.xlsx")
    assert (stored(chain)[R1]["title"], stored(chain)[R1]["manual"]) == ("Corrigé", "modified")


def test_a_complement_keeps_a_deleted_requirement(chain):
    """Un complément qui ne cite pas une exigence supprimée à la main la laisse barrée, rétablissable.
    Exigences : NXV_EXIG_REQ_006, NXV_EXIG_REQ_010."""
    load(chain, requirement_row(R1), requirement_row(R2))
    chain.requirements.edit("tome1", "delete", R1)
    load(chain, requirement_row(R3), mode="complement", name="b.xlsx")
    assert R1 in stored(chain) and stored(chain)[R1]["deleted"] is True


def test_a_complement_overwrites_the_corrections_it_contains(chain):
    """Un complément rend les valeurs du fichier aux exigences qu'il contient, corrigées, ajoutées ou supprimées à la
    main ; il garde celle ajoutée à la main qu'il ne contient pas.
    Exigences : NXV_EXIG_REQ_006, NXV_EXIG_REQ_007."""
    load(chain, requirement_row(R1), requirement_row(R4))
    edit = lambda *args: chain.requirements.edit("tome1", *args, config=chain.config)
    edit("update", R1, values(id=R1, title="Corrigé"))
    edit("delete", R4)
    edit("add", None, values(title="Saisi"))
    edit("add", None, values(id=R3, title="Saisi"))
    summary = load(chain, *(requirement_row(r) for r in (R1, R2, R4)), mode="complement", name="b.xlsx")
    assert {i: (r["title"], r["manual"], r["deleted"]) for i, r in stored(chain).items()} == {
        R1: ("Titre", None, False), R2: ("Titre", None, False), R4: ("Titre", None, False),
        R3: ("Saisi", "added", False)}
    assert summary["total"] == 4


def test_a_deleted_requirement_keeps_its_facts(chain):
    """Une exigence supprimée garde ses faits techniques, mais ne compte plus dans les répartitions ni l'export.
    Exigence : NXV_EXIG_REQ_010."""
    load(chain, requirement_row(R1), requirement_row(R2))
    fact = chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")
    chain.faits.assign(R1, [fact])
    chain.requirements.edit("tome1", "delete", R1)
    assert chain.faits.to_dict()["by_requirement"] == {R1: [fact]}
    assert chain.requirements.distribution()[0]["count"] == 1
    assert exported(chain) == {SYSTEM: [R2]}


# ------------------------------------------------------------------------------------------------- répartitions, export

def test_a_technical_fact_puts_out_of_scope():
    """À qualifier avec un fait technique compte hors scope ; une exigence qualifiée le reste.
    Exigences : NXV_FT_REQ_006, NXV_FT_REQ_007."""
    assert effective_validation({"validation": "to_qualify", "facts": 1}) == "out_of_scope"
    assert effective_validation({"validation": "to_qualify", "facts": 0}) == "to_qualify"
    assert effective_validation({"validation": "qualified", "facts": 2}) == "qualified"


def shares(bars):
    """Des barres sous la forme {nom: {part: nombre}}."""
    return {b["name"]: {p["label"]: p["count"] for p in b["parts"]} for b in bars}


def test_shares_of_the_statistics_page(chain):
    """Répartition par tome, par plateforme et par IADT, les qualifiées et les hors scope ayant leur part.
    Exigences : NXV_STAT_REQ_011, NXV_STAT_REQ_013."""
    chain.add_requirements(R1, R2)
    chain.add_requirements(R3, tome="tome2", delegation="PLT1", validation="qualified")
    chain.add_requirements(R4, tome="tome2", validation="out_of_scope")
    assert [(d["tome"], d["count"], d["percent"]) for d in chain.requirements.distribution()] == \
        [("tome1", 2, 50.0), ("tome2", 2, 50.0)]
    assert shares(chain.requirements.delegation_shares()) == {"tome1": {"TOP": 2}, "tome2": {"PLT1": 1, "TOP": 1}}
    assert shares(chain.requirements.platform_shares()) == {"TOP": {"tome1": 2, "tome2": 1}, "PLT1": {"tome2": 1}}
    assert shares(chain.requirements.iadt_shares(["T"])) == \
        {"TOP": {"T": 2, "Hors scope": 1}, "PLT1": {"Qualifiée": 1}}


def exported(chain, **options):
    """Les ID de chaque feuille de l'export des exigences."""
    book = openpyxl.load_workbook(io.BytesIO(chain.requirements.export_by_platform(config=chain.config, **options)[1]))
    return {s.title: [row[0].value for row in s.iter_rows(min_row=2)] for s in book}


def test_the_export_has_one_sheet_per_platform(chain):
    """Une feuille par plateforme, par ordre alphabétique, les nombres à leur place ; le filtre de la page est suivi.
    Exigence : NXV_EXPORT_REQ_002."""
    chain.config.update({"platforms": [SYSTEM, *OTHER_PLATFORMS, "PLT10"]})
    for number, platform in ((R1, "TOP"), (R2, "PLT10"), (R3, "PLT2"), (R4, "TOP")):
        chain.add_requirements(number, delegation=platform)
    assert list(exported(chain)) == ["PLT2", "PLT10", "TOP"]
    assert exported(chain, keep={("tome1", R4)}) == {"TOP": [R4]}
    with pytest.raises(ValueError, match="aucune exigence"):
        chain.requirements.export_by_platform(keep=set())


def test_the_export_is_laid_out(chain):
    """En-tête figé avec filtre, hors scope en orange clair, qualifiées en vert clair, texte jamais pris en formule.
    Exigences : NXV_EXPORT_REQ_003, NXV_EXPORT_REQ_004, NXV_EXPORT_REQ_008."""
    chain.add_requirements(R1, title="=1+1")
    chain.add_requirements(R2, validation="qualified")
    chain.add_requirements(R3, validation="out_of_scope")
    sheet = openpyxl.load_workbook(io.BytesIO(chain.requirements.export_by_platform(config=chain.config)[1]))["TOP"]
    assert sheet.freeze_panes == "A2" and sheet.auto_filter.ref == sheet.dimensions
    assert sheet["B2"].value == "=1+1" and sheet["B2"].data_type == "s"
    assert sheet["A2"].fill.fill_type is None
    assert [sheet[cell].fill.fgColor.rgb[-6:] for cell in ("A3", "A4")] == \
        [excel(chain.config, state, row=True)[0] for state in ("qualified", "partial")]


def test_the_export_shows_the_severity_of_the_facts(chain):
    """Les faits techniques d'une exigence sont écrits avec leur sévérité, dans une cellule à la couleur de la plus
    forte : celle de l'échec pour Bloquant, de PARTIEL pour Majeur, d'Incomplet pour Mineur ; dans le jeu pour
    daltoniens, la couleur de l'état elle-même.
    Exigence : NXV_FT_REQ_010."""
    chain.add_requirements(R1, R2, R3)
    facts = {R1: [{"number": "FT-1", "severity": "mineur"}, {"number": "FT-2", "severity": "bloquant"}],
             R2: [{"number": "FT-3", "severity": "majeur"}, {"number": "FT-4", "severity": "mineur"}],
             R3: [{"number": "FT-5", "severity": "mineur"}]}
    for color_set in ("normal", "daltonian"):
        chain.config.set("color_set", color_set)
        sheet = openpyxl.load_workbook(io.BytesIO(chain.requirements.export_by_platform(facts, chain.config)[1]))["TOP"]
        column = [c.value for c in sheet[1]].index("Faits techniques") + 1
        cells = [sheet.cell(line, column) for line in (2, 3, 4)]
        assert [c.value for c in cells] == ["FT-1 (Mineur), FT-2 (Bloquant)", "FT-3 (Majeur), FT-4 (Mineur)",
                                            "FT-5 (Mineur)"]
        assert [(c.fill.fgColor.rgb[-6:], c.font.color.rgb[-6:]) for c in cells] == \
            [excel(chain.config, state) for state in ("failed", "partial", "incomplete")]


def test_sheet_titles_are_valid_and_distinct():
    """Un nom de feuille n'a ni caractère interdit, ni plus de 31 caractères, ni double."""
    taken = set()
    assert sheet_title("A/B", taken) == "A_B"
    assert sheet_title("a_b", taken) == "a_b (2)"
    assert len(sheet_title("x" * 40, taken)) == 31


def test_removing_a_file_or_a_tome(chain):
    """Les exigences d'un fichier, ou d'un tome, se retirent seules.
    Exigence : NXV_IMPORT_REQ_053."""
    first = load(chain, requirement_row(R1))["file_id"]
    load(chain, requirement_row(R2), mode="complement", name="b.xlsx")
    assert chain.requirements.linked_to_file(first) == {"tome1": 1}
    assert chain.requirements.remove_file(first) == {"tome1": 1} and list(stored(chain)) == [R2]
    assert chain.requirements.remove_tome("tome1") is True
    assert chain.requirements.remove_tome("tome1") is False and chain.requirements.tomes() == []
