#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Migrations d'une base de NEXUS-V et de son config.json, faites par NEXUS-V à l'ouverture de la base, avec l'accord
de l'utilisateur (ouverture.py : sauvegarde, essai sur une copie, puis migration) ; l'installeur ne migre pas les bases.

upgrade(chemin de la base, schéma) fait passer une base d'une version plus ancienne à celle du schéma livré, pas à pas
(MIGRATIONS : {version: fonction(connexion, schéma, dossier de la base) -> version suivante} ; PLANNED : {version:
version suivante}, pour annoncer les étapes sans les faire), puis applique le schéma (CREATE … IF NOT EXISTS :
nouvelles tables, index et déclencheurs) et écrit la nouvelle version dans meta. Une base d'une version sans migration
connue est refusée sans être touchée.

NEXUS-V repart de la version 1.7 : les bases plus anciennes ne sont pas reprises. Une migration ajoute les colonnes
nouvelles en fin de table (ALTER TABLE … ADD COLUMN), là où le schéma du programme les place pour une base neuve :
une base migrée et une base neuve ont les mêmes colonnes, dans le même ordre. Pour une nouvelle version : écrire
migrate_<version d'avant> ici, l'ajouter à MIGRATIONS et à PLANNED, et changer SCHEMA_VERSION et le schéma du
programme. La plus ancienne version migrable (oldest) est la plus ancienne clé de MIGRATIONS.

Bibliothèque standard seulement, compatible Python 3.9.

Exigences : NXV_CONC_REQ_003, NXV_CONF_REQ_026, NXV_INSTALL_REQ_025.
"""
import re
import sqlite3
from pathlib import Path
from typing import Callable, Optional


def schema_version(schema):
    """La version d'un schéma : son commentaire « -- version : x.y »."""
    m = re.search(r"^--\s*version\s*:\s*(\S+)", schema, re.M)
    if not m:
        raise ValueError("version introuvable dans le schéma livré")
    return m[1]


def version_key(version):
    """Clé de tri d'un numéro de version (« 1.4 » < « 1.10 »)."""
    return tuple(int(n) if n.isdigit() else 0 for n in str(version).split("."))


def migrate_1_7(db: sqlite3.Connection, _schema: str, _folder: Path) -> str:
    """Base 1.7 → 1.8 : corrections à la main des faits techniques et des justificatifs (ajouté ou modifié, supprimé
    et gardé barré), ligne STDHL modifiée à la main, faits techniques par sévérité dans les relevés (vides pour les
    relevés d'avant). Les faits techniques et les justificatifs saisis à la main (sans fichier) deviennent « ajoutés à
    la main ». Aucune ligne n'est supprimée ; tout est fait dans une transaction.
    Exigences : NXV_CONF_REQ_026, NXV_GEN_REQ_038, NXV_BASE_REQ_009, NXV_EVOL_REQ_009."""
    # Le module sqlite3 n'ouvre pas de lui-même de transaction avant un ALTER TABLE : elle est ouverte ici, pour qu'une
    # migration interrompue ne laisse aucune colonne ajoutée.
    if not db.in_transaction:
        db.execute("BEGIN")
    with db:
        for table in ("faits_techniques", "justificatifs"):
            db.execute(f"ALTER TABLE {table} ADD COLUMN manual TEXT CHECK (manual IN ('added', 'modified'))")
            db.execute(f"ALTER TABLE {table} ADD COLUMN deleted INTEGER NOT NULL DEFAULT 0")
            db.execute(f"UPDATE {table} SET manual = 'added' WHERE file_id IS NULL")
        db.execute("ALTER TABLE stdhl_exi ADD COLUMN modified INTEGER NOT NULL DEFAULT 0")
        for severity in ("bloquant", "majeur", "mineur"):
            db.execute(f"ALTER TABLE releves ADD COLUMN ft_{severity} INTEGER")
    return "1.8"


# Migrations des bases d'une version plus ancienne : {version: fonction(connexion, schéma, dossier de la base) ->
# version suivante}, appelées pas à pas jusqu'à la version du schéma.
MIGRATIONS: dict[str, Callable[[sqlite3.Connection, str, Path], str]] = {"1.7": migrate_1_7}
# Version obtenue par chaque migration, sans la faire : pour annoncer les étapes avant l'accord de l'utilisateur.
PLANNED: dict[str, str] = {"1.7": "1.8"}


def oldest() -> Optional[str]:
    """La plus ancienne version qu'une migration sait faire évoluer ; None sans aucune migration.
    Exigence : NXV_INSTALL_REQ_025."""
    return min(MIGRATIONS, key=version_key, default=None)


def stored_version(path) -> Optional[str]:
    """La version d'une base (meta.schema_version), lue sans rien y écrire ; None sans fichier, sans table meta ou sans
    version (une base neuve, que le programme créera).
    Exigence : NXV_CONF_REQ_026."""
    path = Path(path)
    if not path.is_file():
        return None
    db = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    try:
        if db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'meta'").fetchone() is None:
            return None
        row = db.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
        return None if row is None else str(row[0])
    finally:
        db.close()


def refusal(version, target) -> Optional[str]:
    """La cause du refus d'une base en version `version` par un programme en version `target`, ou None quand elle
    s'ouvre telle quelle ou après migration.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    if version is None or version == target:
        return None
    if version_key(version) > version_key(target):
        return (f"base en version {version}, plus récente que ce programme (version {target}) : l'ouvrir avec un "
                "programme NEXUS-V plus récent")
    first = oldest()
    if first is None:
        return (f"base en version {version}, plus ancienne que ce programme (version {target}), qui ne sait migrer "
                "aucune version plus ancienne : créer une nouvelle base")
    if version_key(version) < version_key(first):
        return (f"base en version {version}, antérieure à la plus ancienne version que ce programme sait migrer "
                f"({first}) : créer une nouvelle base")
    current, seen = version, set()
    while current != target:
        if current not in MIGRATIONS or current in seen:
            return (f"base en version {version} : aucune migration connue de la version {current} vers la version "
                    f"{target}")
        seen.add(current)
        current = PLANNED[current]
    return None


def planned_steps(version, target) -> list:
    """Les étapes [(version, version suivante)] qui feront passer une base de `version` à `target`, sans rien faire ;
    vide quand la base est refusée ou n'a rien à migrer.
    Exigence : NXV_CONF_REQ_026."""
    if refusal(version, target) is not None or version is None:
        return []
    steps, current = [], version
    while current != target:
        steps.append((current, PLANNED[current]))
        current = PLANNED[current]
    return steps


def upgrade(path, schema):
    """Migre la base `path` jusqu'à la version de `schema` (son texte) ; renvoie les étapes faites [(version,
    version suivante)], vide quand la base est déjà à jour ou n'existe pas (le programme la créera). ValueError,
    base non touchée, quand sa version est refusée (refusal) : plus récente que le schéma, ou sans migration connue.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    path = Path(path)
    target = schema_version(schema)
    if not path.is_file():
        return []
    db = sqlite3.connect(path)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        version: Optional[str] = None
        if db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'meta'").fetchone() is not None:
            row = db.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()
            if row is not None:
                version = str(row[0])
        if version is None or version == target:
            return []
        current: str = version
        cause = refusal(current, target)
        if cause is not None:
            raise ValueError(cause)
        steps = []
        while current != target:
            if current not in MIGRATIONS:
                raise ValueError(f"migration interrompue en version {current} : aucune migration connue vers {target}")
            previous, current = current, MIGRATIONS[current](db, schema, path.parent)
            steps.append((previous, current))
        db.executescript(schema)
        with db:
            db.execute("INSERT OR REPLACE INTO meta (key, value) VALUES ('schema_version', ?)", (target,))
        return steps
    finally:
        db.close()
