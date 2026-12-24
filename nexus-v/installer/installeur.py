#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""NEXUS-V — installation et mise à jour du programme.

Ce fichier est le point d'entrée (__main__.py) du fichier unique installeur-nexus-v-<version>.pyz, que fabrique
construire_installeur.py : l'archive contient aussi les images de la fenêtre, tout le programme à installer (dossier
nexus-v/ : programme/ et nexus-v.py), la documentation, les fichiers d'exemple, livraison.json (versions de la base et
du programme, commit, date) et empreintes.json (empreintes des livraisons précédentes). Rien d'autre n'est à copier
sur le poste.

L'installeur ne met à jour que le programme : il ne modifie aucune base. Chaque base est un dossier hors du dossier de
NEXUS-V, inscrit dans bases.json ; NEXUS-V la migre quand il l'ouvre. Les versions d'avant la 1.7, dont la base était
dans le dossier de NEXUS-V (fichiers-references/base), ne sont pas mises à jour : NEXUS-V s'installe alors dans un
nouveau dossier.

Lancement : double-clic sur le .pyz, ou « py installeur-nexus-v-1.7.0.pyz ». Une fenêtre (tkinter) guide
l'installation ; sans tkinter, ou avec --console, le même déroulé se fait en mode texte. Options :
    --console            mode texte ;
    --dossier DOSSIER    le dossier de NEXUS-V (celui de nexus-v.py) ;
    --oui                mode texte : ne pas demander de confirmation ;
    --projet PROJET      nouvelle installation : le projet, pour nommer le dossier de la première base ;
    --release RELEASE    nouvelle installation : la release que la première base va gérer (demandée sinon) ;
    --base DOSSIER       nouvelle installation : le dossier de la première base, hors du dossier de NEXUS-V (par
                         défaut base-<projet>-<release>, à côté du dossier de NEXUS-V) ;
    --sans-documentation mode texte : ne pas installer la documentation (installée par défaut dans le dossier
                         documentation : manuel, architecture, exigences, présentation ; ces fichiers sont remplacés) ;
    --exemples           mode texte : installer aussi les fichiers d'exemple (dossier base-test du dossier de NEXUS-V,
                         remplacé s'il existe) ;
    --essai              tester sans installer : contrôles et sauvegarde dans un dossier temporaire, rien n'est
                         modifié (case « Tester sans installer » de la page d'accueil dans la fenêtre) ;
    --revenir [NOM]      remettre une sauvegarde du programme (la plus récente sans NOM) au lieu d'installer.

Déroulé, sans rien toucher tant qu'une étape échoue :
  1. contrôles : Python 3.9 ou plus récent, SQLite 3.24 ou plus récent, openpyxl, dossier accessible, NEXUS-V arrêté,
     versions et, pour une nouvelle installation, dossier et release de la première base ;
  2. mise à jour : sauvegarde datée du programme, un fichier zip dans <dossier>/sauvegardes (programme, nexus-v.py,
     bases.json) ;
  3. installation du programme (l'ancien est mis de côté jusqu'à la fin) ;
  4. nouvelle installation : création de la première base, vide, avec sa release, dans le dossier choisi, inscrite
     dans bases.json (par programme/donnees/bases.py du programme installé) ;
  5. nettoyage : l'ancien programme est retiré (il reste dans la sauvegarde), la documentation et les fichiers
     d'exemple sont installés, l'installation est notée dans le journal du programme (nexus-v.log du dossier de
     NEXUS-V, catégorie INSTALLATION).
Avant l'installation, les fichiers Python et les documents sont comparés : ceux modifiés sur le poste depuis la
livraison installée (ses empreintes : empreintes.json de l'archive, sinon programme/livraison.json du poste) sont
signalés, ils vont être écrasés ; les fichiers en trop (sur le poste, pas dans la livraison) sont proposés à la
suppression, chacun coché par défaut (décocher pour le garder).
Un échec à l'étape 3 remet automatiquement la sauvegarde.

Compatible Python 3.9 et bibliothèque standard seulement : le poste n'a que son Python et ses bibliothèques.

Exigences : NXV_CONC_REQ_003, NXV_INSTALL_REQ_001, NXV_INSTALL_REQ_032.
"""
import argparse
import base64
import concurrent.futures
import datetime
import importlib
import json
import logging
import os
import queue
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import threading
import urllib.request
import zipfile
from pathlib import Path
from typing import Callable, Literal, Optional

ARCHIVE = Path(__file__).resolve().parent   # le .pyz (ou le dossier de ce fichier, lancé hors archive)
PAYLOAD = "nexus-v/"                         # le programme livré, dans l'archive
DOCS = "documentation"                       # la documentation, dans l'archive et dans le dossier de NEXUS-V
TESTS = "base-test"                          # les fichiers d'exemple, dans l'archive et dans le dossier de NEXUS-V
# Le dossier de la base des versions d'avant la 1.7, dans le dossier de NEXUS-V : ces versions ne se mettent pas à
# jour (NEXUS-V s'installe alors dans un nouveau dossier).
LEGACY_BASE = Path("fichiers-references") / "base"
LOG_NAME = "nexus-v.log"
BASES_LIST = "bases.json"   # la liste des bases connues, à la racine du dossier de NEXUS-V (programme/donnees/bases.py)
BACKUPS = "sauvegardes"
CHECK_TITLES = ("Python", "SQLite", "openpyxl", "Dossier", "NEXUS-V arrêté", "Versions", "Dossier de la base",
                "Release", "Place sur le disque")   # titres des contrôles (largeur de leur colonne dans la fenêtre)
PORTS = range(8000, 8100)    # ports où chercher un NEXUS-V en marche (et celui de la configuration)
MIN_PYTHON, MIN_SQLITE = (3, 9), (3, 24, 0)
NO_WINDOW = 0x08000000 if os.name == "nt" else 0   # CREATE_NO_WINDOW : pas de console pour les sous-processus


# --------------------------------------------------------------------------- #
# Archive livrée
# --------------------------------------------------------------------------- #

def delivery() -> dict:
    """livraison.json de l'archive : version (de la base), programme (sa version), commit, date. Lancé hors archive : lu à côté.
    Exigence : NXV_LIVR_REQ_003."""
    try:
        if zipfile.is_zipfile(ARCHIVE):
            with zipfile.ZipFile(ARCHIVE) as z:
                return json.loads(z.read("livraison.json").decode("utf-8"))
        return json.loads((ARCHIVE / "livraison.json").read_text(encoding="utf-8"))
    except (OSError, KeyError, ValueError):
        return {"version": "?", "commit": "inconnu", "date": ""}


def program_text(info: dict) -> str:
    """Le programme livré (delivery) ou installé (installed) : sa version et son commit, « 1.6.0, abc1234 (branche
    main) » ; le commit seul pour une livraison d'avant la 1.6.0, qui n'a pas de version du programme.
    Exigence : NXV_LIVR_REQ_005."""
    commit = info.get("commit") or "commit inconnu"
    return f"{info['programme']}, {commit}" if info.get("programme") else commit


def extract_payload(target: Path):
    """Copie le programme livré (programme/ et nexus-v.py) dans `target`.
    Exigence : NXV_CONC_REQ_010."""
    if zipfile.is_zipfile(ARCHIVE):
        with zipfile.ZipFile(ARCHIVE) as z:
            for info in z.infolist():
                if not info.filename.startswith(PAYLOAD) or info.is_dir():
                    continue
                path = target / info.filename[len(PAYLOAD):]
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, open(path, "wb") as dst:
                    shutil.copyfileobj(src, dst)
    else:
        shutil.copytree(ARCHIVE / PAYLOAD, target, dirs_exist_ok=True)


def extract_folder(target: Path, name: str, replace: bool) -> int:
    """Installe un dossier livré (documentation, base-test) dans target/<name> ; replace : le dossier est d'abord
    retiré, sinon seuls les fichiers livrés sont remplacés. Renvoie le nombre de fichiers installés.
    Exigence : NXV_INSTALL_REQ_017."""
    folder = target / name
    if replace and folder.exists():
        shutil.rmtree(folder)
    count = 0
    if zipfile.is_zipfile(ARCHIVE):
        with zipfile.ZipFile(ARCHIVE) as z:
            for info in z.infolist():
                if not info.filename.startswith(name + "/") or info.is_dir():
                    continue
                path = target / info.filename
                path.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, open(path, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                count += 1
    elif (ARCHIVE / name).is_dir():
        shutil.copytree(ARCHIVE / name, folder, dirs_exist_ok=True)
        count = sum(1 for p in (ARCHIVE / name).rglob("*") if p.is_file())
    return count


# --------------------------------------------------------------------------- #
# État d'une installation
# --------------------------------------------------------------------------- #

def asset(name) -> Optional[bytes]:
    """Une image livrée (dossier images de l'archive, ou à côté de ce fichier) ; None si elle manque."""
    try:
        if zipfile.is_zipfile(ARCHIVE):
            with zipfile.ZipFile(ARCHIVE) as z:
                return z.read("images/" + name)
        return (ARCHIVE / "images" / name).read_bytes()
    except (OSError, KeyError):
        return None


def journal(target: Path, message):
    """Une entrée dans le journal du programme (nexus-v.log, à la racine du dossier de NEXUS-V), au format de
    journal.py, catégorie INSTALLATION.
    Exigence : NXV_INSTALL_REQ_018."""
    try:
        target.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(target / LOG_NAME, "a", encoding="utf-8") as f:
            text = str(message).replace("\r", "").rstrip("\n").replace("\n", "\n    ")   # comme journal.py
            f.write(f"{stamp} | {'INFO':<6} | {'INSTALLATION':<8} | {text}\n")
    except OSError:
        pass


def installed(target: Path) -> dict:
    """Ce qui est installé dans `target` : programme (version, version de base attendue, commit), base d'une version
    d'avant la 1.7 encore dans le dossier (legacy), sauvegardes."""
    prog = target / "programme"
    version, program, commit = None, None, None
    try:
        code = (prog / "donnees" / "nexus_db.py").read_text(encoding="utf-8")
        m = re.search(r'^SCHEMA_VERSION = "([^"]+)"', code, re.M)
        version = m[1] if m else "?"
        revision = re.search(r"^REVISION = (\d+)$", code, re.M)
        program = f"{version}.{revision[1]}" if revision else None
    except OSError:
        pass
    try:
        commit = (prog / "commit.txt").read_text(encoding="utf-8").strip().splitlines()[0]
        commit = re.sub(r"^([0-9a-f]{7})[0-9a-f]{33}\b", r"\1", commit)   # hash complet d'un ancien commit.txt
    except (OSError, IndexError):
        commit = None
    return {"exists": (target / "nexus-v.py").is_file() or prog.is_dir(), "program_version": version,
            "programme": program, "commit": commit, "legacy": (target / LEGACY_BASE).exists(),
            "backups": backups(target)}


def backups(target: Path) -> list:
    """Les sauvegardes du programme dans `target` (fichiers zip), la plus récente d'abord : [(fichier, infos)].
    Exigence : NXV_INSTALL_REQ_022."""
    out = []
    folder = target / BACKUPS
    for f in sorted(folder.glob("*.zip"), reverse=True) if folder.is_dir() else []:
        try:
            with zipfile.ZipFile(f) as z:
                out.append((f, json.loads(z.read("sauvegarde.json").decode("utf-8"))))
        except (OSError, KeyError, ValueError, zipfile.BadZipFile):
            continue
    return out


def default_base_folder(target: Path, project="", release="") -> Path:
    """Le dossier proposé pour la première base : base-<projet>-<release> à côté du dossier de NEXUS-V, sans les
    parties vides ; le même nom que programme/donnees/bases.py (default_name).
    Exigence : NXV_INSTALL_REQ_016."""
    parts = ["base"] + [str(p).strip() for p in (project, release) if str(p or "").strip()]
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", "-".join(parts)).strip(" .")
    return Path(target).resolve().parent / name


def default_target() -> Path:
    """Le dossier proposé : celui de l'installeur s'il contient NEXUS-V, sinon son sous-dossier nexus-v."""
    here = ARCHIVE.parent
    for d in (here, here / "nexus-v", here.parent):
        if (d / "nexus-v.py").is_file():
            return d
    return here / "nexus-v"


# --------------------------------------------------------------------------- #
# Contrôles
# --------------------------------------------------------------------------- #

def running_servers() -> list:
    """Les NEXUS-V qui répondent sur 127.0.0.1 (ports PORTS) : [(port, dossier)]. Le dossier est celui du programme
    pour un NEXUS-V 1.7 ou plus récent (/api/base), celui de sa base pour un plus ancien (/api/info).
    Exigence : NXV_INSTALL_REQ_004."""
    def read(port, route):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}{route}", timeout=2) as r:
                info = json.loads(r.read().decode("utf-8"))
            return info if isinstance(info, dict) else None
        except (OSError, ValueError):
            return None

    def probe_port(port):
        with socket.socket() as s:
            s.settimeout(0.05)
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return None
        info = read(port, "/api/base")
        if info and info.get("app_dir"):
            return port, info["app_dir"]
        info = read(port, "/api/info")
        if info and "base" in info:
            return port, info.get("base") or ""
        return None

    # Les ports sont essayés en parallèle : un par un, la centaine de ports prend plusieurs secondes.
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as pool:
        return [hit for hit in pool.map(probe_port, PORTS) if hit is not None]


def inside(path, folder) -> bool:
    """Vrai quand `path` est `folder` ou un de ses sous-dossiers."""
    try:
        p, f = Path(path).resolve(), Path(folder).resolve()
        return p == f or f in p.parents
    except OSError:
        return False


def mine(target: Path, servers: list) -> list:
    """Les ports des NEXUS-V en marche lancés depuis `target` (ou ouverts sur une base qu'il contient)."""
    return [p for p, folder in servers if folder and inside(folder, target)]


def check_base_folder(target: Path, folder) -> Optional[str]:
    """La cause d'un refus du dossier de la première base, ou None : il doit être hors du dossier de NEXUS-V, vide ou
    à créer, et accessible en écriture.
    Exigences : NXV_CONF_REQ_016, NXV_INSTALL_REQ_016."""
    if not str(folder or "").strip():
        return "choisir le dossier de la première base"
    path = Path(folder).resolve()
    if inside(path, target):
        return f"la base doit être hors du dossier de NEXUS-V ({Path(target).resolve()}) : choisir un autre dossier"
    if path.exists() and (not path.is_dir() or any(path.iterdir())):
        return f"le dossier {path} n'est pas vide : choisir un dossier vide ou un nouveau dossier"
    probe = next((p for p in [path, *path.parents] if p.exists()), None)
    try:
        with tempfile.TemporaryFile(dir=probe):
            pass
    except (OSError, TypeError) as e:
        return f"impossible d'écrire dans {probe} ({e})"
    return None


def checks(target: Path, step: Optional[Callable[[str, list], None]] = None, pause: float = 0.0, base_folder=None,
           release="") -> list:
    """Les contrôles avant installation : [(libellé, état, détail)], état « ok », « attention » ou « bloquant ».
    base_folder et release : le dossier et la release de la première base (nouvelle installation).
    step(message, résultats déjà obtenus) est appelé avant chaque contrôle (la fenêtre montre ce qui se fait) ;
    pause : secondes d'attente après chacun, pour qu'on ait le temps de le voir.
    Exigences : NXV_INSTALL_REQ_004, NXV_INSTALL_REQ_005, NXV_INSTALL_REQ_016, NXV_INSTALL_REQ_024."""
    out = []

    def announce(message):
        if step is not None:
            if out and pause:
                time.sleep(pause)
            step(message, list(out))

    announce("versions de Python et de SQLite")
    v = sys.version_info
    out.append(("Python", "ok" if v[:2] >= MIN_PYTHON else "bloquant",
                f"{v.major}.{v.minor}.{v.micro} ({sys.executable})"
                + ("" if v[:2] >= MIN_PYTHON else " : il faut Python 3.9 ou plus récent")))
    s = sqlite3.sqlite_version_info
    out.append(("SQLite", "ok" if s >= MIN_SQLITE else "bloquant",
                sqlite3.sqlite_version + ("" if s >= MIN_SQLITE else " : il faut SQLite 3.24 ou plus récent")))
    announce("openpyxl (lecture et écriture des classeurs Excel)")
    try:
        excel = importlib.import_module("openpyxl")
        out.append(("openpyxl", "ok", getattr(excel, "__version__", "présent")))
    except ImportError:
        out.append(("openpyxl", "bloquant", f"absent de {sys.executable} : lancer l'installeur avec le Python qui "
                                            "fait tourner NEXUS-V, ou installer openpyxl dans celui-ci "
                                            f"(\"{sys.executable}\" -m pip install openpyxl)"))
    # Le dossier doit pouvoir être écrit.
    announce("dossier accessible en écriture")
    probe = target if target.is_dir() else target.parent
    try:
        probe.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=probe):
            pass
        out.append(("Dossier", "ok", "accessible en écriture"))
    except OSError as e:
        out.append(("Dossier", "bloquant", f"impossible d'y écrire ({e})"))
    # NEXUS-V doit être arrêté : son programme ne peut pas être remplacé pendant qu'il tourne.
    announce(f"NEXUS-V en marche depuis ce dossier ? (ports {PORTS[0]} à {PORTS[-1]})")
    servers = running_servers()
    here = mine(target, servers)
    if here:
        out.append(("NEXUS-V arrêté", "bloquant", f"NEXUS-V est en marche depuis ce dossier (port {here[0]}) : "
                                                 "l'arrêter (« q » puis Entrée dans sa fenêtre), puis relancer les "
                                                 "contrôles"))
    else:
        other = [p for p, _ in servers]
        out.append(("NEXUS-V arrêté", "ok", "aucun NEXUS-V en marche depuis ce dossier"
                    + (f" (un autre NEXUS-V répond sur le port {other[0]})" if other else "")))
    # Versions : seulement celle du programme ; NEXUS-V migre chaque base à son ouverture.
    announce("versions du programme")
    state, new = installed(target), delivery()
    if state["legacy"]:
        out.append(("Versions", "bloquant", f"ce dossier contient une version d'avant la 1.7, dont la base est dans "
                                            f"le dossier de NEXUS-V ({LEGACY_BASE.as_posix()}) : elle ne se met pas "
                                            "à jour, installer NEXUS-V dans un nouveau dossier"))
    elif not state["exists"]:
        out.append(("Versions", "ok", f"nouvelle installation, programme {program_text(new)}, base "
                                      f"{new.get('version')}"))
    else:
        out.append(("Versions", "ok", f"programme {program_text(state)} → {program_text(new)} ; les bases ne "
                                      "sont pas modifiées : NEXUS-V migre chacune à son ouverture"))
    # La première base : nouvelle installation seulement.
    if not state["exists"]:
        announce("dossier et release de la première base")
        cause = check_base_folder(target, base_folder)
        out.append(("Dossier de la base", "bloquant" if cause else "ok", cause or str(Path(base_folder).resolve())))
        text = str(release or "").strip()
        out.append(("Release", "ok" if text else "bloquant",
                    text or "donner la release que la première base va gérer"))
    # Place : le programme, sa sauvegarde et la documentation.
    announce("place sur le disque")
    try:
        need = 50 * 2 ** 20
        free = shutil.disk_usage(probe).free
        out.append(("Place sur le disque", "ok" if free > need else "bloquant",
                    f"{free // 2 ** 20} Mo libres, {need // 2 ** 20} Mo nécessaires"))
    except OSError:
        pass
    if step is not None and pause:
        time.sleep(pause)
    return out


# --------------------------------------------------------------------------- #
# Première base : créée par le programme installé (programme/donnees/bases.py)
# --------------------------------------------------------------------------- #

# Crée une base vide avec sa release, l'inscrit dans bases.json et la retient comme dernière ouverte, avec le code du
# programme installé. Arguments : dossier programme, dossier de NEXUS-V, dossier de la base, release.
BASES_CODE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from donnees.bases import BaseList
app, folder, release = sys.argv[2:5]
known = BaseList(app)
done = known.create(folder, release)
known.set_last(done)
print("RESULTAT " + json.dumps({"folder": done}))
'''


def create_base(prog: Path, app: Path, folder: Path, release: str) -> str:
    """Crée la première base dans `folder` (vide, avec sa release), par le programme installé `prog`, l'inscrit dans
    la liste des bases de `app` comme dernière ouverte et renvoie son dossier. RuntimeError avec la cause en cas
    d'échec (bases.py retire alors ce qu'il a commencé à écrire).
    Exigence : NXV_INSTALL_REQ_016."""
    done = subprocess.run([sys.executable, "-c", BASES_CODE, str(prog), str(app), str(folder), str(release)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
    line = next((x for x in done.stdout.splitlines() if x.startswith("RESULTAT ")), None)
    if done.returncode != 0 or line is None:
        error = (done.stderr.strip().splitlines() or ["erreur inconnue"])[-1]
        raise RuntimeError(re.sub(r"^\w+(Error|Exception): ", "", error))   # sans le nom de l'exception
    return json.loads(line[len("RESULTAT "):])["folder"]


# --------------------------------------------------------------------------- #
# Installation, mise à jour, retour à une sauvegarde
# --------------------------------------------------------------------------- #

def tree_hashes(folder: Path) -> dict:
    """{chemin relatif: empreinte} des fichiers d'un dossier (sans les fichiers compilés)."""
    import hashlib
    out = {}
    if folder.is_dir():
        for path in folder.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                out[path.relative_to(folder).as_posix()] = hashlib.md5(path.read_bytes()).hexdigest()
    return out


def file_hash(path: Path) -> Optional[str]:
    """L'empreinte d'un fichier, None s'il manque."""
    import hashlib
    return hashlib.md5(path.read_bytes()).hexdigest() if path.is_file() else None


FINGERPRINT = "livraison.json"   # dans programme/ : le livraison.json de la dernière livraison installée
PRINTS = "empreintes.json"       # dans l'archive : les empreintes des livraisons précédentes (installer/empreintes.json)


def previous_prints(target: Path) -> Optional[dict]:
    """Les empreintes de la livraison installée sur le poste : celles d'empreintes.json pour le même commit
    (programme/commit.txt), sinon celles gardées sur le poste (programme/livraison.json) ; None sans l'une ni l'autre.
    Exigences : NXV_INSTALL_REQ_006, NXV_INSTALL_REQ_007."""
    try:
        commit = (target / "programme" / "commit.txt").read_text(encoding="utf-8").split()[0]
        if zipfile.is_zipfile(ARCHIVE):
            with zipfile.ZipFile(ARCHIVE) as z:
                known = json.loads(z.read(PRINTS).decode("utf-8"))
        else:
            known = json.loads((ARCHIVE / PRINTS).read_text(encoding="utf-8"))
        for d in known.values():
            if d["commit"] == commit and isinstance(d["empreintes"], dict):
                return d["empreintes"]
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError):
        pass
    try:
        prints = json.loads((target / "programme" / FINGERPRINT).read_text(encoding="utf-8")).get("empreintes")
        return prints if isinstance(prints, dict) else None
    except (OSError, ValueError, AttributeError):
        return None


def delivered_prints(new: dict) -> dict:
    """Les empreintes des fichiers Python et des documents livrés : celles de livraison.json ; à défaut (livraison
    plus ancienne, lancement hors archive), calculées sur les fichiers livrés.
    Exigence : NXV_INSTALL_REQ_006."""
    if isinstance(new.get("empreintes"), dict):
        return new["empreintes"]
    import hashlib
    out = {}
    if zipfile.is_zipfile(ARCHIVE):
        with zipfile.ZipFile(ARCHIVE) as z:
            for info in z.infolist():
                name = info.filename
                key = name[len(PAYLOAD):] if name.startswith(PAYLOAD) else name if name.startswith(DOCS + "/") else None
                if key and not info.is_dir() and tracked(key):
                    out[key] = hashlib.md5(z.read(info)).hexdigest()
    else:
        for folder, prefix in ((ARCHIVE / PAYLOAD, ""), (ARCHIVE / DOCS, DOCS + "/")):
            for path in folder.rglob("*") if folder.is_dir() else []:
                key = prefix + path.relative_to(folder).as_posix()
                if path.is_file() and tracked(key):
                    out[key] = hashlib.md5(path.read_bytes()).hexdigest()
    return out


def tracked(key: str) -> bool:
    """Les fichiers suivis par empreinte : Python (nexus-v.py, programme/) et documents (documentation/).
    Exigence : NXV_INSTALL_REQ_006."""
    return (key.startswith(DOCS + "/") or key.endswith(".py")) and "__pycache__" not in key.split("/")


def local_prints(target: Path, docs: bool) -> dict:
    """Les empreintes des fichiers suivis présents dans `target` (documentation seulement avec `docs`).
    Exigence : NXV_INSTALL_REQ_006."""
    out = {}
    folders = [(target / "programme", "programme/")] + ([(target / DOCS, DOCS + "/")] if docs else [])
    for folder, prefix in folders:
        for path in folder.rglob("*") if folder.is_dir() else []:
            key = prefix + path.relative_to(folder).as_posix()
            if path.is_file() and tracked(key):
                out[key] = file_hash(path)
    if (target / "nexus-v.py").is_file():
        out["nexus-v.py"] = file_hash(target / "nexus-v.py")
    return out


def file_review(target: Path, new: dict, docs: bool) -> dict:
    """Comparaison avant installation, pour les fichiers Python et les documents :
    modified : fichiers modifiés sur le poste depuis la livraison installée (ses empreintes, previous_prints),
               qui vont être écrasés par la nouvelle livraison ;
    extra    : fichiers en trop, présents sur le poste mais pas dans la nouvelle livraison (à supprimer, au choix) ;
    previous : False quand les empreintes de la livraison installée sont inconnues : modified est alors vide.
    Exigences : NXV_INSTALL_REQ_006, NXV_INSTALL_REQ_007, NXV_INSTALL_REQ_009."""
    previous = previous_prints(target)
    delivered = {k: v for k, v in delivered_prints(new).items() if docs or not k.startswith(DOCS + "/")}
    here = local_prints(target, docs)
    modified = sorted(k for k, h in (previous or {}).items()
                      if k in delivered and k in here and here[k] != h)
    # Sans liste des fichiers livrés, rien n'est proposé à la suppression.
    extra = sorted(k for k in here if k not in delivered) if delivered else []
    return {"modified": modified, "extra": extra, "previous": isinstance(previous, dict)}


def touched_files(before: dict, after: dict, label: str) -> list:
    """Les lignes du journal pour un dossier comparé avant et après (tree_hashes).
    Exigence : NXV_INSTALL_REQ_018."""
    added: list[str] = sorted(str(k) for k in set(after) - set(before))
    removed: list[str] = sorted(str(k) for k in set(before) - set(after))
    changed: list[str] = sorted(str(k) for k in set(before) & set(after) if before[k] != after[k])
    lines = []
    for what, names in (("ajoutés", added), ("modifiés", changed), ("retirés", removed)):
        if names:
            lines.append(f"{label} : {len(names)} fichier(s) {what} : " + ", ".join(names))
    return lines or [f"{label} : inchangé"]


STEPS = ["Sauvegarde du programme", "Installation du programme", "Création de la première base", "Nettoyage"]


class Installer:
    """Fait l'installation ou la mise à jour du programme de `target`, en rendant compte par `report(kind, *args)` :
    ("step", n, état) avec état « en cours », « fait », « sans objet » ou « échec » ; ("log", texte)."""

    def __init__(self, target: Path, report: Callable[..., None], tests=False, docs=True, pause=0.0, keep=(),
                 base_folder=None, release=""):
        """pause : secondes d'attente après chaque message (la fenêtre : 1 s, pour qu'on ait le temps de les lire) ;
        keep : les fichiers en trop (file_review, « extra ») que l'utilisateur garde ; les autres sont supprimés ;
        base_folder, release : le dossier et la release de la première base (nouvelle installation)."""
        self.target, self.report, self.tests, self.docs = target, report, tests, docs
        self.keep = set(keep)
        self.base_folder = Path(base_folder).resolve() if base_folder else None
        self.release = str(release or "").strip()
        self.review: dict = {"modified": [], "extra": [], "previous": False}
        self.removed: list = []
        self.pause = pause
        self.tests_installed = self.docs_installed = 0
        self.stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
        self.new = delivery()
        self.before = installed(target)
        self.backup: Optional[Path] = None
        self.base: Optional[str] = None

    def log(self, text):
        self.report("log", text)
        if self.pause:
            time.sleep(self.pause)

    def run(self, dry=False) -> dict:
        """Le déroulé complet ; renvoie un compte rendu. RuntimeError en cas d'échec (la sauvegarde a été remise
        quand le programme avait commencé à changer). Avec `dry` (essai) : sauvegarde dans un dossier temporaire et
        lecture du programme livré, puis arrêt ; rien n'est écrit dans le dossier de NEXUS-V.
        Exigences : NXV_INSTALL_REQ_011, NXV_INSTALL_REQ_013, NXV_INSTALL_REQ_015, NXV_INSTALL_REQ_016,
        NXV_INSTALL_REQ_020, NXV_INSTALL_REQ_032."""
        t = self.target
        update = self.before["exists"]
        tmp = Path(tempfile.mkdtemp(prefix="nexus-v-installation-"))
        old_prog = t / f"programme.ancien-{self.stamp}"
        touched = False
        step = 0
        try:
            if self.before["legacy"]:
                raise RuntimeError(f"ce dossier contient une version d'avant la 1.7 ({LEGACY_BASE.as_posix()}) : "
                                   "installer NEXUS-V dans un nouveau dossier")
            if not update:
                cause = check_base_folder(t, self.base_folder) or (
                    None if self.release else "donner la release que la première base va gérer")
                if cause:
                    raise RuntimeError(cause)
            # 1. Sauvegarde du programme
            self.report("step", step, "en cours")
            if update:
                self.backup = self.save(tmp if dry else None)
                self.log("sauvegarde possible (essai : faite dans un dossier temporaire, effacée à la fin)" if dry
                         else f"sauvegarde : {self.backup}")
                self.report("step", step, "fait")
            else:
                self.report("step", step, "sans objet")
            self.review = file_review(t, self.new, self.docs)
            if self.review["modified"]:
                self.log("modifiés sur le poste depuis la livraison précédente, " + ("seraient écrasés : " if dry else
                         "écrasés : ") + ", ".join(self.review["modified"]))
            elif update and not self.review["previous"]:
                self.log("pas d'empreinte de la livraison précédente : les fichiers modifiés sur le poste ne peuvent "
                         "pas être repérés cette fois-ci (ils le seront à la prochaine livraison)")
            extra = self.review["extra"]
            if extra:
                gone = [k for k in extra if k not in self.keep]
                kept = [k for k in extra if k in self.keep]
                if gone:
                    self.log("en trop (sur le poste, pas dans la livraison), " + ("seraient supprimés : " if dry
                                                                                   else "supprimés : ")
                             + ", ".join(gone))
                if kept:
                    self.log("en trop, gardés : " + ", ".join(kept))
            if dry:
                extract_payload(tmp / "nexus-v")
                self.log(f"programme livré lisible : {program_text(self.new)}")
                for n in range(1, len(STEPS)):
                    self.report("step", n, "sans objet")
                if not update:
                    self.log(f"première base : serait créée dans {self.base_folder}, release {self.release}")
                if self.docs:
                    self.log(f"documentation : {self.new.get('docs') or 0} fichiers seraient installés dans {DOCS}")
                if self.tests:
                    self.log(f"fichiers d'exemple : {self.new.get('tests') or 0} seraient installés dans {TESTS}")
                self.log("essai terminé : rien n'a été modifié dans " + str(t))
                return {"update": update, "before": self.before, "new": self.new, "backup": None, "base": None,
                        "dry": True}
            # 2. Installation du programme : l'ancien est mis de côté (un fichier ouvert l'empêche : rien n'a changé).
            step = 1
            self.report("step", step, "en cours")
            t.mkdir(parents=True, exist_ok=True)
            prog_before = tree_hashes(t / "programme")
            launcher_before = file_hash(t / "nexus-v.py")
            if (t / "programme").exists():
                try:
                    (t / "programme").rename(old_prog)
                except OSError as e:
                    raise RuntimeError(f"le dossier programme ne peut pas être remplacé ({e}) : fermer ce qui "
                                       "l'utilise (éditeur, explorateur, NEXUS-V), puis recommencer") from None
            touched = True
            extract_payload(t)
            # Les fichiers Python en trop que l'utilisateur garde reviennent de l'ancien programme ; les autres
            # disparaissent avec lui (ils restent dans la sauvegarde).
            for key in sorted(self.keep & set(self.review["extra"])):
                if key.startswith("programme/") and (old_prog / key[len("programme/"):]).is_file():
                    (t / key).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(old_prog / key[len("programme/"):], t / key)
            # L'empreinte de cette livraison, pour repérer à la prochaine les fichiers modifiés sur le poste.
            (t / "programme" / FINGERPRINT).write_text(json.dumps(self.new, ensure_ascii=False, indent=2),
                                                       encoding="utf-8")
            self.log(f"programme installé : {program_text(self.new)}")
            self.report("step", step, "fait")
            # 3. Première base (nouvelle installation) : par le programme installé, inscrite dans bases.json.
            step = 2
            if update:
                self.report("step", step, "sans objet")
            else:
                self.report("step", step, "en cours")
                self.base = create_base(t / "programme", t, self.base_folder, self.release)
                self.log(f"première base créée : {self.base} (release {self.release})")
                self.report("step", step, "fait")
            # 4. Nettoyage : l'ancien programme (gardé dans la sauvegarde), documentation, exemples, journal.
            step = 3
            self.report("step", step, "en cours")
            shutil.rmtree(old_prog, ignore_errors=True)
            if self.docs:
                self.docs_installed = extract_folder(t, DOCS, replace=False)
                self.log(f"documentation installée dans {DOCS} : {self.docs_installed} fichiers")
            for key in self.review["extra"]:
                if key in self.keep:
                    continue
                if key.startswith(DOCS + "/") or key == "nexus-v.py":
                    try:
                        (t / key).unlink()
                    except OSError as e:
                        self.log(f"{key} n'a pas pu être supprimé ({e})")
                        continue
                self.removed.append(key)
            if self.tests:
                self.tests_installed = extract_folder(t, TESTS, replace=True)
                self.log(f"fichiers d'exemple installés dans {TESTS} : {self.tests_installed}")
            self.write_journal(update, prog_before, launcher_before)
            self.report("step", step, "fait")
        except Exception as e:
            self.report("step", step, "échec")
            reason = str(e) or e.__class__.__name__
            if touched and update and self.backup is not None:
                self.log("échec : remise de la sauvegarde…")
                try:
                    shutil.rmtree(t / "programme", ignore_errors=True)
                    if old_prog.exists():
                        old_prog.rename(t / "programme")
                    self.restore(self.backup, keep_program=True)
                    reason += " — la sauvegarde a été remise : le programme est tel qu'avant la mise à jour"
                except Exception as e2:   # noqa : on rend compte de tout
                    reason += f" — la remise de la sauvegarde a échoué ({e2}) : la remettre avec --revenir"
            elif touched and step == 2:
                reason = (f"première base non créée : {reason} — le programme est installé ; créer la base depuis "
                          "le menu des bases de NEXUS-V")
            elif not touched:
                reason += " — rien n'a été changé"
            raise RuntimeError(reason) from None
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        return {"update": update, "before": self.before, "new": self.new, "backup": self.backup, "base": self.base,
                "dry": False}

    def write_journal(self, update, prog_before, launcher_before):
        """L'installation dans le journal du programme : versions avant et après, fichiers touchés, sauvegarde,
        première base.
        Exigence : NXV_INSTALL_REQ_018."""
        t = self.target
        head = (f"mise à jour par l'installeur : programme {program_text(self.new)}"
                + (f" (avant : {program_text(self.before)})" if self.before["commit"] else "")
                if update else
                f"installation par l'installeur : programme {program_text(self.new)}")
        lines = [head, "fichiers touchés :"]
        lines += touched_files(prog_before, tree_hashes(t / "programme"), "programme")
        launcher = file_hash(t / "nexus-v.py")
        lines.append("nexus-v.py : " + ("créé" if launcher_before is None else
                                        "modifié" if launcher != launcher_before else "inchangé"))
        if self.review["modified"]:
            lines.append("modifiés sur le poste depuis la livraison précédente, écrasés : "
                         + ", ".join(self.review["modified"]))
        if self.removed:
            lines.append("en trop (sur le poste, pas dans la livraison), supprimés : " + ", ".join(self.removed))
        kept = sorted(self.keep & set(self.review["extra"]))
        if kept:
            lines.append("en trop, gardés à la demande : " + ", ".join(kept))
        if self.docs_installed:
            lines.append(f"{DOCS}/ : {self.docs_installed} fichiers de documentation installés")
        if self.tests_installed:
            lines.append(f"{TESTS}/ : {self.tests_installed} fichiers d'exemple installés (dossier remplacé)")
        if self.base:
            lines.append(f"première base créée : {self.base} (release {self.release}), inscrite dans {BASES_LIST}")
        if self.backup is not None:
            lines.append(f"{BACKUPS}/{self.backup.name} : créé")
        journal(t, "\n".join(lines))

    def save(self, into: Optional[Path] = None) -> Path:
        """Sauvegarde datée du programme, un fichier zip dans <dossier>/sauvegardes (ou dans `into`, essai) :
        programme, nexus-v.py et la liste des bases (bases.json) ; les bases elles-mêmes ne sont pas touchées.
        Exigence : NXV_INSTALL_REQ_011."""
        t = self.target
        name = f"{self.stamp}_avant-{self.new.get('programme') or self.new.get('version')}"
        stage = Path(tempfile.mkdtemp(prefix="nexus-v-sauvegarde-"))
        try:
            self.log("sauvegarde : copie du programme…")
            if (t / "programme").is_dir():
                shutil.copytree(t / "programme", stage / "programme",
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            for n in ("nexus-v.py", BASES_LIST):
                if (t / n).is_file():
                    shutil.copy2(t / n, stage / n)
            info = {"date": self.stamp, "dossier": str(t), "programme": self.before["programme"],
                    "commit": self.before["commit"], "vers": self.new.get("programme") or self.new.get("version")}
            (stage / "sauvegarde.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
            folder = into or t / BACKUPS
            folder.mkdir(parents=True, exist_ok=True)
            return self.zip_folder(stage, folder / f"{name}.zip")
        finally:
            shutil.rmtree(stage, ignore_errors=True)

    def zip_folder(self, folder: Path, archive: Path) -> Path:
        """Compresse `folder` dans `archive`."""
        files = [p for p in sorted(folder.rglob("*")) if p.is_file()]
        self.log(f"sauvegarde : compression de {len(files)} fichiers…")
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
            for p in files:
                z.write(p, p.relative_to(folder).as_posix())
        return archive

    def restore(self, archive: Path, keep_program=False):
        """Remet une sauvegarde du programme (fichier zip) : programme (sauf keep_program), nexus-v.py et bases.json.
        Exigences : NXV_INSTALL_REQ_015, NXV_INSTALL_REQ_022, NXV_INSTALL_REQ_027."""
        t = self.target
        folder = Path(tempfile.mkdtemp(prefix="nexus-v-retour-"))
        try:
            with zipfile.ZipFile(archive) as z:
                z.extractall(folder)
            if not keep_program and (folder / "programme").is_dir():
                aside = t / f"programme.remplace-{self.stamp}"
                if (t / "programme").exists():
                    (t / "programme").rename(aside)
                shutil.copytree(folder / "programme", t / "programme")
                shutil.rmtree(aside, ignore_errors=True)
            for n in ("nexus-v.py", BASES_LIST):
                if (folder / n).is_file():
                    shutil.copy2(folder / n, t / n)
        finally:
            shutil.rmtree(folder, ignore_errors=True)
        self.log(f"sauvegarde remise : {archive.name}")


def go_back(target: Path, archive: Path, report: Callable[..., None]):
    """Remet la sauvegarde du programme `archive` dans `target`, après en avoir fait une du programme actuel ; noté
    dans le journal du programme.
    Exigences : NXV_INSTALL_REQ_022, NXV_INSTALL_REQ_027."""
    inst = Installer(target, report)
    inst.new = {"version": "retour"}
    current = inst.save()
    report("log", f"programme actuel sauvegardé : {current}")
    inst.restore(archive)
    journal(target, f"retour à la sauvegarde {archive.name} par l'installeur (programme d'avant sauvegardé dans "
                    f"{current.name})")
    return current


def launch(target: Path):
    """Lance NEXUS-V dans sa propre fenêtre."""
    flags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
    subprocess.Popen([sys.executable, str(target / "nexus-v.py")], cwd=str(target), creationflags=flags)


# --------------------------------------------------------------------------- #
# Mode texte
# --------------------------------------------------------------------------- #

def use_colors() -> bool:
    """Couleurs ANSI dans une console (Windows : activées pour la console), ou dans la console de PyCharm ; jamais
    quand la sortie va dans un fichier, ni avec la variable d'environnement NO_COLOR."""
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("PYCHARM_HOSTED"):
        return True
    if not sys.stdout.isatty():
        return False
    if os.name == "nt":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            handle, mode = kernel.GetStdHandle(-11), ctypes.c_uint32()
            if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
                return False
            kernel.SetConsoleMode(handle, mode.value | 0x0004)   # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        except (AttributeError, OSError):
            return False
    return True


class LevelFormatter(logging.Formatter):
    """Format du journal de NEXUS-V : « NIVEAU  | message », les lignes suivantes alignées sous la première ; le
    niveau en couleur (INFO vert, WARNING jaune, ERROR rouge, et le message aussi pour ces deux derniers). Le même
    que celui de construire_installeur.py."""
    COLORS = {logging.INFO: "32", logging.WARNING: "33", logging.ERROR: "31"}

    def __init__(self, colors: bool):
        super().__init__()
        self.colors = colors

    def format(self, record: logging.LogRecord) -> str:
        label = f"{record.levelname:<7}"
        first, *rest = record.getMessage().split("\n")
        code = self.COLORS.get(record.levelno)
        if self.colors and code:
            head = f"\033[{code}m{label}\033[0m"
            if record.levelno >= logging.WARNING:
                first = f"\033[{code}m{first}\033[0m"
        else:
            head = label
        return f"{head} | {first}" + "".join(f"\n{' ' * len(label)} | {line}" for line in rest)


def console_logger() -> logging.Logger:
    """Le logger du mode texte : vers la sortie standard, au format du journal de NEXUS-V."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(LevelFormatter(use_colors()))
    made = logging.getLogger("nexus-v.installeur")
    made.handlers[:] = [handler]
    made.setLevel(logging.INFO)
    made.propagate = False
    return made


def ask(question: str, default=False) -> bool:
    """Question o/n du mode texte, alignée sous les messages ; réponse vide : `default` ; non sans réponse possible."""
    try:
        answer = input(f"{' ' * 7} | {question} ({'O/n' if default else 'o/n'}) ").strip().lower()
    except EOFError:
        return False
    return default if not answer else answer in ("o", "oui")


def ask_text(question: str, default="") -> str:
    """Question à réponse libre du mode texte, alignée sous les messages ; réponse vide : `default`."""
    try:
        answer = input(f"{' ' * 7} | {question}" + (f" [{default}]" if default else "") + " : ").strip()
    except EOFError:
        return default
    return answer or default


# Exigences : NXV_INSTALL_REQ_003, NXV_INSTALL_REQ_010, NXV_INSTALL_REQ_016.
def console(args) -> int:
    log = console_logger()
    target = Path(args.dossier or default_target()).resolve()
    new = delivery()
    log.info(f"NEXUS-V — installation et mise à jour (programme {program_text(new)}, base {new.get('version')})")
    log.info(f"Dossier : {target}")

    def report(kind, *a):
        if kind == "step":
            n, status = a
            if status == "échec":
                log.error(f"[{status}] {STEPS[n]}")
            elif status != "en cours":
                log.info(f"[{status}] {STEPS[n]}")
        else:
            log.info(f"    {a[0]}")

    if args.revenir is not None:
        found = backups(target)
        chosen = [d for d, _ in found if not args.revenir or d.name == args.revenir]
        if not chosen:
            log.error("Aucune sauvegarde " + (f"« {args.revenir} »" if args.revenir else "")
                      + f" dans {target / BACKUPS}")
            return 1
        if not args.oui and not ask(f"Remettre la sauvegarde {chosen[0].name} ?"):
            log.warning("Sauvegarde non remise : rien n'a été changé.")
            return 1
        go_back(target, chosen[0], report)
        log.info("Sauvegarde remise.")
        return 0
    state = installed(target)
    release, base_folder = args.release or "", args.base
    if not state["exists"] and not state["legacy"]:   # nouvelle installation : la première base
        if not release and not args.oui:
            release = ask_text("Release que la première base va gérer")
        project = args.projet or ("" if args.oui or args.base else ask_text("Projet (pour nommer le dossier de la "
                                                                            "base, peut rester vide)"))
        base_folder = args.base or str(default_base_folder(target, project, release))
        if not args.base and not args.oui:
            base_folder = ask_text("Dossier de la première base", base_folder)
    blocking = False
    levels = {"ok": log.info, "attention": log.warning, "bloquant": log.error}
    for label, status, detail in checks(target, base_folder=base_folder, release=release):
        levels.get(status, log.error)(f"{label} : {detail}")
        blocking = blocking or status == "bloquant"
    if blocking:
        log.error("Un contrôle bloque l'installation : rien n'a été changé.")
        return 1
    keep = set()
    if state["exists"]:
        review = file_review(target, new, not args.sans_documentation)
        if review["modified"]:
            log.warning("Fichiers modifiés sur le poste depuis la livraison précédente ; ils vont être écrasés : "
                        + ", ".join(review["modified"]))
        elif not review["previous"]:
            log.info("Pas d'empreinte de la livraison précédente : les fichiers modifiés sur le poste seront repérés "
                     "à la prochaine livraison.")
        if review["extra"]:
            log.warning("Fichiers en trop (sur le poste, pas dans la livraison), à supprimer : "
                        + ", ".join(review["extra"]))
            if not args.oui:   # une confirmation par fichier ; Entrée : supprimé (coché par défaut)
                keep = {k for k in review["extra"] if not ask(f"Supprimer {k} ?", default=True)}
    what = ("Tester sans installer" if args.essai else "Mettre à jour" if state["exists"] else "Installer")
    if not args.oui and not ask(f"{what} NEXUS-V dans {target} ?"):
        log.warning("Abandon : rien n'a été changé.")
        return 1
    try:
        done = Installer(target, report, args.exemples, not args.sans_documentation, keep=keep,
                         base_folder=base_folder, release=release).run(dry=args.essai)
    except RuntimeError as e:
        log.error(f"ÉCHEC : {e}")
        return 1
    if done["dry"]:
        log.info("Essai réussi : l'installation se fera correctement. Rien n'a été modifié.")
    else:
        log.info("Terminé." + (f" Sauvegarde : {done['backup']}" if done["backup"] else "")
                 + (f" Première base : {done['base']}" if done["base"] else ""))
    return 0


# --------------------------------------------------------------------------- #
# Fenêtre (tkinter)
# --------------------------------------------------------------------------- #

def bring_to_front(root):
    """Met la fenêtre au premier plan à son ouverture : lancée depuis une console ou PyCharm, Windows la laisserait
    derrière la fenêtre active. Elle est « toujours au-dessus » un court instant, puis redevient normale."""
    root.lift()
    root.attributes("-topmost", True)
    root.after(600, lambda: root.attributes("-topmost", False))
    root.after(50, root.focus_force)


# Exigence : NXV_INSTALL_REQ_002.
def window(args):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinter import font as tkfont

    blue, green, red, orange, grey = "#0d6efd", "#198754", "#c62828", "#b26a00", "#6c757d"
    icons = {"ok": ("✔", green), "attention": ("⚠", orange), "bloquant": ("✖", red),
            "fait": ("✔", green), "en cours": ("…", blue), "sans objet": ("–", grey), "échec": ("✖", red),
            "attente": ("○", grey)}
    new = delivery()
    root = tk.Tk()
    root.title("NEXUS-V — installation et mise à jour")
    root.geometry("820x680")
    root.minsize(760, 620)
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground=blue)
    style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground=grey)
    style.configure("H.TLabel", font=("Segoe UI", 11, "bold"))
    style.configure("TLabel", font=("Segoe UI", 10))
    style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
    style.configure("Trial.TCheckbutton", font=("Segoe UI", 10, "bold"), foreground=red)
    style.configure("Trial.TLabel", font=("Segoe UI", 11, "bold"), foreground=red)

    images = {}   # gardées ici : Tk n'affiche plus une image que Python a libérée

    def image(name):
        data = asset(name)
        if data and name not in images:
            try:
                images[name] = tk.PhotoImage(data=base64.b64encode(data))
            except tk.TclError:
                return None
        return images.get(name)

    # En-tête : le logo de NEXUS-V, le nom et ce qui est livré.
    head = ttk.Frame(root, padding=(20, 14, 20, 10))
    head.pack(fill="x")
    if image("logo-nexus-v.png"):
        tk.Label(head, image=images["logo-nexus-v.png"]).pack(side="left", padx=(0, 14))
        root.iconphoto(True, images["logo-nexus-v.png"])   # à la place de la plume de Tk
    titles = ttk.Frame(head)
    titles.pack(side="left", fill="x")
    ttk.Label(titles, text="NEXUS-V", style="Title.TLabel").pack(anchor="w")
    ttk.Label(titles, text=f"Installation et mise à jour — programme {program_text(new)}, base {new.get('version')}"
                           + (f", livré le {new.get('date')}" if new.get("date") else ""),
              style="Sub.TLabel").pack(anchor="w")
    ttk.Separator(root).pack(fill="x")
    # Pied de page : le logo SMS et le copyright, sous les boutons.
    sign = ttk.Frame(root, padding=(20, 6, 20, 8))
    sign.pack(side="bottom", fill="x")
    if image("logo-sms.png"):
        tk.Label(sign, image=images["logo-sms.png"]).pack(side="left", padx=(0, 10))
    ttk.Label(sign, text="Copyright © 2026 Simone & Marcel Software. Tous droits réservés.",
              style="Sub.TLabel").pack(side="left")
    ttk.Separator(root).pack(side="bottom", fill="x")
    foot = ttk.Frame(root, padding=(20, 10))
    foot.pack(side="bottom", fill="x")
    ttk.Separator(root).pack(side="bottom", fill="x")
    body = ttk.Frame(root, padding=20)
    body.pack(fill="both", expand=True)
    project = tk.StringVar(value=args.projet or "")    # nouvelle installation : projet (nom du dossier de la base)
    release = tk.StringVar(value=args.release or "")   # nouvelle installation : release de la première base
    base_folder = tk.StringVar(value=args.base or "")  # nouvelle installation : dossier de la première base
    proposed = {"folder": ""}                          # le dossier proposé, suivi tant qu'il n'est pas changé
    tests = tk.BooleanVar(value=False)        # installer aussi les fichiers d'exemple
    docs = tk.BooleanVar(value=True)          # installer la documentation
    trial = tk.BooleanVar(value=False)        # essai sans installer, choisi sur la page d'accueil
    removal: dict = {}                         # fichiers en trop : {chemin: BooleanVar}, cochée = à supprimer

    target = tk.StringVar(value=str(Path(args.dossier).resolve() if args.dossier else default_target()))
    events: "queue.Queue" = queue.Queue()

    def propose(*_):
        """Le dossier proposé pour la première base suit le projet et la release, tant qu'il n'a pas été changé."""
        if base_folder.get() in ("", proposed["folder"]):
            proposed["folder"] = str(default_base_folder(Path(target.get()), project.get(), release.get()))
            base_folder.set(proposed["folder"])

    for var in (project, release):
        var.trace_add("write", propose)

    def clear():
        for w in body.winfo_children() + foot.winfo_children():
            w.destroy()

    def trial_banner():
        """En mode essai, un bandeau rouge en tête de chaque étape : rien ne sera installé.
        Exigence : NXV_INSTALL_REQ_020."""
        if trial.get():
            ttk.Label(body, text="ESSAI — rien n'est installé ni modifié dans le dossier", style="Trial.TLabel"
                      ).pack(anchor="w", pady=(0, 8))

    def button(text, command, accent=False, side: Literal["left", "right"] = "right", state="normal"):
        b = ttk.Button(foot, text=text, command=command, style="Accent.TButton" if accent else "TButton",
                       state=state)
        b.pack(side=side, padx=4)
        return b

    def mark(parent, row, state, label, detail=""):
        icon, color = icons[state]
        tk.Label(parent, text=icon, fg=color, font=("Segoe UI", 12, "bold")).grid(row=row, column=0, sticky="nw",
                                                                                 padx=(0, 8))
        ttk.Label(parent, text=label, style="H.TLabel").grid(row=row, column=1, sticky="nw", padx=(0, 12))
        ttk.Label(parent, text=detail, wraplength=480, justify="left").grid(row=row, column=2, sticky="nw",
                                                                            pady=2)

    # ---- 1. Accueil : le dossier
    def home():
        clear()
        ttk.Label(body, text="Dossier de NEXUS-V", style="H.TLabel").pack(anchor="w")
        ttk.Label(body, text="Pour une mise à jour : le dossier qui contient nexus-v.py et programme.\n"
                             "Pour une nouvelle installation : un dossier vide ou à créer.", wraplength=700,
                  style="Sub.TLabel").pack(anchor="w", pady=(2, 8))
        row = ttk.Frame(body)
        row.pack(fill="x")
        entry = ttk.Entry(row, textvariable=target)
        entry.pack(side="left", fill="x", expand=True)

        def browse():
            d = filedialog.askdirectory(initialdir=target.get(), title="Dossier de NEXUS-V")
            if d:
                target.set(str(Path(d)))
                describe()

        ttk.Button(row, text="Parcourir…", command=browse).pack(side="left", padx=(8, 0))
        state_box = ttk.Frame(body, padding=(0, 16, 0, 8))
        state_box.pack(fill="x")
        options_box = ttk.Frame(body)
        options_box.pack(fill="x")

        def describe(*_):
            for w in state_box.winfo_children():
                w.destroy()
            t = Path(target.get())
            s = installed(t)
            if s["legacy"]:
                lines = [("Version d'avant la 1.7", f"sa base est dans le dossier de NEXUS-V "
                                                    f"({LEGACY_BASE.as_posix()}) : elle ne se met pas à jour, "
                                                    "choisir un nouveau dossier")]
            elif s["exists"]:
                lines = [("Installation trouvée", f"programme : {program_text(s)} (base attendue "
                                                  f"{s['program_version'] or '?'})"),
                         ("Après la mise à jour", f"programme {program_text(new)}, base {new.get('version')} ; "
                                                  "les bases sont migrées par NEXUS-V à leur ouverture"),
                         ("Sauvegardes", f"{len(s['backups'])} dans le dossier {BACKUPS}" if s["backups"] else "aucune")]
            else:
                lines = [("Nouvelle installation", f"NEXUS-V sera installé dans {t}")]
            for k, (a, b) in enumerate(lines):
                ttk.Label(state_box, text=a, style="H.TLabel").grid(row=k, column=0, sticky="w", padx=(0, 16),
                                                                     pady=2)
                ttk.Label(state_box, text=b, wraplength=520).grid(row=k, column=1, sticky="w")
            # Options de l'installation (elles valent aussi pour l'essai).
            for w in options_box.winfo_children():
                w.destroy()
            ttk.Label(options_box, text="Options", style="H.TLabel").pack(anchor="w")
            ttk.Checkbutton(options_box, variable=docs,
                            text=f"Installer la documentation (manuel, architecture, exigences, présentation) dans le dossier "
                                 f"{DOCS}" + (" (ses fichiers seront remplacés)" if (t / DOCS).exists() else "")
                            ).pack(anchor="w", pady=(4, 0))
            count = new.get("tests")
            ttk.Checkbutton(options_box, variable=tests,
                            text=f"Installer aussi les fichiers d'exemple{f' ({count} fichiers)' if count else ''} "
                                 f"dans le dossier {TESTS}" + (" (il sera remplacé)" if (t / TESTS).exists() else "")
                            ).pack(anchor="w", pady=(4, 0))
            if not s["exists"]:
                first_base(t)

            def trial_look():
                """Cochée, la case de l'essai passe en rouge gras : on voit tout de suite que rien ne sera installé."""
                dry_box.configure(style="Trial.TCheckbutton" if trial.get() else "TCheckbutton")

            dry_box = ttk.Checkbutton(options_box, variable=trial, command=trial_look,
                                      text="Tester sans installer : contrôles et sauvegarde dans un dossier "
                                           "temporaire, rien n'est modifié dans le dossier")
            dry_box.pack(anchor="w", pady=(4, 0))
            trial_look()
            back.configure(state="normal" if s["backups"] else "disabled")

        def first_base(t):
            """Nouvelle installation : le projet, la release et le dossier de la première base, proposé
            base-<projet>-<release> à côté du dossier de NEXUS-V tant qu'il n'a pas été changé.
            Exigence : NXV_INSTALL_REQ_016."""
            box = ttk.Frame(options_box, padding=(0, 10, 0, 4))
            box.pack(fill="x")
            ttk.Label(box, text="Première base", style="H.TLabel").grid(row=0, column=0, columnspan=3, sticky="w")
            ttk.Label(box, text="Projet").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=2)
            ttk.Entry(box, textvariable=project, width=24).grid(row=1, column=1, sticky="w")
            ttk.Label(box, text="Release").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=2)
            ttk.Entry(box, textvariable=release, width=24).grid(row=2, column=1, sticky="w")
            ttk.Label(box, text="Dossier").grid(row=3, column=0, sticky="w", padx=(0, 8), pady=2)
            ttk.Entry(box, textvariable=base_folder, width=60).grid(row=3, column=1, sticky="we")

            def choose():
                d = filedialog.askdirectory(initialdir=str(Path(t).resolve().parent),
                                            title="Dossier de la première base")
                if d:
                    base_folder.set(str(Path(d)))

            ttk.Button(box, text="Parcourir…", command=choose).grid(row=3, column=2, padx=(8, 0))
            ttk.Label(box, text="Hors du dossier de NEXUS-V, vide ou à créer ; la release est obligatoire.",
                      style="Sub.TLabel").grid(row=4, column=1, columnspan=2, sticky="w")

            propose()

        entry.bind("<FocusOut>", describe)
        entry.bind("<Return>", describe)
        button("Fermer", root.destroy, side="left")
        back = button("Revenir à une sauvegarde…", restore_page, side="left")

        button("Suivant >", check_page, accent=True)
        describe()

    # ---- 2. Contrôles
    # Exigences : NXV_INSTALL_REQ_004, NXV_INSTALL_REQ_005.
    def check_page():
        clear()
        trial_banner()
        ttk.Label(body, text="Contrôles", style="H.TLabel").pack(anchor="w")
        ttk.Label(body, text="Rien n'est modifié pendant les contrôles.", style="Sub.TLabel").pack(anchor="w",
                                                                                                  pady=(2, 10))
        # Les contrôles tournent à part (quelques secondes : versions, place, NEXUS-V en marche…) ; la page le dit.
        waiting = ttk.Label(body, text="Contrôles en cours…")
        waiting.pack(anchor="w")
        bar = ttk.Progressbar(body, mode="indeterminate")
        bar.pack(fill="x", pady=(6, 0))
        bar.start(12)
        grid = ttk.Frame(body)
        grid.pack(fill="x")
        # La colonne des titres a d'emblée la largeur du plus long : elle ne s'élargit pas au fil des contrôles.
        heading = tkfont.Font(font=("Segoe UI", 11, "bold"))
        grid.columnconfigure(0, minsize=heading.measure("✔") + 12)
        grid.columnconfigure(1, minsize=max(heading.measure(t) for t in CHECK_TITLES) + 16)
        button("Quitter", root.destroy, side="left")
        button("< Précédent", home, side="left")
        go = button("Suivant >", summary_page, accent=True, state="disabled")
        again = button("Relancer les contrôles", check_page, state="disabled")
        results: "queue.Queue" = queue.Queue()
        t = Path(target.get())
        shown = [0]   # nombre de contrôles déjà affichés

        def run_checks():
            results.put(("done", checks(t, lambda message, so_far: results.put(("step", message, so_far)),
                                         base_folder=base_folder.get(), release=release.get(),
                                         pause=1.0)))

        threading.Thread(target=run_checks, daemon=True).start()

        def add_rows(found):
            for k in range(shown[0], len(found)):
                label, state, detail = found[k]
                mark(grid, k, state, label, detail)
            shown[0] = len(found)

        def show():
            if not grid.winfo_exists():   # page quittée entre-temps
                return
            try:
                while True:
                    event = results.get_nowait()
                    if event[0] == "step":
                        waiting.configure(text=f"Contrôle en cours : {event[1]}…")
                        add_rows(event[2])
                        continue
                    found = event[1]
                    break
            except queue.Empty:
                root.after(100, show)
                return
            bar.stop()
            bar.destroy()
            waiting.destroy()
            add_rows(found)
            blocking = any(s == "bloquant" for _, s, _ in found)
            if blocking:
                ttk.Label(body, text="Un contrôle bloque l'installation : le corriger, puis relancer les contrôles.",
                          foreground=red).pack(anchor="w", pady=(14, 0))
            go.configure(state="disabled" if blocking else "normal")
            again.configure(state="normal")

        show()

    # ---- 3. Résumé
    def summary_page():
        clear()
        t = Path(target.get())
        s = installed(t)
        update = s["exists"]
        trial_banner()
        ttk.Label(body, text="Mise à jour" if update else "Nouvelle installation", style="H.TLabel").pack(anchor="w")
        text = ([f"Programme : {program_text(s)}  →  {program_text(new)}",
                 "Bases : pas modifiées ; NEXUS-V migre chacune à son ouverture", "",
                 "Étapes :",
                 f"  1. sauvegarde du programme dans un fichier zip du dossier {BACKUPS} : programme, nexus-v.py et "
                 f"la liste des bases ({BASES_LIST}) ;",
                 "  2. installation du nouveau programme ;",
                 "  3. nettoyage, noté dans le journal du programme (nexus-v.log).", "",
                 "En cas d'échec à l'étape 2, la sauvegarde est remise automatiquement."]
                if update else
                [f"Programme : {program_text(new)}",
                 f"Première base : {base_folder.get()}, release {release.get()}, version {new.get('version')}, "
                 "créée vide avec sa configuration par défaut", "",
                 "Les fichiers à importer (exigences, plans, STDHL, fiches Robot, résultats) s'importent ensuite depuis "
                 "la page Accueil de NEXUS-V. D'autres bases se créent depuis le menu des bases, en haut de la page."])
        ttk.Label(body, text="\n".join(text), justify="left", wraplength=720).pack(anchor="w", pady=(8, 0))
        chosen = ([f"documentation (dossier {DOCS})"] if docs.get() else []) \
            + ([f"fichiers d'exemple (dossier {TESTS})"] if tests.get() else [])
        ttk.Label(body, text="Options : " + (", ".join(chosen) if chosen else "aucune")
                  + " (à changer sur la page d'accueil)", style="Sub.TLabel", wraplength=720).pack(anchor="w",
                                                                                              pady=(10, 0))
        files_box(t, update)
        button("Quitter", root.destroy, side="left")
        button("< Précédent", check_page, side="left")
        if trial.get():
            button("Lancer l'essai", lambda: progress_page(dry=True), accent=True)
        else:
            button("Mettre à jour" if update else "Installer", progress_page, accent=True)

    def files_box(t, update):
        """Sous le résumé d'une mise à jour : les fichiers modifiés sur le poste (écrasés) et les fichiers en trop
        (sur le poste, pas dans la livraison), chacun avec sa case, cochée (supprimé) par défaut ; décocher pour garder."""
        removal.clear()
        if not update:
            return
        review = file_review(t, new, docs.get())
        if review["modified"]:
            ttk.Label(body, text="Modifiés sur le poste depuis la livraison précédente, ces fichiers vont être "
                                 "écrasés : " + ", ".join(review["modified"]), foreground=orange, wraplength=720,
                      justify="left").pack(anchor="w", pady=(10, 0))
        elif not review["previous"]:
            ttk.Label(body, text="Pas d'empreinte de la livraison précédente : les fichiers modifiés sur le poste "
                                 "seront repérés à la prochaine livraison.", style="Sub.TLabel", wraplength=720
                      ).pack(anchor="w", pady=(10, 0))
        if not review["extra"]:
            return
        ttk.Label(body, text="Fichiers en trop (sur le poste, pas dans la livraison) : ils seront supprimés ; "
                             "décocher ceux à garder :",
                  foreground=orange, wraplength=720).pack(anchor="w", pady=(10, 2))
        frame = ttk.Frame(body)
        frame.pack(fill="both", expand=True)
        canvas = tk.Canvas(frame, height=min(24 * len(review["extra"]), 150), highlightthickness=0)
        inner = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=inner, anchor="nw")
        if len(review["extra"]) > 6:
            bar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
            canvas.configure(yscrollcommand=bar.set)
            bar.pack(side="right", fill="y")
            inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.pack(side="left", fill="both", expand=True)
        for key in review["extra"]:
            removal[key] = tk.BooleanVar(value=True)
            ttk.Checkbutton(inner, text=key, variable=removal[key]).pack(anchor="w")

    # ---- 4. Avancement
    # Exigences : NXV_INSTALL_REQ_019, NXV_INSTALL_REQ_020.
    def progress_page(dry=False):
        clear()
        t = Path(target.get())
        trial_banner()
        ttk.Label(body, text="Essai en cours (rien n'est modifié)…" if dry else "Installation en cours…",
                  style="H.TLabel").pack(anchor="w")
        # Ce qui se fait en ce moment, toujours visible : le dernier message de l'installeur.
        current = ttk.Label(body, text="Démarrage…", style="Sub.TLabel", wraplength=740, justify="left")
        current.pack(anchor="w", pady=(2, 0))
        bar = ttk.Progressbar(body, mode="indeterminate")
        bar.pack(fill="x", pady=(6, 4))
        bar.start(12)
        grid = ttk.Frame(body, padding=(0, 4))
        grid.pack(fill="x")
        rows, times = [], []
        names = STEPS
        for k, name in enumerate(names):
            icon = tk.Label(grid, text=icons["attente"][0], fg=icons["attente"][1], font=("Segoe UI", 11, "bold"))
            icon.grid(row=k, column=0, sticky="w", padx=(0, 8))
            ttk.Label(grid, text=name).grid(row=k, column=1, sticky="w")
            elapsed = ttk.Label(grid, text="", style="Sub.TLabel")
            elapsed.grid(row=k, column=2, sticky="w", padx=(12, 0))
            rows.append(icon)
            times.append(elapsed)
        # L'étape en cours (-1 : aucune) et son départ, pour le temps écoulé.
        running: dict[str, int] = {"step": -1}
        started: dict[str, float] = {"at": 0.0}
        log = tk.Text(body, height=6, font=("Consolas", 9), relief="flat", background="#f6f8fa", wrap="word")
        log.pack(fill="both", expand=True, pady=(6, 0))

        def work():
            try:
                keep = {k for k, v in removal.items() if not v.get()}
                events.put(("done", Installer(t, lambda *a: events.put(a), tests.get(), docs.get(), pause=1.0,
                                                keep=keep, base_folder=base_folder.get(),
                                                release=release.get()).run(dry=dry)))
            except RuntimeError as e:
                events.put(("failed", str(e)))
            except Exception as e:   # noqa : tout est rendu à la fenêtre
                events.put(("failed", f"{e.__class__.__name__} : {e}"))

        def poll():
            try:
                while True:
                    ev = events.get_nowait()
                    if ev[0] == "step":
                        symbol, color = icons[ev[2]]
                        rows[ev[1]].configure(text=symbol, fg=color)
                        if ev[2] == "en cours":
                            running["step"] = ev[1]
                            started["at"] = time.monotonic()
                            current.configure(text=f"{names[ev[1]]}…")
                        elif running["step"] == ev[1]:
                            took = time.monotonic() - started["at"]
                            times[ev[1]].configure(text=f"{took:.0f} s" if took >= 1 else "")
                            running["step"] = -1
                    elif ev[0] == "log":
                        log.insert("end", ev[1] + "\n")
                        log.see("end")
                        current.configure(text=ev[1])
                    else:
                        bar.stop()
                        end_page(ev[0] == "done", ev[1], log.get("1.0", "end").strip())
                        return
            except queue.Empty:
                pass
            if running["step"] >= 0:   # l'étape en cours montre qu'elle avance
                times[running["step"]].configure(text=f"en cours depuis {time.monotonic() - started['at']:.0f} s")
            root.after(100, poll)

        threading.Thread(target=work, daemon=True).start()
        root.protocol("WM_DELETE_WINDOW", lambda: None)   # pas de fermeture pendant l'installation
        poll()

    # ---- 5. Compte rendu
    # Exigence : NXV_INSTALL_REQ_021.
    def end_page(ok, data, journal_text):
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        clear()
        t = Path(target.get())
        trial_banner()
        if ok and data["dry"]:
            ttk.Label(body, text="Essai réussi : " + ("la mise à jour" if data["update"] else "l'installation")
                      + " passera", style="H.TLabel", foreground=green).pack(anchor="w")
            lines = ["Rien n'a été modifié dans le dossier de NEXUS-V.", "",
                     "Vérifié : " + ("sauvegarde du programme possible, " if data["update"] else
                                     f"dossier de la première base utilisable ({base_folder.get()}), ")
                     + "programme livré lisible."]
            ttk.Label(body, text="\n".join(lines), justify="left", wraplength=720).pack(anchor="w", pady=(8, 8))
            log = tk.Text(body, height=8, font=("Consolas", 9), relief="flat", background="#f6f8fa", wrap="word")
            log.insert("1.0", journal_text)
            log.pack(fill="both", expand=True)
            button("Fermer", root.destroy, side="left")

            def for_real():
                """Après un essai réussi, la vraie installation, sans repasser par les pages : les contrôles sont
                refaits en arrière-plan (NEXUS-V a pu être relancé entre-temps), puis l'installation démarre ; si un
                contrôle bloque, la page des contrôles l'affiche."""
                trial.set(False)
                clear()
                ttk.Label(body, text="Contrôles avant l'installation…", style="H.TLabel").pack(anchor="w")
                ttk.Label(body, text="Rien n'est modifié pendant les contrôles.", style="Sub.TLabel").pack(anchor="w")
                bar = ttk.Progressbar(body, mode="indeterminate")
                bar.pack(fill="x", pady=(8, 0))
                bar.start(12)
                found: "queue.Queue" = queue.Queue()
                threading.Thread(target=lambda: found.put(checks(t, base_folder=base_folder.get(),
                                                                 release=release.get())), daemon=True).start()

                def wait():
                    try:
                        result = found.get_nowait()
                    except queue.Empty:
                        root.after(100, wait)
                        return
                    bar.stop()
                    if any(state == "bloquant" for _, state, _ in result):
                        check_page()
                    else:
                        progress_page()

                wait()

            button("Mettre à jour maintenant" if data["update"] else "Installer maintenant", for_real, accent=True)
        elif ok:
            ttk.Label(body, text="NEXUS-V est " + ("à jour" if data["update"] else "installé"), style="H.TLabel",
                      foreground=green).pack(anchor="w")
            lines = [f"Programme : {program_text(data['new'])}"]
            if data["base"]:
                lines.append(f"Première base : {data['base']} (release {release.get()})")
            if data["backup"]:
                lines.append(f"Sauvegarde : {data['backup']}")
            lines.append("")
            lines.append("Les bases n'ont pas été modifiées : NEXUS-V migre chacune à son ouverture. Les nouvelles "
                         "options se règlent dans la page Configuration de NEXUS-V." if data["update"] else
                         "Les fichiers s'importent depuis la page Accueil de NEXUS-V.")
            ttk.Label(body, text="\n".join(lines), justify="left", wraplength=720).pack(anchor="w", pady=(8, 0))
            def open_backup():
                """Ouvre le dossier des sauvegardes dans l'explorateur."""
                if hasattr(os, "startfile"):
                    os.startfile(str(Path(data["backup"]).parent))

            def start():
                """Lance NEXUS-V et ferme l'installeur."""
                launch(t)
                root.destroy()

            button("Fermer", root.destroy, side="left")
            if data["backup"]:
                button("Ouvrir les sauvegardes", open_backup, side="left")
            button("Lancer NEXUS-V", start, accent=True)
        else:
            ttk.Label(body, text="L'installation a échoué", style="H.TLabel", foreground=red).pack(anchor="w")
            ttk.Label(body, text=data, wraplength=720, justify="left").pack(anchor="w", pady=(8, 8))
            log = tk.Text(body, height=10, font=("Consolas", 9), relief="flat", background="#f6f8fa", wrap="word")
            log.insert("1.0", journal_text)
            log.pack(fill="both", expand=True)
            button("Fermer", root.destroy, side="left")
            button("Revenir aux contrôles", check_page)

    # ---- Retour à une sauvegarde
    # Exigence : NXV_INSTALL_REQ_022.
    def restore_page():
        clear()
        t = Path(target.get())
        found = backups(t)
        ttk.Label(body, text="Revenir à une sauvegarde", style="H.TLabel").pack(anchor="w")
        ttk.Label(body, text="Remet le programme, nexus-v.py et la liste des bases de la sauvegarde choisie ; les "
                             "bases ne sont pas touchées. Le programme actuel est d'abord sauvegardé à son tour.",
                  wraplength=720, style="Sub.TLabel").pack(anchor="w", pady=(2, 8))
        box = tk.Listbox(body, height=10, font=("Segoe UI", 10), activestyle="none")
        for d, info in found:
            box.insert("end", f"{d.name}    (programme {info.get('programme') or '?'}, "
                              f"{info.get('commit') or 'commit inconnu'})")
        box.pack(fill="both", expand=True)
        if found:
            box.selection_set(0)

        def do():
            if not box.curselection():
                return
            folder = found[box.curselection()[0]][0]
            if not messagebox.askyesno("Revenir à une sauvegarde",
                                       f"Remettre la sauvegarde {folder.name} ?\n\nNEXUS-V doit être arrêté."):
                return
            here = mine(t, running_servers())
            if here:
                messagebox.showerror("Revenir à une sauvegarde", f"NEXUS-V est en marche (port {here[0]}) : "
                                                                  "l'arrêter d'abord.")
                return
            lines = []
            try:
                current = go_back(t, folder, lambda *a: lines.append(a[-1]) if a[0] == "log" else None)
                messagebox.showinfo("Revenir à une sauvegarde", f"Sauvegarde {folder.name} remise.\n\nLe "
                                                                f"programme d'avant est gardé dans {current}.")
                home()
            except Exception as e:   # noqa
                messagebox.showerror("Revenir à une sauvegarde", f"Échec : {e}")

        button("Quitter", root.destroy, side="left")
        button("< Précédent", home, side="left")
        button("Remettre cette sauvegarde", do, accent=True, state="normal" if found else "disabled")

    home()
    bring_to_front(root)
    root.mainloop()


# Exigence : NXV_INSTALL_REQ_003.
def main():
    parser = argparse.ArgumentParser(description="NEXUS-V — installation et mise à jour")
    parser.add_argument("--console", action="store_true", help="mode texte")
    parser.add_argument("--dossier", help="dossier de NEXUS-V (celui de nexus-v.py)")
    parser.add_argument("--oui", action="store_true", help="mode texte : sans confirmation")
    parser.add_argument("--projet", help="nouvelle installation : le projet, pour nommer le dossier de la base")
    parser.add_argument("--release", help="nouvelle installation : la release de la première base")
    parser.add_argument("--base", help="nouvelle installation : le dossier de la première base (par défaut "
                                       "base-<projet>-<release>, à côté du dossier de NEXUS-V)")
    parser.add_argument("--sans-documentation", action="store_true",
                        help="ne pas installer la documentation (installée par défaut, fichiers remplacés)")
    parser.add_argument("--exemples", action="store_true",
                        help="installer aussi les fichiers d'exemple (dossier base-test, remplacé s'il existe)")
    parser.add_argument("--essai", action="store_true", help="mode texte : tester sans installer (rien n'est "
                                                             "modifié)")
    parser.add_argument("--revenir", nargs="?", const="", help="remettre une sauvegarde du programme (la plus "
                                                               "récente sans nom)")
    args = parser.parse_args()
    if not args.console and args.revenir is None:
        try:
            import tkinter  # noqa: F401
            window(args)
            return 0
        except ImportError:
            print("tkinter absent de ce Python : installation en mode texte.\n")
    return console(args)


if __name__ == "__main__":
    sys.exit(main())
