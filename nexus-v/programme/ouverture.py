#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Ouverture d'une base par NEXUS-V : son état (à ouvrir, à migrer, refusée) et sa migration à l'ouverture.

Une base d'une version plus ancienne que celle du programme est migrée version par version, avec l'accord de
l'utilisateur donné dans la page, en trois étapes (Migration) :
  1. une sauvegarde datée (base et configuration) dans le dossier des sauvegardes de la base (BACKUP_FOLDER) ;
  2. un essai sur une copie, dans un dossier temporaire : migration, ouverture par le programme, intégrité, liens et
     nombre de lignes de chaque table ;
  3. la migration de la base et de sa configuration, seulement si l'essai a réussi.
Une migration refusée ou qui échoue laisse la base telle qu'avant ; elle n'est pas ouverte. Une base plus récente que
le programme, ou antérieure à la plus ancienne version migrable (migrations.OLDEST), est refusée avec la cause.
Les migrations elles-mêmes sont dans migrations.py.

Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_012, NXV_INSTALL_REQ_023, NXV_INSTALL_REQ_025.
"""
import json
import shutil
import sqlite3
import tempfile
import threading
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Callable, Optional

import migrations
from configuration import Configuration
from journal import changes
from nexus_db import CONFIG_NAME, DATABASE_NAME, SCHEMA_PATH, SCHEMA_VERSION, NexusDatabase

BACKUP_FOLDER = "sauvegardes"   # dans le dossier de la base (tableau « Organisation du dossier d'une base »)

# Ce que fait NEXUS-V d'une base à son ouverture.
OPEN, MIGRATE, REFUSE = "open", "migrate", "refuse"
# Pas de base ouverte sans qu'elle soit à migrer : aucune base choisie, ou base introuvable (NXV_CONF_REQ_025).
NONE, MISSING = "none", "missing"


def base_state(folder) -> dict:
    """L'état de la base du dossier `folder` pour ce programme : {"folder", "version" (None : base neuve ou sans
    version), "program" (SCHEMA_VERSION), "action" (OPEN, MIGRATE ou REFUSE), "reason" (cause du refus),
    "steps" (étapes de migration annoncées, [["1.6", "1.7"]]), "backups" (dossier des sauvegardes)}.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_025."""
    folder = Path(folder).resolve()
    state = {"folder": str(folder), "version": None, "program": SCHEMA_VERSION, "action": OPEN, "reason": "",
             "steps": [], "backups": str(folder / BACKUP_FOLDER)}
    try:
        version = migrations.stored_version(folder / DATABASE_NAME)
    except sqlite3.Error as e:
        # Le fichier n'est pas lisible : NexusDatabase en dira la cause à l'ouverture.
        state["reason"] = str(e)
        return state
    state["version"] = version
    cause = migrations.refusal(version, SCHEMA_VERSION)
    if cause is not None:
        state.update(action=REFUSE, reason=cause)
    elif version is not None and version != SCHEMA_VERSION:
        state.update(action=MIGRATE, steps=[list(s) for s in migrations.planned_steps(version, SCHEMA_VERSION)])
    return state


def closed_state(folder, action, reason) -> dict:
    """L'état d'une base qui n'est pas ouverte sans être à migrer, de la même forme que base_state : aucune base
    (NONE), base introuvable (MISSING) ou base inutilisable (REFUSE), avec la cause.
    Exigences : NXV_CONF_REQ_024, NXV_CONF_REQ_025."""
    return {"folder": str(folder or ""), "version": None, "program": SCHEMA_VERSION, "action": action,
            "reason": reason, "steps": [], "backups": ""}


def copy_database(source: Path, target: Path):
    """Copie cohérente d'une base SQLite (API de sauvegarde de SQLite, journal WAL compris), sans écrire dans la
    source."""
    src = sqlite3.connect(f"{source.resolve().as_uri()}?mode=ro", uri=True)
    try:
        dst = sqlite3.connect(target)
        try:
            src.backup(dst)
        finally:
            dst.close()
    finally:
        src.close()


def table_counts(path: Path) -> dict:
    """{table: nombre de lignes} d'une base.
    Exigence : NXV_INSTALL_REQ_012."""
    db = sqlite3.connect(path)
    try:
        names = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table' "
                                          "AND name NOT LIKE 'sqlite_%'")]
        return {n: db.execute(f'SELECT COUNT(*) FROM "{n}"').fetchone()[0] for n in names}
    finally:
        db.close()


def backup(folder, now: Optional[datetime] = None) -> Path:
    """Sauvegarde datée de la base et de sa configuration : un zip
    <dossier>/sauvegardes/sauvegarde-AAAA-MM-JJ-HHMMSS-base-<version>.zip, avec nexus-v.db et config.json. Renvoie
    son chemin.
    Exigence : NXV_CONF_REQ_026."""
    folder = Path(folder)
    version = migrations.stored_version(folder / DATABASE_NAME) or "neuve"
    stamp = (now or datetime.now()).strftime("%Y-%m-%d-%H%M%S")
    target = folder / BACKUP_FOLDER / f"sauvegarde-{stamp}-base-{version}.zip"
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nexus-v-sauvegarde-") as tmp:
        copy = Path(tmp) / DATABASE_NAME
        copy_database(folder / DATABASE_NAME, copy)
        partial = target.with_suffix(".tmp")
        with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(copy, DATABASE_NAME)
            if (folder / CONFIG_NAME).is_file():
                z.write(folder / CONFIG_NAME, CONFIG_NAME)
        partial.replace(target)
    return target


def check_opened(folder: Path) -> dict:
    """Ouvre la base du dossier avec ce programme, comme le serveur (base, puis configuration complétée), et la
    vérifie : {"integrity", "broken_links"}.
    Exigences : NXV_INSTALL_REQ_012, NXV_INSTALL_REQ_023."""
    db = NexusDatabase(folder / DATABASE_NAME)
    try:
        Configuration(folder / CONFIG_NAME, database=db)
        out = {"integrity": db.db.execute("PRAGMA integrity_check").fetchone()[0],
               "broken_links": len(db.db.execute("PRAGMA foreign_key_check").fetchall())}
        db.checkpoint()
        return out
    finally:
        db.close()


def migrate_and_check(folder: Path, schema: str, before: dict) -> list:
    """Migre la base du dossier, l'ouvre avec ce programme et la vérifie : intégrité, liens, aucune ligne perdue par
    rapport à `before` ({table: lignes}). Renvoie les étapes faites. ValueError, avec la cause, en cas d'échec.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_012."""
    try:
        steps = migrations.upgrade(folder / DATABASE_NAME, schema)
        checked = check_opened(folder)
    except (sqlite3.Error, OSError) as e:
        raise ValueError(str(e)) from None
    if checked["integrity"] != "ok":
        raise ValueError(f"contrôle d'intégrité de la base : {checked['integrity']}")
    if checked["broken_links"]:
        raise ValueError(f"{checked['broken_links']} lien(s) cassé(s) dans la base après la migration")
    after = table_counts(folder / DATABASE_NAME)
    lost = {t: (n, after.get(t, 0)) for t, n in before.items() if t != "meta" and after.get(t, 0) < n}
    if lost:
        raise ValueError("lignes perdues par la migration : " + ", ".join(
            f"{t} {a} → {b}" for t, (a, b) in lost.items()))
    return steps


def trial(folder, schema: str) -> dict:
    """Essai de la migration sur une copie de la base et de sa configuration, dans un dossier temporaire effacé
    ensuite : {"steps", "rows"}. ValueError, avec la cause, quand l'essai échoue ; la base n'est pas touchée.
    Exigence : NXV_INSTALL_REQ_012."""
    folder = Path(folder)
    with tempfile.TemporaryDirectory(prefix="nexus-v-essai-") as tmp:
        copy = Path(tmp)
        copy_database(folder / DATABASE_NAME, copy / DATABASE_NAME)
        if (folder / CONFIG_NAME).is_file():
            shutil.copy2(folder / CONFIG_NAME, copy / CONFIG_NAME)
        before = table_counts(copy / DATABASE_NAME)
        steps = migrate_and_check(copy, schema, before)
        return {"steps": steps, "rows": sum(n for t, n in table_counts(copy / DATABASE_NAME).items() if t != "meta")}


def read_config(folder: Path) -> dict:
    """Le config.json du dossier, {} quand il manque ou ne se lit pas."""
    try:
        data = json.loads((folder / CONFIG_NAME).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def restore(folder: Path, saved: Path, journal_names: set):
    """Remet la base et sa configuration de la sauvegarde `saved` (backup) après une migration qui a échoué, et rend
    leur ancien nom aux fichiers du journal renommés (journal_names : les noms présents avant la migration).
    Exigence : NXV_CONF_REQ_026."""
    for suffix in ("-wal", "-shm"):
        (folder / (DATABASE_NAME + suffix)).unlink(missing_ok=True)
    with zipfile.ZipFile(saved) as z:
        for name in z.namelist():
            (folder / name).write_bytes(z.read(name))
    for name in journal_names:
        old = folder / name
        new = folder / name.replace(migrations.OLD_LOG_NAME, migrations.LOG_NAME_1_7, 1)
        if not old.exists() and new.is_file():
            new.rename(old)


class Migration:
    """Migration d'une base à son ouverture, en trois étapes (STEPS), dont l'avancement se lit pendant qu'elle se fait
    (progress), lancée dans un fil par le serveur (start).
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_012, NXV_INSTALL_REQ_023."""

    STEPS = ("Sauvegarde de la base et de sa configuration", "Essai de la migration sur une copie",
             "Migration de la base et de sa configuration")

    def __init__(self, folder, schema: Optional[str] = None):
        """folder : le dossier de la base ; schema : le texte du schéma du programme (lu dans SCHEMA_PATH par
        défaut)."""
        self.folder = Path(folder).resolve()
        self.schema = schema if schema is not None else SCHEMA_PATH.read_text(encoding="utf-8")
        self.step = -1            # étape en cours (indice de STEPS), -1 avant le début
        self.finished = False
        self.error = ""           # cause de l'échec
        self.result: dict = {}    # {"steps", "backup", "rows", "config_changes"} quand elle a réussi
        self.thread: Optional[threading.Thread] = None

    def progress(self) -> dict:
        """L'avancement : {"steps" (libellés), "step" (en cours), "finished", "error", "result"}.
        Exigence : NXV_CONF_REQ_026."""
        return {"steps": list(self.STEPS), "step": self.step, "finished": self.finished, "error": self.error,
                "result": self.result}

    def run(self):
        """Fait les trois étapes ; une étape qui échoue arrête la migration, la base restant telle qu'avant (remise de
        la sauvegarde quand la migration de la base elle-même échoue). Renvoie vrai quand la migration a réussi.
        Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_012, NXV_INSTALL_REQ_023."""
        try:
            state = base_state(self.folder)
            if state["action"] != MIGRATE:
                raise ValueError(state["reason"] or "la base n'a pas à être migrée")
            self.step = 0
            saved = backup(self.folder)
            self.step = 1
            tried = trial(self.folder, self.schema)
            self.step = 2
            config_before = read_config(self.folder)
            before = table_counts(self.folder / DATABASE_NAME)
            journal_names = {f.name for f in self.folder.glob(migrations.OLD_LOG_NAME + "*")}
            try:
                steps = migrate_and_check(self.folder, self.schema, before)
            except (ValueError, sqlite3.Error, OSError) as e:
                restore(self.folder, saved, journal_names)
                raise ValueError(f"{e} ; la base et sa configuration ont été remises telles qu'avant") from None
            self.result = {"steps": [list(s) for s in steps], "backup": str(saved), "rows": tried["rows"],
                           "config_changes": changes(config_before, read_config(self.folder))}
            return True
        except (ValueError, sqlite3.Error, OSError) as e:
            self.error = str(e)
            return False

    def start(self, on_success: Callable[["Migration"], None]):
        """Lance la migration dans un fil ; `on_success(self)` est appelé quand elle a réussi (le serveur ouvre alors
        la base). Elle n'est dite finie qu'ensuite : la page ne recharge qu'une base ouverte."""
        def work():
            try:
                if self.run():
                    on_success(self)
            finally:
                self.finished = True
        self.thread = threading.Thread(target=work, name="migration", daemon=True)
        self.thread.start()
