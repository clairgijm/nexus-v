#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de programme/donnees/ouverture.py et de l'ouverture d'une base par le serveur : une base plus ancienne que le
programme est migrée à son ouverture, avec l'accord de l'utilisateur (sauvegarde, essai sur une copie, migration) ;
une migration qui échoue, ou une base refusée, laisse la base telle qu'avant et fermée. NEXUS-V repart de la 1.7 et ne
livre aucune migration : les tests en déclarent une fictive, de 1.6 à la version du programme. Le serveur n'est pas
lancé : ses fonctions sont appelées directement.
Exigence : NXV_CONC_REQ_033.
"""
import json
import sqlite3
import zipfile
from contextlib import closing
from types import SimpleNamespace

import pytest

from donnees import journal
from donnees import migrations
from donnees import ouverture
import serveur
from donnees.configuration import Configuration
from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, SCHEMA_VERSION, NexusDatabase

JOURNAL_LINE = "2026-12-01 10:00:00 | INFO   | SERVEUR  | démarrage\n"


def set_version(folder, version):
    """Change la version enregistrée dans la base du dossier."""
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as db, db:
        db.execute("UPDATE meta SET value = ? WHERE key = 'schema_version'", (version,))


def platforms(folder):
    """Les plateformes de la base du dossier, lues sans le programme."""
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as db:
        return [r[0] for r in db.execute("SELECT name FROM list_plateformes ORDER BY id")]


pytestmark = pytest.mark.usefixtures("migration_1_6")   # la migration fictive de conftest.py


@pytest.fixture
def base(tmp_path):
    """Le dossier d'une base en 1.6 : deux plateformes, une configuration complète, sauf use_justifs, avec un réglage
    obsolète, et un journal base.log avec une tranche."""
    folder = tmp_path / "base"
    sql = NexusDatabase(folder / DATABASE_NAME)
    Configuration(folder / CONFIG_NAME, database=sql)
    sql.set("platforms", ["P1", "P2"])
    sql.close()
    set_version(folder, "1.6")
    config = json.loads((folder / CONFIG_NAME).read_text(encoding="utf-8"))
    del config["general"]["use_justifs"]
    config["general"]["results_tome"] = "T1"
    (folder / CONFIG_NAME).write_text(json.dumps(config), encoding="utf-8")
    (folder / "base.log").write_text(JOURNAL_LINE, encoding="utf-8")
    (folder / "base.log.1").write_text(JOURNAL_LINE, encoding="utf-8")
    return folder


@pytest.fixture
def closed_journal():
    """Les journaux ouverts par le serveur pendant le test sont fermés ensuite."""
    yield
    journal.close_all()


def test_the_state_of_a_base_at_its_opening(base, tmp_path):
    """Une base neuve ou de la version du programme s'ouvre ; une base plus ancienne est à migrer, avec ses étapes
    annoncées ; une base plus récente, ou antérieure à la plus ancienne version migrable, est refusée avec la cause.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    assert ouverture.base_state(tmp_path / "neuve")["action"] == ouverture.OPEN
    state = ouverture.base_state(base)
    assert (state["action"], state["version"], state["program"], state["steps"]) == \
        (ouverture.MIGRATE, "1.6", SCHEMA_VERSION, [["1.6", SCHEMA_VERSION]])
    assert state["backups"] == str((base / "sauvegardes").resolve())
    for version, cause in (("9.0", "plus récente"), ("1.3", "plus ancienne version")):
        set_version(base, version)
        state = ouverture.base_state(base)
        assert state["action"] == ouverture.REFUSE and cause in state["reason"]
    set_version(base, SCHEMA_VERSION)
    assert ouverture.base_state(base)["action"] == ouverture.OPEN


def test_a_base_is_saved_tried_then_migrated(base):
    """La migration fait une sauvegarde datée de la base et de sa configuration dans le dossier des sauvegardes de la
    base, l'essaie sur une copie, puis migre la base : version du programme, mêmes lignes, journal gardé, réglage
    nouveau ajouté avec sa valeur par défaut, réglage obsolète retiré, les autres gardés.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_012, NXV_INSTALL_REQ_023."""
    release = json.loads((base / CONFIG_NAME).read_text(encoding="utf-8"))["general"]["release"]
    job = ouverture.Migration(base)
    assert job.run(), job.error
    assert job.progress()["step"] == 2 and job.result["steps"] == [["1.6", SCHEMA_VERSION]]
    saved = list((base / "sauvegardes").glob("sauvegarde-*-base-1.6.zip"))
    assert [str(p) for p in saved] == [job.result["backup"]]
    with zipfile.ZipFile(saved[0]) as z:
        assert sorted(z.namelist()) == [CONFIG_NAME, DATABASE_NAME]
        (base / "copie.db").write_bytes(z.read(DATABASE_NAME))
    assert migrations.stored_version(base / "copie.db") == "1.6"
    assert migrations.stored_version(base / DATABASE_NAME) == SCHEMA_VERSION
    assert platforms(base) == ["P1", "P2"]
    assert sorted(p.name for p in base.glob("*.log*")) == ["base.log", "base.log.1"]
    general = json.loads((base / CONFIG_NAME).read_text(encoding="utf-8"))["general"]
    assert general["use_justifs"] is True and "results_tome" not in general and general["release"] == release
    assert any("use_justifs" in line for line in job.result["config_changes"])
    assert any("results_tome" in line for line in job.result["config_changes"])
    NexusDatabase(base / DATABASE_NAME).close()


def test_a_failed_trial_leaves_the_base_as_it_was(base):
    """Un lien cassé, trouvé par l'essai sur la copie, arrête la migration : la base, sa configuration et son journal
    restent tels qu'avant.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_012."""
    with closing(sqlite3.connect(base / DATABASE_NAME)) as db, db:
        db.execute("INSERT INTO exi_ft (requirement_id, fait_id) VALUES (99, 5)")
    before = (base / DATABASE_NAME).read_bytes(), (base / CONFIG_NAME).read_bytes()
    job = ouverture.Migration(base)
    assert not job.run()
    assert "lien(s) cassé(s)" in job.error and job.progress()["step"] == 1
    assert ((base / DATABASE_NAME).read_bytes(), (base / CONFIG_NAME).read_bytes()) == before
    assert sorted(p.name for p in base.glob("*.log*")) == ["base.log", "base.log.1"]


def test_a_trial_that_loses_rows_is_refused(base, monkeypatch):
    """Une migration qui perd des lignes échoue à l'essai ; la base n'est pas touchée.
    Exigence : NXV_INSTALL_REQ_012."""
    def lossy(db, _schema, _folder):
        db.execute("DELETE FROM list_plateformes WHERE name = 'P2'")
        db.commit()
        return SCHEMA_VERSION
    monkeypatch.setitem(migrations.MIGRATIONS, "1.6", lossy)
    job = ouverture.Migration(base)
    assert not job.run()
    assert "lignes perdues par la migration : list_plateformes" in job.error
    assert platforms(base) == ["P1", "P2"] and migrations.stored_version(base / DATABASE_NAME) == "1.6"


def test_a_failed_migration_puts_the_base_back(base, monkeypatch):
    """Quand la migration de la base échoue malgré l'essai, la base et sa configuration sont remises de la sauvegarde.
    Exigence : NXV_CONF_REQ_026."""
    def lossy(db, _schema, _folder):
        db.execute("DELETE FROM list_plateformes WHERE name = 'P2'")
        db.commit()
        return SCHEMA_VERSION
    monkeypatch.setattr(ouverture, "trial", lambda folder, schema: {"steps": [], "rows": 0})
    monkeypatch.setitem(migrations.MIGRATIONS, "1.6", lossy)
    config = (base / CONFIG_NAME).read_bytes()
    job = ouverture.Migration(base)
    assert not job.run()
    assert "remises telles qu'avant" in job.error
    assert platforms(base) == ["P1", "P2"] and migrations.stored_version(base / DATABASE_NAME) == "1.6"
    assert (base / CONFIG_NAME).read_bytes() == config


def test_a_refused_base_is_not_migrated(base):
    """Une base plus récente que le programme est refusée par la migration, sans sauvegarde ni changement.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    set_version(base, "9.0")
    before = (base / DATABASE_NAME).read_bytes()
    job = ouverture.Migration(base)
    assert not job.run() and "plus récente" in job.error
    assert (base / DATABASE_NAME).read_bytes() == before and not (base / "sauvegardes").exists()


def closed(path):
    """Ce que le serveur répond à une adresse quand la base n'est pas ouverte : (refusée, message)."""
    sent = []
    handler = SimpleNamespace(path=path, send_text_error=lambda status, text: sent.append((status, text)))
    return serveur.Handler.base_closed(handler), sent


def test_the_server_opens_a_base_only_after_its_migration(base, monkeypatch, closed_journal):
    """Le serveur laisse fermée une base à migrer : seules la page et les adresses de la base sont servies. Avec
    l'accord de l'utilisateur, il la migre, l'ouvre et écrit la migration dans son journal, base.log, puis son
    ouverture avec la version du programme.
    Exigences : NXV_CONF_REQ_026, NXV_JOURNAL_REQ_001, NXV_LIVR_REQ_005."""
    monkeypatch.setattr(serveur, "pending", None)
    monkeypatch.setattr(serveur, "migration", None)
    serveur.open_base(base)
    assert serveur.pending["action"] == ouverture.MIGRATE
    refused, sent = closed("/api/files")
    assert refused and sent[0][0] == 409 and "doit d'abord être migrée" in sent[0][1]
    assert closed("/api/base") == (False, []) and closed("/nexus-v.js") == (False, [])
    assert serveur.ClosedBaseSettings(base).get("server_port") == 8000
    assert serveur.base_info()["migration"] is None
    started = serveur.start_migration()
    serveur.migration.thread.join(30)
    assert started["migration"]["steps"] == list(ouverture.Migration.STEPS)
    info = serveur.base_info()
    assert info["migration"]["finished"] and not info["migration"]["error"]
    assert serveur.pending is None and info["state"]["action"] == ouverture.OPEN
    assert serveur.sql.version == SCHEMA_VERSION and closed("/api/files") == (False, [])
    text = (base / "base.log").read_text(encoding="utf-8")
    assert f"migration de la base : 1.6 → {SCHEMA_VERSION}" in text and "use_justifs" in text
    assert f"| BASE     | ouverture : programme {serveur.PROGRAM_VERSION}, base {base}" in text
    with pytest.raises(ValueError, match="pas à être migrée"):
        serveur.start_migration()
    serveur.sql.close()


def test_the_server_refuses_a_too_recent_base(base, monkeypatch):
    """Une base plus récente que le programme reste fermée, avec sa cause, et ne peut pas être migrée.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    monkeypatch.setattr(serveur, "pending", None)
    monkeypatch.setattr(serveur, "migration", None)
    set_version(base, "9.0")
    serveur.open_base(base)
    refused, sent = closed("/api/config")
    assert refused and "plus récente" in sent[0][1]
    with pytest.raises(ValueError):
        serveur.start_migration()
