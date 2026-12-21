"""Tests de installer/migrations.py : une base en 1.5 passe en 1.6 sans rien perdre, ou reste telle quelle.

La base 1.5 est reconstruite d'après le schéma livré, sans ce que la 1.6 ajoute : elle ne dépend d'aucun fichier du
poste.
Exigence : NXV_CONC_REQ_033.
"""
import importlib
import json
import re
import sqlite3
from pathlib import Path

import pytest

from configuration import Configuration
from couleurs import DEFAULT_STATES
from nexus_db import CONFIG_NAME, DATABASE_NAME, SCHEMA_PATH, NexusDatabase

SCHEMA = SCHEMA_PATH.read_text(encoding="utf-8")


def schema_1_5():
    """Le schéma de la 1.5 : sans justificatifs, ni file_id des faits techniques, ni clé, ni spéciale."""
    text = re.sub(r"CREATE TABLE IF NOT EXISTS justificatifs \(.*?\n\);\n", "", SCHEMA, flags=re.S)
    for pattern in (r",\n    file_id INTEGER REFERENCES files \(id\) ON DELETE CASCADE "
                    r"  -- Fichier d'où il vient[^\n]*",
                    r"    file_id INTEGER REFERENCES files \(id\) ON DELETE CASCADE, "
                    r" -- Fichier qui les associe[^\n]*\n",
                    r"    is_key INTEGER[^\n]*\n", r"    is_special INTEGER[^\n]*\n", r", 'justif', 'ft'"):
        text, count = re.subn(pattern, "", text)
        assert count == 1, pattern
    return text


@pytest.fixture
def migrations(monkeypatch):
    """Le module de migration de l'installeur."""
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parent.parent / "installer"))
    return importlib.import_module("migrations")


@pytest.fixture
def old_base(tmp_path):
    """Une base 1.5 avec une exigence, son fichier et un fait technique, et son config.json ; renvoie son chemin."""
    path = tmp_path / DATABASE_NAME
    db = sqlite3.connect(path)
    db.executescript(schema_1_5())
    db.executescript("""
        INSERT INTO meta VALUES ('schema_version', '1.5'), ('next_file_id', '8');
        INSERT INTO list_tomes (id, name) VALUES (1, 'tome1');
        INSERT INTO files (id, source, name, stored_name, tome_id)
            VALUES (7, 'requirements', 'e.xlsx', '0007_e.xlsx', 1);
        INSERT INTO requirements (id, req_id, file_id, tome_id, title, validation)
            VALUES (3, 'SSS_REQ_1', 7, 1, 'Titre', 'to_qualify');
        INSERT INTO faits_techniques (id, number, title) VALUES (5, 'FT-1', 'Panne');
        INSERT INTO exi_ft (requirement_id, fait_id) VALUES (3, 5);""")
    db.close()
    (tmp_path / CONFIG_NAME).write_text(json.dumps({"general": {"release": "A"}, "requirements": {
        "headers_requirements": {"N°": "id"}}}), encoding="utf-8")
    return path


def definition(db, table):
    """Les colonnes et les liens d'une table, et ce qu'elle accepte."""
    parts = ("table_info", "foreign_key_list", "index_list")
    return [db.execute(f"PRAGMA {what}({table})").fetchall() for what in parts]


def test_a_1_5_base_becomes_the_base_of_the_program(migrations, old_base, tmp_path):
    """La base migrée a la définition d'une base neuve, ses lignes et leurs numéros ; les faits techniques déjà saisis
    n'ont pas de fichier ; les réglages nouveaux sont écrits sans toucher aux autres.
    Exigences : NXV_CONC_REQ_024, NXV_INSTALL_REQ_014, NXV_INSTALL_REQ_023."""
    assert migrations.upgrade(old_base, SCHEMA) == [("1.5", "1.6")]
    assert migrations.upgrade(old_base, SCHEMA) == []
    db, fresh = sqlite3.connect(old_base), sqlite3.connect(":memory:")
    fresh.executescript(SCHEMA)
    for table in ("files", "faits_techniques", "exi_ft", "justificatifs"):
        assert definition(db, table) == definition(fresh, table), table
    assert db.execute("SELECT id, req_id, file_id, is_key, is_special FROM requirements").fetchall() == \
        [(3, "SSS_REQ_1", 7, 0, 0)]
    assert db.execute("SELECT id, number, title, file_id FROM faits_techniques").fetchall() == \
        [(5, "FT-1", "Panne", None)]
    assert db.execute("SELECT requirement_id, fait_id, file_id FROM exi_ft").fetchall() == [(3, 5, None)]
    db.execute("INSERT INTO files (source, name, stored_name) VALUES ('justif', 'j.xlsx', 'j.xlsx')")
    db.close()
    config = json.loads((tmp_path / CONFIG_NAME).read_text(encoding="utf-8"))
    assert config["requirements"]["headers_requirements"] == {"N°": "id", "Clé": "is_key", "Spéciale": "is_special"}
    assert config["general"] == {"release": "A", "use_faits": True, "use_justifs": True}
    assert config["justificatifs"]["folder"] == "justificatifs" and "headers_faits" in config["faits_techniques"]


def test_the_colours_of_a_post_are_kept(migrations, old_base, tmp_path):
    """Les couleurs des exigences qualifiées et hors scope réglées en 1.5 deviennent celles du jeu normal ; les autres
    couleurs sont celles par défaut. Un config.json sans ces réglages n'est pas touché.
    Exigences : NXV_INSTALL_REQ_023, NXV_CONF_REQ_020."""
    path = tmp_path / CONFIG_NAME
    config = json.loads(path.read_text(encoding="utf-8"))
    config["general"].update({"qualified_color": "#a8e281", "out_of_scope_color": "#2f3540"})
    path.write_text(json.dumps(config), encoding="utf-8")
    migrations.upgrade(old_base, SCHEMA)
    config = json.loads(path.read_text(encoding="utf-8"))
    assert not {"qualified_color", "out_of_scope_color"} & set(config["general"])
    assert config["couleurs"]["state_colors_normal"] == \
        {**DEFAULT_STATES["normal"], "qualified": "#a8e281", "out_of_scope": "#2f3540"}
    assert config["couleurs"]["state_colors_daltonian"] == DEFAULT_STATES["daltonian"]
    assert not migrations.move_ended_colors(tmp_path) and not migrations.move_ended_colors(tmp_path / "absent")


def test_the_migrated_settings_are_the_default_ones(migrations, tmp_path):
    """Les réglages écrits par la migration sont les valeurs par défaut du programme.
    Exigence : NXV_INSTALL_REQ_023."""
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    Configuration(tmp_path / CONFIG_NAME, database=sql)
    sql.close()
    written = json.loads((tmp_path / CONFIG_NAME).read_text(encoding="utf-8"))
    for part, values in migrations.SETTINGS_1_6.items():
        assert {name: written[part].get(name) for name in values} == values


def test_a_failed_migration_changes_nothing(migrations, old_base):
    """Un lien cassé arrête la migration : la base reste en 1.5, telle qu'avant.
    Exigence : NXV_CONC_REQ_024."""
    db = sqlite3.connect(old_base)
    db.execute("INSERT INTO exi_ft (requirement_id, fait_id) VALUES (99, 5)")
    db.commit()
    before = list(db.iterdump())
    with pytest.raises(ValueError, match="lien"):
        migrations.upgrade(old_base, SCHEMA)
    assert list(db.iterdump()) == before
    db.close()
