#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Sauvegardes d'une base : des zip datés dans le dossier sauvegardes de la base,

    sauvegarde-AAAA-MM-JJ-HHMMSS-base-<version>.zip

avec nexus-v.db (copie cohérente, faite base ouverte), config.json et, sur demande, les fichiers importés, sous
fichiers-references/<sous-dossier du type>/. Une sauvegarde est faite à la demande (page Tables de la base), avant une
migration (ouverture.py) et avant la remise d'une autre sauvegarde. La remise rétablit la base, sa configuration et,
quand la sauvegarde les contient, les fichiers importés. NEXUS-V garde les cinq dernières sauvegardes de chaque base
(KEEP) et propose de supprimer les plus anciennes, sans jamais les supprimer sans confirmation.

Exigences : NXV_BASE_REQ_006, NXV_BASE_REQ_007, NXV_CONF_REQ_026, NXV_INSTALL_REQ_027.
"""
import json
import re
import shutil
import sqlite3
import tempfile
import zipfile
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path, PurePosixPath
from typing import Optional

from donnees import migrations
from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, STORAGE_FOLDER

BACKUP_FOLDER = "sauvegardes"            # dans le dossier de la base (tableau « Organisation du dossier d'une base »)
FILES_PREFIX = STORAGE_FOLDER + "/"      # les fichiers importés dans le zip
KEEP = 5                                 # sauvegardes gardées par base
NAME = re.compile(r"^sauvegarde-(\d{4})-(\d{2})-(\d{2})-(\d{2})(\d{2})(\d{2})-base-([\w.]+)\.zip$")


def copy_database(source: Path, target: Path):
    """Copie cohérente d'une base SQLite, même ouverte par le serveur (API de sauvegarde de SQLite), lue sans y
    écrire.
    Exigences : NXV_BASE_REQ_006, NXV_CONF_REQ_026."""
    with closing(sqlite3.connect(f"{source.resolve().as_uri()}?mode=ro", uri=True)) as src, \
            closing(sqlite3.connect(target)) as dst:
        src.backup(dst)


def backup(folder, now: Optional[datetime] = None, files_dir: Optional[Path] = None, folders=()) -> Path:
    """Sauvegarde datée de la base et de sa configuration, et des fichiers importés quand `files_dir` est donné (les
    sous-dossiers `folders` de ce dossier, un par type de fichier). Deux sauvegardes de la même seconde ont des noms
    différents. Renvoie le chemin du zip.
    Exigences : NXV_BASE_REQ_006, NXV_CONF_REQ_026, NXV_INSTALL_REQ_027."""
    folder = Path(folder)
    version = migrations.stored_version(folder / DATABASE_NAME) or "neuve"
    moment = now or datetime.now()
    (folder / BACKUP_FOLDER).mkdir(parents=True, exist_ok=True)
    while True:
        target = folder / BACKUP_FOLDER / f"sauvegarde-{moment:%Y-%m-%d-%H%M%S}-base-{version}.zip"
        if not target.exists():
            break
        moment += timedelta(seconds=1)
    with tempfile.TemporaryDirectory(prefix="nexus-v-sauvegarde-") as tmp:
        copy = Path(tmp) / DATABASE_NAME
        copy_database(folder / DATABASE_NAME, copy)
        partial = target.with_suffix(".tmp")
        with zipfile.ZipFile(partial, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(copy, DATABASE_NAME)
            if (folder / CONFIG_NAME).is_file():
                z.write(folder / CONFIG_NAME, CONFIG_NAME)
            if files_dir is not None:
                for name in folders:
                    for path in sorted((Path(files_dir) / name).rglob("*")):
                        if path.is_file():
                            z.write(path, FILES_PREFIX + path.relative_to(files_dir).as_posix())
        partial.replace(target)
    return target


def has_files(path: Path) -> bool:
    """Vrai quand la sauvegarde contient des fichiers importés."""
    with zipfile.ZipFile(path) as z:
        return any(name.startswith(FILES_PREFIX) for name in z.namelist())


def list_backups(folder) -> list[dict]:
    """Les sauvegardes de la base, la plus récente d'abord : [{name, date (AAAA-MM-JJ HH:MM:SS), version, size
    (octets), files (fichiers importés compris)}]. Les autres fichiers du dossier sont laissés de côté.
    Exigence : NXV_BASE_REQ_007."""
    found = []
    for path in (Path(folder) / BACKUP_FOLDER).glob("sauvegarde-*.zip"):
        m = NAME.match(path.name)
        if not m:
            continue
        try:
            files = has_files(path)
        except (OSError, zipfile.BadZipFile):
            continue   # zip abîmé : il n'est pas proposé
        found.append({"name": path.name, "date": f"{m[1]}-{m[2]}-{m[3]} {m[4]}:{m[5]}:{m[6]}", "version": m[7],
                      "size": path.stat().st_size, "files": files})
    return sorted(found, key=lambda b: b["name"], reverse=True)


def old_backups(folder) -> list[str]:
    """Les sauvegardes plus anciennes que les KEEP dernières, proposées à la suppression.
    Exigence : NXV_BASE_REQ_007."""
    return [b["name"] for b in list_backups(folder)[KEEP:]]


def prune(folder, names) -> list[str]:
    """Supprime, parmi `names`, les sauvegardes plus anciennes que les KEEP dernières (jamais une des KEEP dernières)
    et renvoie celles supprimées. À n'appeler qu'après la confirmation de l'utilisateur.
    Exigence : NXV_BASE_REQ_007."""
    old = set(old_backups(folder))
    removed = [name for name in names if name in old]
    for name in removed:
        (Path(folder) / BACKUP_FOLDER / name).unlink()
    return removed


def backup_path(folder, name) -> Path:
    """Le chemin d'une sauvegarde de la base, d'après son nom ; ValueError pour un nom qui n'en est pas une."""
    path = Path(folder) / BACKUP_FOLDER / str(name or "")
    if not NAME.match(path.name) or path.name != str(name) or not path.is_file():
        raise ValueError(f"sauvegarde introuvable : {name}")
    return path


def zip_version(path: Path) -> Optional[str]:
    """La version de la base d'une sauvegarde (None : base sans version) ; ValueError quand elle ne contient pas de
    base lisible."""
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory(prefix="nexus-v-remise-") as tmp:
        if DATABASE_NAME not in z.namelist():
            raise ValueError(f"la sauvegarde ne contient pas de base ({DATABASE_NAME}) : {path.name}")
        copy = Path(tmp) / DATABASE_NAME
        copy.write_bytes(z.read(DATABASE_NAME))
        try:
            return migrations.stored_version(copy)
        except sqlite3.Error as e:
            raise ValueError(f"la base de la sauvegarde est illisible : {e}") from None


def files_target(folder: Path) -> Path:
    """Le dossier des fichiers importés d'après le config.json du dossier de la base (general.storage_dir, relatif
    au dossier fichiers-references de la base, « . » par défaut)."""
    try:
        general = json.loads((folder / CONFIG_NAME).read_text(encoding="utf-8")).get("general") or {}
    except (OSError, ValueError, AttributeError):
        general = {}
    storage = Path(str(general.get("storage_dir") or "."))
    return (storage if storage.is_absolute() else folder / STORAGE_FOLDER / storage).resolve()


def restore(folder, path: Path) -> bool:
    """Remet la base et la configuration de la sauvegarde `path` dans le dossier de la base (fermée), puis, quand la
    sauvegarde en contient, les fichiers importés : chaque sous-dossier de type qu'elle contient remplace celui du
    dossier des fichiers importés. Renvoie vrai quand des fichiers importés ont été remis.
    Exigences : NXV_BASE_REQ_007, NXV_CONF_REQ_026, NXV_INSTALL_REQ_027."""
    folder = Path(folder)
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        for name in names:   # un nom qui sortirait du dossier n'est pas remis
            parts = PurePosixPath(name).parts
            if name.startswith("/") or ".." in parts or (parts and ":" in parts[0]):
                raise ValueError(f"sauvegarde refusée : chemin interdit « {name} »")
        for suffix in ("-wal", "-shm"):
            (folder / (DATABASE_NAME + suffix)).unlink(missing_ok=True)
        for name in (DATABASE_NAME, CONFIG_NAME):
            if name in names:
                (folder / name).write_bytes(z.read(name))
        files = [name for name in names if name.startswith(FILES_PREFIX) and not name.endswith("/")]
        if not files:
            return False
        target = files_target(folder)
        for kind in sorted({PurePosixPath(name).parts[1] for name in files}):
            shutil.rmtree(target / kind, ignore_errors=True)
        for name in files:
            out = target.joinpath(*PurePosixPath(name).parts[1:])
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(z.read(name))
    return True
