#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""La liste des bases connues de NEXUS-V et la dernière ouverte, dans bases.json, à la racine du dossier de NEXUS-V :

    {"format": 1, "bases": ["D:\\bases\\release-A", "D:\\bases\\release-B"], "derniere": "D:\\bases\\release-A"}

Chaque base est un dossier hors du dossier de NEXUS-V : sa base de données (nexus-v.db), sa configuration
(config.json), son journal (base.log), ses sauvegardes et ses fichiers importés. Son nom, montré dans l'en-tête de la
page, est le nom de son dossier. Une base s'ajoute à la liste (base existante), s'y crée (dossier vide, avec la release
qu'elle va gérer) ou en est retirée sans que ses fichiers soient supprimés.

Un bases.json illisible n'est pas écrasé sans copie : il est gardé sous bases-illisible.json à la première
modification de la liste.

Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_024, NXV_CONF_REQ_025.
"""
import json
import os
import re
import shutil
from pathlib import Path
from typing import Optional

from donnees.configuration import Configuration
from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, NexusDatabase

LIST_NAME = "bases.json"
UNREADABLE_NAME = "bases-illisible.json"
FORMAT = 1


def same_folder(a, b) -> bool:
    """Vrai quand deux chemins désignent le même dossier (casse ignorée sous Windows)."""
    return os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))


def default_name(project, release) -> str:
    """Le nom proposé pour le dossier d'une nouvelle base : « base-<projet>-<release> », sans les parties vides ; les
    caractères interdits dans un nom de dossier sont remplacés par « - ».
    Exigence : NXV_CONF_REQ_027."""
    parts = ["base"] + [str(p).strip() for p in (project, release) if str(p or "").strip()]
    return re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", "-".join(parts)).strip(" .")


def is_base(folder) -> bool:
    """Vrai quand le dossier contient une base de NEXUS-V (nexus-v.db)."""
    return (Path(folder) / DATABASE_NAME).is_file()


class BaseList:
    """Les bases connues (bases.json) : lecture, ajout, création, retrait et dernière base ouverte.
    Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_024, NXV_CONF_REQ_025."""

    def __init__(self, app_dir):
        """app_dir : le dossier de NEXUS-V, qui garde bases.json et ne doit contenir aucune base."""
        self.app_dir = Path(app_dir).resolve()
        self.path = self.app_dir / LIST_NAME
        self.folders: list[str] = []
        self.last: Optional[str] = None
        self.error = ""   # cause d'un bases.json illisible
        self.read()

    def read(self):
        """Lit bases.json ; absent, la liste est vide ; illisible, elle est vide et la cause est gardée dans error."""
        self.folders, self.last, self.error = [], None, ""
        if not self.path.is_file():
            return
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or data.get("format") != FORMAT or not isinstance(data.get("bases"), list):
                raise ValueError(f"format inattendu (format {FORMAT} attendu)")
            self.folders = [str(folder) for folder in data["bases"] if isinstance(folder, str) and folder]
            last = data.get("derniere")
            self.last = last if isinstance(last, str) and any(same_folder(last, f) for f in self.folders) else None
        except (OSError, ValueError) as e:   # ValueError couvre aussi un JSON invalide
            self.error = f"la liste des bases ({self.path}) est illisible : {e}"

    def save(self):
        """Écrit bases.json d'un coup (fichier temporaire puis remplacement) ; un fichier illisible est d'abord gardé
        sous bases-illisible.json."""
        if self.error and self.path.is_file():
            shutil.copy2(self.path, self.app_dir / UNREADABLE_NAME)
        temporary = self.path.with_name(LIST_NAME + ".tmp")
        temporary.write_text(json.dumps({"format": FORMAT, "bases": self.folders, "derniere": self.last},
                                        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        os.replace(temporary, self.path)
        self.error = ""

    def entries(self) -> list[dict]:
        """Les bases de la liste : [{folder, name, found}], found faux pour une base introuvable.
        Exigence : NXV_CONF_REQ_024."""
        return [{"folder": folder, "name": Path(folder).name, "found": is_base(folder)} for folder in self.folders]

    def find(self, folder) -> Optional[str]:
        """Le dossier de la liste qui désigne `folder`, ou None."""
        return next((f for f in self.folders if same_folder(f, folder)), None)

    def check_outside(self, folder) -> Path:
        """Le dossier, absolu ; ValueError quand il est dans le dossier de NEXUS-V.
        Exigence : NXV_CONF_REQ_016."""
        if not str(folder or "").strip():
            raise ValueError("choisir le dossier de la base")
        path = Path(folder).resolve()
        if same_folder(path, self.app_dir) or any(same_folder(parent, self.app_dir) for parent in path.parents):
            raise ValueError(f"une base doit être hors du dossier de NEXUS-V ({self.app_dir}) : choisir un autre "
                             "dossier")
        return path

    def add(self, folder) -> str:
        """Ajoute une base existante à la liste (sans effet si elle y est déjà) et renvoie son dossier ; ValueError
        quand le dossier n'existe pas, ne contient pas de base ou est dans le dossier de NEXUS-V.
        Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_024."""
        path = self.check_outside(folder)
        if not path.is_dir():
            raise ValueError(f"dossier introuvable : {path}")
        if not is_base(path):
            raise ValueError(f"ce dossier ne contient pas de base NEXUS-V ({DATABASE_NAME}) : {path}")
        known = self.find(path)
        if known:
            return known
        self.folders.append(str(path))
        self.save()
        return str(path)

    def create(self, folder, release) -> str:
        """Crée une base vide dans un dossier vide (créé au besoin), avec la release qu'elle va gérer, le reste de la
        configuration à ses valeurs par défaut, puis l'ajoute à la liste et renvoie son dossier. ValueError sans
        release, avec une release invalide, ou quand le dossier n'est pas vide ou est dans le dossier de NEXUS-V ;
        rien n'est alors créé.
        Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_024."""
        release = str(release or "").strip()
        if not release:
            raise ValueError("donner la release que la base va gérer")
        path = self.check_outside(folder)
        if path.exists() and (not path.is_dir() or any(path.iterdir())):
            raise ValueError(f"le dossier n'est pas vide : choisir un dossier vide ou un nouveau dossier ({path})")
        created = not path.exists()
        sql = None
        try:
            path.mkdir(parents=True, exist_ok=True)
            sql = NexusDatabase(path / DATABASE_NAME)
            Configuration(path / CONFIG_NAME, database=sql).update({"release": release})
        except (ValueError, OSError):
            if sql is not None:
                sql.close()
                sql = None
            # Rien ne reste d'une création refusée : le dossier est vidé, et retiré s'il vient d'être créé.
            for child in path.iterdir() if path.is_dir() else []:
                shutil.rmtree(child) if child.is_dir() else child.unlink()
            if created and path.is_dir():
                path.rmdir()
            raise
        finally:
            if sql is not None:
                sql.close()
        self.folders.append(str(path))
        self.save()
        return str(path)

    def remove(self, folder) -> str:
        """Retire une base de la liste, sans toucher à ses fichiers, et renvoie son dossier ; ValueError quand elle n'y
        est pas.
        Exigence : NXV_CONF_REQ_024."""
        known = self.find(folder)
        if known is None:
            raise ValueError(f"cette base n'est pas dans la liste : {folder}")
        self.folders.remove(known)
        if self.last and same_folder(self.last, known):
            self.last = None
        self.save()
        return known

    def set_last(self, folder):
        """Retient la dernière base ouverte, rouverte au prochain démarrage (elle doit être dans la liste).
        Exigence : NXV_CONF_REQ_025."""
        known = self.find(folder)
        if known and not (self.last and same_folder(self.last, known)):
            self.last = known
            self.save()
