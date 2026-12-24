#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de programme/migrations.py : une base en 1.5 passe en 1.7 sans rien perdre, ou reste telle quelle ; la 1.6
passe en 1.7 en renommant son journal.

La base 1.5 est reconstruite d'après le schéma livré, sans ce que la 1.6 ajoute : elle ne dépend d'aucun fichier du
poste.
Exigence : NXV_CONC_REQ_033.
"""
import importlib
import json
import re
import sqlite3
from contextlib import closing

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
def migrations():
    """Le module des migrations, dans le programme."""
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
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_023."""
    assert migrations.upgrade(old_base, SCHEMA) == [("1.5", "1.6"), ("1.6", "1.7")]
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
    fresh.close()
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


def test_a_1_6_0_post_is_brought_to_1_6_1(migrations, tmp_path):
    """Depuis la 1.6.1, un camembert a 15 parts au plus et les palettes ont 15 couleurs : une valeur plus grande est
    ramenée à 15, une plus petite gardée ; une palette de 10 couleurs, réglées ou non sur le poste, reçoit les 5 couleurs
    par défaut ajoutées. Rien n'est écrit quand tout va bien ou sans config.json. Le programme lit le résultat.
    Exigences : NXV_INSTALL_REQ_023, NXV_CONF_REQ_019, NXV_CONF_REQ_023."""
    from configuration import CHART_MAX_PARTS
    from couleurs import DEFAULT_PALETTES
    assert migrations.CHART_MAX_PARTS_1_6_1 == CHART_MAX_PARTS
    path = tmp_path / CONFIG_NAME
    mine = ["#123456"] * 10
    path.write_text(json.dumps({"general": {"chart_max_parts": 6, "chart_max_parts_platforms": 20},
                                "couleurs": {"palette_normal": mine,
                                             "palette_daltonian": DEFAULT_PALETTES["daltonian"][:10]}}),
                    encoding="utf-8")
    assert migrations.update_1_6_1(tmp_path) == ["config.json : chart_max_parts_platforms 20 → 15",
                                                 "config.json : palette_normal complétée à 15 couleurs",
                                                 "config.json : palette_daltonian complétée à 15 couleurs"]
    config = json.loads(path.read_text(encoding="utf-8"))
    assert config["general"] == {"chart_max_parts": 6, "chart_max_parts_platforms": 15}
    assert config["couleurs"]["palette_normal"] == mine + DEFAULT_PALETTES["normal"][10:]
    assert config["couleurs"]["palette_daltonian"] == DEFAULT_PALETTES["daltonian"]
    assert not migrations.update_1_6_1(tmp_path)
    assert not migrations.update_1_6_1(tmp_path / "absent")
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    assert Configuration(path, database=sql).get("palette_normal")[:10] == mine
    sql.close()


def test_the_duplicate_colours_of_1_6_0_are_corrected_once(migrations, tmp_path):
    """Au passage de la 1.6.0 à la 1.6.1, une valeur de référentiel qui reprend une couleur de la palette déjà portée
    (au-delà de la dixième en 1.6.0) reçoit la première couleur libre de la palette de 15 couleurs ; la première valeur
    qui la porte la garde, et une couleur choisie hors de la palette n'est pas touchée. Rien ne change ensuite, même si
    une couleur est de nouveau en double.
    Exigences : NXV_INSTALL_REQ_023, NXV_CONF_REQ_023."""
    from couleurs import DEFAULT_PALETTES
    old, palette = DEFAULT_PALETTES["normal"][:10], DEFAULT_PALETTES["normal"]
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    names = [f"P{i}" for i in range(1, 15)]
    sql.set("platforms", names)
    sql.close()
    given = [*old, old[0], old[1], "#123456", "#123456"]          # ce que la 1.6.0 a donné, puis deux choix du poste
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as db, db:
        db.executemany("UPDATE list_plateformes SET color = ? WHERE name = ?", list(zip(given, names)))
    path = tmp_path / CONFIG_NAME
    path.write_text(json.dumps({"couleurs": {"palette_normal": old}}), encoding="utf-8")
    changes = migrations.update_1_6_1(tmp_path)
    assert changes == ["config.json : palette_normal complétée à 15 couleurs",
                       f"list_plateformes « P11 » : couleur {old[0].lower()} → {palette[10]} (en double)",
                       f"list_plateformes « P12 » : couleur {old[1].lower()} → {palette[11]} (en double)"]
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    assert list(sql.colors("platforms").values()) == [*old, palette[10], palette[11], "#123456", "#123456"]
    sql.close()
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as db, db:
        db.execute("UPDATE list_plateformes SET color = ? WHERE name = 'P13'", (old[2],))
    assert migrations.update_1_6_1(tmp_path) == []
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    assert sql.colors("platforms")["P13"] == old[2]
    sql.close()


def test_a_failed_migration_changes_nothing(migrations, old_base):
    """Un lien cassé arrête la migration : la base reste en 1.5, telle qu'avant.
    Exigence : NXV_CONF_REQ_026."""
    db = sqlite3.connect(old_base)
    db.execute("INSERT INTO exi_ft (requirement_id, fait_id) VALUES (99, 5)")
    db.commit()
    before = list(db.iterdump())
    with pytest.raises(ValueError, match="lien"):
        migrations.upgrade(old_base, SCHEMA)
    assert list(db.iterdump()) == before
    db.close()


def test_the_journal_of_a_1_6_base_becomes_base_log(migrations, tmp_path):
    """La migration 1.6 -> 1.7 renomme nexus-v.log et ses tranches en base.log ; une tranche dont le nouveau nom existe
    déjà garde son ancien nom. Rien d'autre ne change dans la base.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_031."""
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    sql.close()
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as db, db:
        db.execute("UPDATE meta SET value = '1.6' WHERE key = 'schema_version'")
    for name in ("nexus-v.log", "nexus-v.log.1", "nexus-v.log.2", "base.log.2"):
        (tmp_path / name).write_text(name, encoding="utf-8")
    assert migrations.upgrade(tmp_path / DATABASE_NAME, SCHEMA) == [("1.6", "1.7")]
    assert sorted(p.name for p in tmp_path.glob("*.log*")) == ["base.log", "base.log.1", "base.log.2", "nexus-v.log.2"]
    assert (tmp_path / "base.log.1").read_text(encoding="utf-8") == "nexus-v.log.1"
    assert (tmp_path / "base.log.2").read_text(encoding="utf-8") == "base.log.2"
    assert migrations.stored_version(tmp_path / DATABASE_NAME) == "1.7"


@pytest.mark.parametrize("version, cause", [("1.3", "plus ancienne version que ce programme sait migrer (1.4)"),
                                            ("9.0", "plus récente que ce programme")])
def test_a_base_that_cannot_be_migrated_is_refused_untouched(migrations, tmp_path, version, cause):
    """Une base antérieure à la plus ancienne version migrable, ou plus récente que le programme, est refusée avec la
    cause, sans être changée.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    assert migrations.OLDEST == "1.4"
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    sql.close()
    with closing(sqlite3.connect(tmp_path / DATABASE_NAME)) as db, db:
        db.execute("UPDATE meta SET value = ? WHERE key = 'schema_version'", (version,))
    before = (tmp_path / DATABASE_NAME).read_bytes()
    with pytest.raises(ValueError, match=re.escape(cause)):
        migrations.upgrade(tmp_path / DATABASE_NAME, SCHEMA)
    assert (tmp_path / DATABASE_NAME).read_bytes() == before
    assert migrations.planned_steps(version, "1.7") == []
    assert migrations.planned_steps("1.4", "1.7") == [("1.4", "1.5"), ("1.5", "1.6"), ("1.6", "1.7")]
