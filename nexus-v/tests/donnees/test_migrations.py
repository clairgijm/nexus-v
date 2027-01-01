#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de programme/donnees/migrations.py : le mécanisme des migrations d'une base, pas à pas jusqu'à la version du
programme, et le refus d'une base sans migration connue. NEXUS-V repart de la 1.7 et livre la migration 1.7 → 1.8 ; le
mécanisme se teste aussi avec des migrations fictives.
Exigence : NXV_CONC_REQ_033.
"""
import importlib
import sqlite3
from contextlib import closing

import pytest

from donnees.nexus_db import DATABASE_NAME, SCHEMA_PATH, SCHEMA_VERSION, NexusDatabase

SCHEMA = SCHEMA_PATH.read_text(encoding="utf-8")


@pytest.fixture
def migrations():
    """Le module des migrations, dans le programme."""
    return importlib.import_module("donnees.migrations")


@pytest.fixture
def base(tmp_path):
    """Une base de la version du programme, avec une plateforme ; renvoie son chemin."""
    sql = NexusDatabase(tmp_path / DATABASE_NAME)
    sql.set("platforms", ["P1"])
    sql.close()
    return tmp_path / DATABASE_NAME


def set_version(path, version):
    """Change la version enregistrée dans une base."""
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("UPDATE meta SET value = ? WHERE key = 'schema_version'", (version,))


def platforms(path):
    """Les plateformes d'une base, lues sans le programme."""
    with closing(sqlite3.connect(path)) as db:
        return [r[0] for r in db.execute("SELECT name FROM list_plateformes ORDER BY id")]


def step(name, target):
    """Une migration fictive : ajoute la plateforme `name` et rend la version `target`."""
    def migrate(db, _schema, _folder):
        db.execute("INSERT INTO list_plateformes (name) VALUES (?)", (name,))
        return target
    return migrate


@pytest.fixture
def two_steps(migrations, monkeypatch):
    """Deux migrations fictives : 1.5 → 1.6 → version du programme."""
    monkeypatch.setattr(migrations, "MIGRATIONS", {"1.5": step("M15", "1.6"), "1.6": step("M16", SCHEMA_VERSION)})
    monkeypatch.setattr(migrations, "PLANNED", {"1.5": "1.6", "1.6": SCHEMA_VERSION})
    return migrations


def test_the_migration_1_7_is_delivered_and_an_older_base_is_refused(migrations, base):
    """La migration 1.7 → 1.8 est livrée et la plus ancienne version migrable est la 1.7 ; une base plus ancienne est
    refusée, sans être changée, avec le conseil de créer une nouvelle base.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    assert migrations.MIGRATIONS == {"1.7": migrations.migrate_1_7} and migrations.PLANNED == {"1.7": "1.8"}
    assert migrations.oldest() == "1.7" and SCHEMA_VERSION == "1.8"
    assert migrations.planned_steps("1.7", SCHEMA_VERSION) == [("1.7", "1.8")]
    set_version(base, "1.6")
    before = base.read_bytes()
    with pytest.raises(ValueError, match=r"antérieure à la plus ancienne version que ce programme sait migrer "
                                         r"\(1\.7\) : créer une nouvelle base"):
        migrations.upgrade(base, SCHEMA)
    assert base.read_bytes() == before and migrations.planned_steps("1.6", SCHEMA_VERSION) == []


def test_a_base_is_migrated_step_by_step(two_steps, base):
    """Une base plus ancienne passe à la version du programme migration par migration, dans l'ordre annoncé ; sa
    nouvelle version est écrite.
    Exigence : NXV_CONF_REQ_026."""
    set_version(base, "1.5")
    assert two_steps.oldest() == "1.5"
    assert two_steps.planned_steps("1.5", SCHEMA_VERSION) == [("1.5", "1.6"), ("1.6", SCHEMA_VERSION)]
    assert two_steps.upgrade(base, SCHEMA) == [("1.5", "1.6"), ("1.6", SCHEMA_VERSION)]
    assert platforms(base) == ["P1", "M15", "M16"]
    assert two_steps.stored_version(base) == SCHEMA_VERSION
    assert two_steps.upgrade(base, SCHEMA) == []


@pytest.mark.parametrize("version, cause", [("1.4", "plus ancienne version que ce programme sait migrer (1.5)"),
                                            ("9.0", "plus récente que ce programme")])
def test_a_base_that_cannot_be_migrated_is_refused_untouched(two_steps, base, version, cause):
    """Une base antérieure à la plus ancienne version migrable, ou plus récente que le programme, est refusée avec la
    cause, sans être changée.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    set_version(base, version)
    before = base.read_bytes()
    with pytest.raises(ValueError, match=cause.replace("(", r"\(").replace(")", r"\)")):
        two_steps.upgrade(base, SCHEMA)
    assert base.read_bytes() == before and two_steps.planned_steps(version, SCHEMA_VERSION) == []


def test_a_failed_migration_changes_nothing(two_steps, base, monkeypatch):
    """Une migration qui échoue laisse la base telle qu'avant : ce qu'elle a commencé à écrire est annulé.
    Exigence : NXV_CONF_REQ_026."""
    def broken(db, _schema, _folder):
        db.execute("INSERT INTO list_plateformes (name) VALUES ('à moitié')")
        raise ValueError("migration impossible")
    monkeypatch.setitem(two_steps.MIGRATIONS, "1.6", broken)
    set_version(base, "1.6")
    with pytest.raises(ValueError, match="migration impossible"):
        two_steps.upgrade(base, SCHEMA)
    assert platforms(base) == ["P1"] and two_steps.stored_version(base) == "1.6"


def test_the_version_of_a_base_is_read_without_writing(migrations, base, tmp_path):
    """La version d'une base se lit sans rien y écrire ; une base absente ou sans version n'en a pas (le programme la
    créera) ; un schéma sans version est refusé.
    Exigence : NXV_CONF_REQ_026."""
    before = base.read_bytes()
    assert migrations.stored_version(base) == SCHEMA_VERSION and base.read_bytes() == before
    assert migrations.stored_version(tmp_path / "absente.db") is None
    with closing(sqlite3.connect(tmp_path / "vide.db")) as db:
        db.execute("CREATE TABLE autre (x)")
    assert migrations.stored_version(tmp_path / "vide.db") is None
    assert migrations.upgrade(tmp_path / "absente.db", SCHEMA) == []
    assert migrations.schema_version(SCHEMA) == SCHEMA_VERSION
    with pytest.raises(ValueError, match="version introuvable"):
        migrations.schema_version("CREATE TABLE x (y);")
