#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de configuration.py : les réglages, leurs contrôles et leur enregistrement.

Exigence : NXV_CONC_REQ_033.
"""
import json
import re

import pytest

from chain import OTHER_PLATFORMS, SYSTEM, Chain, planned_gap
from donnees.configuration import (BASE_ID_LOCK, DEFAULT_CONFIG, REFERENTIALS, Configuration, creation_problems,
                                   creation_values, fold, header_column, match_header, method_platform, plural,
                                   storage_path)

R1 = "SSS_COM_REQ_1"


def saved(chain):
    """Le contenu de config.json sur le disque."""
    return json.loads(chain.config.path.read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------ petits outils

def test_fold_ignores_case_accents_and_spaces():
    """« Délégation » et «  DELEGATION » se comparent égales."""
    assert fold("  Délé  GATION ") == "dele gation"
    assert fold(None) == ""


@pytest.mark.parametrize("count, text", [(0, "0 ligne"), (1, "1 ligne"), (2, "2 lignes")])
def test_plural_follows_french(count, text):
    """Le pluriel commence à deux."""
    assert plural(count, "ligne") == text


def test_method_platform_reads_the_brackets():
    """« V&V [TOP] : ... » nomme la plateforme ; une autre méthode n'en nomme pas."""
    assert method_platform("V&V [TOP] : essai") == "TOP"
    assert method_platform("Essai sur TOP") is None


def test_headers_are_found_in_any_order():
    """Les colonnes sont trouvées par leur texte, où qu'elles soient, une cellule égale passant d'abord.
    Exigences : NXV_IMPORT_REQ_013, NXV_IMPORT_REQ_015, NXV_CONF_REQ_011."""
    cells = ["En trop", "TITRE de l'exigence", "Specification releases", "id"]
    cols, missing = match_header(cells, {"ID": "id", "Titre": "title", "Specification releases": "releases"})
    assert (cols, missing) == ({"id": 3, "title": 1, "releases": 2}, [])
    assert match_header(["ID"], {"ID": "id", "Titre": "title"}) == ({"id": 0}, ["Titre"])
    assert header_column(["Validation"], "ID") is None


# --------------------------------------------------------------------------------------------- création et valeurs

def test_the_default_file_matches_the_program():
    """config_default.json a exactement les réglages du programme, options cochées, release et plateforme vides.
    Exigence : NXV_CONF_REQ_014."""
    assert creation_problems() == []


def test_creation_problems_name_what_is_wrong(tmp_path):
    """Un fichier de création faux est signalé : réglage inconnu, manquants, type, option à false, release ou
    identifiant de base rempli.
    Exigences : NXV_CONF_REQ_014, NXV_CONF_REQ_031."""
    path = tmp_path / "config_default.json"
    path.write_text(json.dumps({"general": {"release": "A", "server_port": "8000", "use_moc": False, "inconnu": 1}}),
                    encoding="utf-8")
    text = "\n".join(creation_problems(path))
    for expected in ("inconnus", "general.inconnu", "manquants", "server_port : str", "use_moc", "release doit être"):
        assert expected in text
    path.write_text(json.dumps({"general": {"base_id": "0b6f"}}), encoding="utf-8")
    assert "base_id doit être vide" in "\n".join(creation_problems(path))


def test_a_new_install_writes_every_setting(chain):
    """Le fichier est à côté de la base et contient chaque réglage, mais aucun référentiel.
    Exigences : NXV_CONF_REQ_004, NXV_CONC_REQ_025."""
    assert chain.config.path.parent == chain.sql.path.parent
    written = saved(chain)
    assert written["general"]["release"] == "A"
    assert written["requirements"]["folder"] == "exigences"
    assert not set(REFERENTIALS) & (set(written) | {k for part in written.values() for k in part})


def test_settings_survive_a_restart(chain):
    """Un réglage enregistré est retrouvé à la lecture suivante.
    Exigence : NXV_CONF_REQ_004."""
    chain.config.update({"slogan": "Autre", "requirements_show_iadt": False})
    again = Configuration(chain.config.path, database=chain.sql)
    assert again.get("slogan") == "Autre" and again.get("requirements_show_iadt") is False


def test_get_returns_a_copy(chain):
    """Changer la valeur reçue ne change pas le réglage."""
    chain.config.get("headers_plan").clear()
    assert chain.config.get("headers_plan") == DEFAULT_CONFIG["headers_plan"]
    assert chain.config.get("absent", 3) == 3
    with pytest.raises(KeyError):
        chain.config.get("absent")


# ----------------------------------------------------------------------------------------------------------- contrôles

@pytest.mark.parametrize("values, message", [
    ({"server_port": 0}, "entre 1 et 65535"),
    ({"server_port": 65536}, "entre 1 et 65535"),
    ({"server_port": "8000"}, "type int"),
    ({"chart_max_parts": 1}, "entre 2 et 15"),
    ({"chart_max_parts": 16}, "entre 2 et 15"),
    ({"chart_max_parts_platforms": 1}, "entre 2 et 15"),
    ({"chart_max_parts_platforms": 16}, "entre 2 et 15"),
    ({"requirement_regex": "("}, "expression régulière invalide"),
    ({"requirements_folder": "a/b"}, "nom de dossier invalide"),
    ({"requirements_folder": "plans"}, "son propre sous-dossier"),
    ({"test_tag": "a b"}, "balise"),
    ({"release": "A B"}, "nom de release invalide"),
    ({"color_set": "autre"}, "jeu de couleurs inconnu"),
    ({"state_colors_normal": {"passed": "vert"}}, "couleur invalide"),
    ({"state_colors_daltonian": {"autre": "#112233"}}, "état inconnu"),
    ({"palette_normal": ["#112233"]}, "15 couleurs attendues"),
    ({"palette_daltonian": ["vert"] * 15}, "couleur invalide"),
    ({"colors": {"platforms": {SYSTEM: "vert"}}}, "couleur invalide"),
    ({"evolution_months": 5}, "période invalide"),
    ({"platforms": ["P", "p"]}, "en double"),
    ({"iadt": {"t": "", "T": ""}}, "en double"),
    ({"headers_plan": {"Exigence": "exigence"}}, "doit apparaître une fois"),
    ({"headers_stdhl": {"Exigences associées": "autre"}}, "champ inconnu"),
    ({"iadt_moc_rules": {"T": []}}, "au moins un MOC"),
    ({"iadt_moc_rules": {"T": ["MOC1"], "t": ["MOC2"]}}, "règle en double"),
])
def test_an_invalid_setting_refuses_the_whole_save(chain, values, message):
    """Un réglage invalide est refusé avec un message, et les autres réglages envoyés avec lui ne sont pas enregistrés.
    Exigences : NXV_CONF_REQ_004, NXV_CONF_REQ_008, NXV_CONF_REQ_009, NXV_CONF_REQ_011, NXV_CONF_REQ_013,
    NXV_CONF_REQ_019, NXV_CONF_REQ_020, NXV_CONF_REQ_021, NXV_CONF_REQ_023, NXV_IMPORT_REQ_016."""
    before = chain.config.path.read_bytes()
    with pytest.raises(ValueError, match=message):
        chain.config.update({"slogan": "Autre", **values})
    assert chain.config.path.read_bytes() == before
    assert chain.config.get("slogan") == DEFAULT_CONFIG["slogan"]


@pytest.mark.parametrize("name", ["chart_max_parts", "chart_max_parts_platforms"])
@pytest.mark.parametrize("value", [2, 15])
def test_the_bounds_of_the_chart_parts_are_accepted(chain, name, value):
    """2 et 15 parts sont acceptées.
    Exigence : NXV_CONF_REQ_019."""
    chain.config.update({name: value})
    assert saved(chain)["general"][name] == value


def test_codes_are_kept_in_capitals(chain):
    """Les codes IADT, MOC et les règles sont mis en majuscules, la release aussi.
    Exigences : NXV_CONF_REQ_007, NXV_CONF_REQ_008."""
    chain.config.update({"iadt": {"t": "Essai"}, "iadt_moc_rules": {"t": ["moc4", "MOC4"]}, "release": "b"})
    assert chain.config.get("iadt") == {"T": "Essai"}
    assert chain.config.get("iadt_moc_rules") == {"T": ["MOC4"]}
    assert chain.config.get("release") == "B"


# -------------------------------------------------------------------------------------- release, plateforme, processus

def test_the_release_is_locked_once_a_file_is_loaded(chain):
    """La release se change tant qu'aucun fichier n'est importé, plus ensuite ; elle est celle de chaque fichier.
    Exigences : NXV_CONF_REQ_028, NXV_GEN_REQ_006."""
    chain.config.update({"release": "B"})
    record = chain.files.add("plan", "plan.docx", b"x")
    assert record["releases"] == ["B"]
    with pytest.raises(ValueError, match="aucun fichier"):
        chain.config.update({"release": "C"})
    chain.config.update({"release": "B", "slogan": "Autre"})   # la même release : pas un changement
    assert chain.config.get("release") == "B"


def test_the_system_platform_is_proposed_from_the_delegations(chain):
    """Les plateformes proposées sont celles des exigences importées, une exigence supprimée ne comptant pas.
    Exigence : NXV_CONF_REQ_006."""
    assert chain.config.system_platforms() == []
    chain.add_requirements(R1, delegation=OTHER_PLATFORMS[0])
    chain.add_requirements("SSS_COM_REQ_2", tome="tome2")
    assert chain.config.system_platforms() == [SYSTEM, OTHER_PLATFORMS[0]]
    chain.requirements.edit("tome2", "delete", "SSS_COM_REQ_2")
    assert chain.config.system_platforms() == [OTHER_PLATFORMS[0]]


@planned_gap(8, "NXV_CONF_REQ_006", "une plateforme sans exigence déléguée est acceptée")
def test_another_system_platform_is_refused(chain):
    """Une plateforme à laquelle aucune exigence n'est déléguée est refusée.
    Exigence : NXV_CONF_REQ_006."""
    chain.add_requirements(R1)
    refused = False
    try:
        chain.config.update({"system_platform": OTHER_PLATFORMS[0]})
    except ValueError:
        refused = True
    assert refused


def test_the_system_platform_follows_a_renaming(chain):
    """La plateforme de niveau système renommée le reste, et ses exigences la suivent.
    Exigence : NXV_CONF_REQ_006."""
    chain.add_requirements(R1)
    chain.config.update({"renames": {"platforms": {SYSTEM: "TOP2"}}, "platforms": ["TOP2", *OTHER_PLATFORMS]})
    assert chain.config.get("system_platform") == "TOP2"
    assert chain.requirements.requirements()[0]["delegation"] == "TOP2"


def test_renamed_codes_keep_their_rules(chain):
    """Un IADT ou un MOC renommé l'est aussi dans les règles IADT / MOC.
    Exigence : NXV_CONF_REQ_008."""
    chain.config.update({"renames": {"iadt": {"T": "E"}, "mocs": {"MOC4": "MOCX"}}})
    assert chain.config.get("iadt_moc_rules")["E"] == ["MOCX"]
    assert "T" not in chain.config.get("iadt_moc_rules")


@pytest.mark.parametrize("values", [
    {"iadt_moc_rules": {"A": ["MOC2"], "I": ["MOC7"], "T": ["MOC4"]}},
    {"iadt": {"A": "", "D": "", "I": "", "T": "", "X": "Autre"}},
])
def test_every_iadt_needs_an_expected_moc(chain, values):
    """Quand le MOC est utilisé, un IADT sans MOC attendu (règle retirée, IADT ajouté sans règle) refuse
    l'enregistrement.
    Exigence : NXV_IMPORT_REQ_065."""
    before = chain.config.path.read_bytes()
    with pytest.raises(ValueError, match="chaque IADT doit avoir au moins un MOC attendu"):
        chain.config.update(values)
    assert chain.config.path.read_bytes() == before


def test_without_moc_an_iadt_needs_no_rule(chain):
    """Sans MOC utilisé, les règles ne sont pas exigées ; le MOC ne revient qu'avec une règle par IADT.
    Exigence : NXV_IMPORT_REQ_065."""
    chain.config.update({"use_moc": False, "iadt": {"A": "", "D": "", "I": "", "T": "", "X": "Autre"}})
    with pytest.raises(ValueError, match="sans règle : X"):
        chain.config.update({"use_moc": True})
    chain.config.update({"use_moc": True, "iadt_moc_rules": {**chain.config.get("iadt_moc_rules"), "X": ["MOC1"]}})
    assert chain.config.get("use_moc")


def test_an_older_configuration_does_not_block_other_settings(chain):
    """Un réglage sans rapport avec le MOC s'enregistre même si une configuration ancienne a un IADT sans règle.
    Exigence : NXV_IMPORT_REQ_065."""
    chain.config.update({"use_moc": False, "iadt": {"A": "", "D": "", "I": "", "T": "", "X": "Autre"}})
    chain.config._values["use_moc"] = True   # configuration écrite avant la règle
    chain.config.update({"slogan": "Autre"})
    assert chain.config.get("slogan") == "Autre"


def test_moc_cannot_come_back_once_requirements_are_loaded(chain):
    """Le MOC peut cesser d'être utilisé à tout moment, mais ne revient que sans exigence.
    Exigence : NXV_PROCESS_REQ_005."""
    chain.add_requirements(R1)
    chain.config.update({"use_moc": False})
    with pytest.raises(ValueError, match="MOC"):
        chain.config.update({"use_moc": True})
    chain.requirements.remove_tome("tome1")
    chain.config.update({"use_moc": True})
    assert chain.config.get("use_moc") is True


# ------------------------------------------------------------------------------------------------- fichier invalide

@pytest.mark.parametrize("content", ["{ pas du JSON", "[1, 2]", '{"general": {"server_port": 0}}'])
def test_an_invalid_file_is_reported_and_left_untouched(chain, content):
    """Un fichier illisible ou invalide est signalé et n'est pas écrasé.
    Exigence : NXV_CONF_REQ_015."""
    chain.config.path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        Configuration(chain.config.path, database=chain.sql)
    assert chain.config.path.read_text(encoding="utf-8") == content


@planned_gap(8, "NXV_CONF_REQ_015", "un fichier absent à côté d'une base existante est recréé sans rien dire")
def test_a_missing_file_is_reported(chain):
    """Un fichier absent à côté d'une base existante est signalé.
    Exigence : NXV_CONF_REQ_015."""
    chain.config.path.unlink()
    reported = False
    try:
        Configuration(chain.config.path, database=chain.sql)
    except ValueError:
        reported = True
    assert reported


def test_obsolete_settings_leave_the_file(chain):
    """Un réglage retiré du programme disparaît du fichier à la lecture.
    Exigence : NXV_INSTALL_REQ_023."""
    content = saved(chain)
    content["general"]["skip_unknown_req"] = True
    chain.config.path.write_text(json.dumps(content), encoding="utf-8")
    Configuration(chain.config.path, database=chain.sql)
    assert "skip_unknown_req" not in saved(chain)["general"]


def test_the_storage_folder_is_relative_or_absolute(chain, tmp_path):
    """Le dossier des fichiers importés est pris à côté de la base, ou tel quel s'il est absolu.
    Exigence : NXV_CONF_REQ_013."""
    assert storage_path(chain.config, tmp_path) == tmp_path.resolve()
    chain.config.update({"storage_dir": "copies"})
    assert storage_path(chain.config, tmp_path) == (tmp_path / "copies").resolve()
    chain.config.update({"storage_dir": str(tmp_path / "ailleurs")})
    assert storage_path(chain.config, "autre") == (tmp_path / "ailleurs").resolve()


def test_find_platform_takes_the_longest_name(chain):
    """Une méthode est rattachée à la plateforme entre crochets, sinon au plus long nom qui la commence."""
    chain.config.update({"platforms": [SYSTEM, "TOP 2"], "system_platform": SYSTEM})
    assert chain.config.find_platform("V&V [top] : essai") == SYSTEM
    assert chain.config.find_platform("TOP 2 : essai") == "TOP 2"
    assert chain.config.find_platform("TOPAZE") is None
    assert chain.config.is_platform("top") and not chain.config.is_platform("PLT1")


# ------------------------------------------------------------------------------------------- réglages de la 1.8.0

UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")


def test_a_new_base_gets_its_identifier_and_the_new_settings(chain, tmp_path):
    """La configuration d'une base neuve reçoit un identifiant unique, écrit dans config.json ; la colonne du fichier
    STDHL est masquée, la courbe des faits techniques est le total (interrupteur « Par sévérité » sur non), et l'option
    « Ignorer les STDHL sans fiche » a la valeur du fichier de configuration par défaut.
    Exigences : NXV_CONF_REQ_031, NXV_STDHL_REQ_003, NXV_EVOL_REQ_009, NXV_IMPORT_REQ_076, NXV_CONF_REQ_014."""
    identifier = chain.config.get("base_id")
    assert UUID.fullmatch(identifier) and saved(chain)["general"]["base_id"] == identifier
    assert saved(chain)["stdhl"]["hide_file"] is True and saved(chain)["evolution"]["ft_total"] is True
    assert chain.config.get("stdhl_skip_no_fiche") is creation_values()["stdhl_skip_no_fiche"]
    other = Chain(tmp_path / "autre")
    try:
        assert UUID.fullmatch(other.config.get("base_id")) and other.config.get("base_id") != identifier
    finally:
        other.close()
    assert Configuration(chain.config.path, database=chain.sql).get("base_id") == identifier


def test_the_identifier_of_a_base_cannot_be_changed(chain):
    """Modifier l'identifiant de la base par la configuration est refusé avec un message ; l'identifiant ne change
    pas. Le renvoyer tel quel avec les autres réglages est accepté.
    Exigence : NXV_CONF_REQ_031."""
    identifier = chain.config.get("base_id")
    with pytest.raises(ValueError, match=BASE_ID_LOCK):
        chain.config.update({"base_id": "autre", "slogan": "Autre"})
    assert chain.config.get("base_id") == identifier and saved(chain)["general"]["base_id"] == identifier
    assert chain.config.get("slogan") != "Autre"
    chain.config.update({"base_id": identifier, "slogan": "Autre"})
    assert chain.config.get("slogan") == "Autre"
