#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de programme/donnees/sauvegardes.py et des sauvegardes de la base ouverte par le serveur : sauvegarde à la
demande, avec ou sans les fichiers importés, remise d'une sauvegarde au choix (l'état actuel sauvegardé d'abord, une
sauvegarde plus ancienne migrée comme à l'ouverture), et suppression des sauvegardes plus anciennes que les cinq
dernières, seulement sur confirmation. Le serveur n'est pas lancé : ses fonctions sont appelées directement.
Exigences : NXV_BASE_REQ_006, NXV_BASE_REQ_007, NXV_INSTALL_REQ_027.
"""
import sqlite3
import zipfile
from contextlib import closing
from datetime import datetime

import pytest

from donnees import journal
from donnees import ouverture
from donnees import sauvegardes
import serveur
from donnees.bases import BaseList
from donnees.configuration import Configuration
from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, SCHEMA_VERSION, STORAGE_FOLDER, NexusDatabase

NOON = datetime(2026, 12, 24, 12, 0, 0)


def make_base(folder, platforms=("P1",)):
    """Une base de la version du programme dans `folder`, avec ses plateformes."""
    sql = NexusDatabase(folder / DATABASE_NAME)
    Configuration(folder / CONFIG_NAME, database=sql).update({"release": "A"})
    sql.set("platforms", list(platforms))
    sql.close()
    return folder


def platforms(folder):
    """Les plateformes de la base du dossier, lues sans le programme."""
    with closing(sqlite3.connect(folder / DATABASE_NAME)) as db:
        return [r[0] for r in db.execute("SELECT name FROM list_plateformes ORDER BY id")]


def set_version(path, version):
    """Change la version enregistrée dans une base."""
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE meta SET value = ? WHERE key = 'schema_version'", (version,))


@pytest.fixture
def base(tmp_path):
    """Une base, avec un fichier importé dans le sous-dossier des exigences."""
    folder = make_base(tmp_path / "release-A")
    files = folder / STORAGE_FOLDER / "exigences"
    files.mkdir(parents=True)
    (files / "1_T1.xlsx").write_text("avant", encoding="utf-8")
    return folder


@pytest.fixture
def server(base, tmp_path, monkeypatch):
    """Le serveur avec la base ouverte et les journaux dans des dossiers d'essai ; tout est fermé ensuite."""
    app_dir = tmp_path / "nexus-v"
    app_dir.mkdir()
    monkeypatch.setattr(serveur, "APP_DIR", app_dir)
    monkeypatch.setattr(serveur, "known_bases", BaseList(app_dir))
    monkeypatch.setattr(serveur, "migration", None)
    monkeypatch.setattr(serveur, "ACTIVITY", serveur.BaseActivity())
    journal.open_program_journal(app_dir)
    serveur.open_base(base)
    serveur.configuration.update({"requirements_folder": "exigences"})
    yield base
    if serveur.pending is None:
        serveur.sql.close()
    serveur.pending = None
    journal.close_all()


def test_a_backup_holds_the_base_its_configuration_and_on_demand_the_files(base):
    """Une sauvegarde datée contient la base et sa configuration et, sur demande, les fichiers importés ; deux
    sauvegardes de la même seconde ont des noms différents ; la liste donne la plus récente d'abord.
    Exigences : NXV_BASE_REQ_006, NXV_INSTALL_REQ_027."""
    plain = sauvegardes.backup(base, now=NOON)
    full = sauvegardes.backup(base, now=NOON, files_dir=base / STORAGE_FOLDER, folders=["exigences", "absent"])
    assert plain.name == f"sauvegarde-2026-12-24-120000-base-{SCHEMA_VERSION}.zip"
    assert full.name == f"sauvegarde-2026-12-24-120001-base-{SCHEMA_VERSION}.zip"
    assert sorted(zipfile.ZipFile(plain).namelist()) == [CONFIG_NAME, DATABASE_NAME]
    assert "fichiers-references/exigences/1_T1.xlsx" in zipfile.ZipFile(full).namelist()
    listed = sauvegardes.list_backups(base)
    assert [(b["name"], b["files"], b["version"]) for b in listed] == [(full.name, True, SCHEMA_VERSION),
                                                                       (plain.name, False, SCHEMA_VERSION)]
    assert listed[0]["date"] == "2026-12-24 12:00:01" and listed[0]["size"] > 0
    (base / sauvegardes.BACKUP_FOLDER / "autre.zip").write_bytes(b"")
    assert len(sauvegardes.list_backups(base)) == 2
    with pytest.raises(ValueError, match="introuvable"):
        sauvegardes.backup_path(base, "../config.json")
    assert sauvegardes.zip_version(full) == SCHEMA_VERSION


def test_only_backups_older_than_the_five_last_can_be_removed(base):
    """NEXUS-V garde les cinq dernières sauvegardes ; seules les plus anciennes sont proposées à la suppression, et
    jamais une des cinq dernières n'est supprimée.
    Exigence : NXV_BASE_REQ_007."""
    names = [sauvegardes.backup(base, now=NOON.replace(hour=h)).name for h in range(8, 15)]
    assert sauvegardes.old_backups(base) == [names[1], names[0]]
    assert sauvegardes.prune(base, [names[0], names[6]]) == [names[0]]
    assert [b["name"] for b in sauvegardes.list_backups(base)] == names[:0:-1]


def test_a_restore_brings_back_the_base_and_the_files(base):
    """La remise rétablit la base, sa configuration et les fichiers importés que contient la sauvegarde ; une
    sauvegarde sans fichiers laisse les fichiers actuels ; un chemin qui sortirait du dossier est refusé.
    Exigences : NXV_BASE_REQ_007, NXV_INSTALL_REQ_027."""
    full = sauvegardes.backup(base, now=NOON, files_dir=base / STORAGE_FOLDER, folders=["exigences"])
    plain = sauvegardes.backup(base, now=NOON)
    sql = NexusDatabase(base / DATABASE_NAME)
    sql.set("platforms", ["P1", "P2"])
    sql.close()
    (base / STORAGE_FOLDER / "exigences" / "1_T1.xlsx").write_text("après", encoding="utf-8")
    (base / STORAGE_FOLDER / "exigences" / "2_T2.xlsx").write_text("nouveau", encoding="utf-8")
    assert sauvegardes.restore(base, plain) is False
    assert platforms(base) == ["P1"]
    assert (base / STORAGE_FOLDER / "exigences" / "1_T1.xlsx").read_text(encoding="utf-8") == "après"
    assert sauvegardes.restore(base, full) is True
    assert sorted(p.name for p in (base / STORAGE_FOLDER / "exigences").iterdir()) == ["1_T1.xlsx"]
    assert (base / STORAGE_FOLDER / "exigences" / "1_T1.xlsx").read_text(encoding="utf-8") == "avant"
    evil = base / sauvegardes.BACKUP_FOLDER / "sauvegarde-2026-12-24-130000-base-1.7.zip"
    with zipfile.ZipFile(evil, "w") as z:
        z.writestr(DATABASE_NAME, (base / DATABASE_NAME).read_bytes())
        z.writestr("fichiers-references/../../hors.txt", "x")
    with pytest.raises(ValueError, match="chemin interdit"):
        sauvegardes.restore(base, evil)
    assert not (base.parent / "hors.txt").exists()


def test_the_server_creates_and_restores_a_backup(server):
    """Depuis la page Tables, une sauvegarde est créée sans arrêter le serveur, puis remise : l'état actuel est
    d'abord sauvegardé, fichiers compris, la base est rouverte telle qu'elle était, et chaque étape est écrite au
    journal de la base.
    Exigences : NXV_BASE_REQ_006, NXV_BASE_REQ_007, NXV_INSTALL_REQ_027, NXV_JOURNAL_REQ_001."""
    base = server
    created = serveur.create_backup(True)
    assert [b["name"] for b in created["backups"]] == [created["created"]] and created["backups"][0]["files"]
    serveur.sql.set("platforms", ["P1", "P2"])
    (base / STORAGE_FOLDER / "exigences" / "1_T1.xlsx").write_text("après", encoding="utf-8")
    done = serveur.restore_backup(created["created"])
    assert done["files"] and done["base"]["state"]["action"] == ouverture.OPEN and serveur.pending is None
    assert serveur.sql.get("platforms") == ["P1"]
    assert (base / STORAGE_FOLDER / "exigences" / "1_T1.xlsx").read_text(encoding="utf-8") == "avant"
    before = sauvegardes.backup_path(base, done["before"])
    assert sauvegardes.has_files(before) and len(done["backups"]) == 2
    text = (base / journal.LOG_NAME).read_text(encoding="utf-8")
    assert f"| SAUVEGARDE | sauvegarde créée : {created['created']} (avec les fichiers importés)" in text
    assert f"remise de la sauvegarde {created['created']}" in text and f"sauvegardé dans {done['before']}" in text
    assert "| BASE     | fermeture" in text and text.rstrip().endswith(f"sauvegarde {created['created']} remise")


def test_a_backup_without_files_is_reported(server):
    """Une sauvegarde sans les fichiers importés est remise sans eux, et la réponse le dit.
    Exigence : NXV_INSTALL_REQ_027."""
    name = serveur.create_backup(False)["created"]
    done = serveur.restore_backup(name)
    assert done["files"] is False
    assert [b["files"] for b in done["backups"]] == [True, False]   # l'état d'avant, puis la sauvegarde remise


def test_an_older_backup_is_migrated_and_a_newer_one_refused(server, migration_1_6):
    """Une sauvegarde d'une version plus ancienne est remise, puis la base reste fermée, à migrer comme à
    l'ouverture ; une sauvegarde plus récente que le programme est refusée, sans rien changer.
    Exigences : NXV_BASE_REQ_007, NXV_CONF_REQ_026."""
    base = server
    (base / sauvegardes.BACKUP_FOLDER).mkdir()
    for version, name in (("9.9", "sauvegarde-2026-12-24-100000-base-9.9.zip"),
                          ("1.6", "sauvegarde-2026-12-24-110000-base-1.6.zip")):
        copy = base / "copie.db"
        sauvegardes.copy_database(base / DATABASE_NAME, copy)
        set_version(copy, version)
        with zipfile.ZipFile(base / sauvegardes.BACKUP_FOLDER / name, "w") as z:
            z.write(copy, DATABASE_NAME)
            z.write(base / CONFIG_NAME, CONFIG_NAME)
        copy.unlink()
    with pytest.raises(ValueError, match="plus récente que ce programme"):
        serveur.restore_backup("sauvegarde-2026-12-24-100000-base-9.9.zip")
    assert serveur.pending is None
    done = serveur.restore_backup("sauvegarde-2026-12-24-110000-base-1.6.zip")
    assert done["base"]["state"]["action"] == ouverture.MIGRATE and serveur.pending["version"] == "1.6"


def test_a_restore_is_refused_during_an_import(server):
    """La remise d'une sauvegarde est refusée pendant un import ou une vérification ; la base reste ouverte.
    Exigence : NXV_BASE_REQ_007."""
    name = serveur.create_backup(False)["created"]
    with serveur.ACTIVITY.use("import"):
        with pytest.raises(ValueError, match="un import en cours"):
            serveur.restore_backup(name)
    assert serveur.pending is None and len(sauvegardes.list_backups(server)) == 1


def test_old_backups_are_removed_only_on_request(server):
    """Au-delà des cinq dernières, les sauvegardes plus anciennes sont proposées à la suppression ; elles ne sont
    supprimées que sur demande, et la suppression est écrite au journal.
    Exigences : NXV_BASE_REQ_007, NXV_JOURNAL_REQ_001."""
    base = server
    for hour in range(8, 14):
        sauvegardes.backup(base, now=NOON.replace(hour=hour))
    info = serveur.backups_info()
    assert len(info["backups"]) == 6 and info["old"] == [f"sauvegarde-2026-12-24-080000-base-{SCHEMA_VERSION}.zip"]
    assert info["keep"] == 5
    done = serveur.prune_backups(info["old"])
    assert done["removed"] == info["old"] and done["old"] == [] and len(done["backups"]) == 5
    assert "sauvegardes anciennes supprimées : sauvegarde-2026-12-24-080000" in (
        base / journal.LOG_NAME).read_text(encoding="utf-8")
