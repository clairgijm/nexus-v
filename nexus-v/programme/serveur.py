#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""NEXUS-V — serveur local de la page.

Sert la page et son API JSON. Lancé par nexus-v.py, à la racine de NEXUS-V ; ce module est dans le sous-dossier
programme. Le dossier de NEXUS-V ne contient aucune base : il garde la liste des bases connues et la dernière ouverte
(bases.json, voir bases.py), rouverte au démarrage. Chaque base est un dossier placé où l'on veut, qui contient :
  config.json         la configuration (voir configuration.py) ;
  nexus-v.db          la base SQLite : fichiers importés, exigences, contenu des documents et référentiels ;
  base.log            son journal (voir journal.py) ;
  sauvegardes/        ses sauvegardes ;
  fichiers-references/ les fichiers importés, quand general.storage_dir de config.json vaut « . » (par défaut), un
                      sous-dossier par type, sous le nom « <n°>_<nom du fichier> » ; ce dossier peut être changé dans
                      la page.
La définition des tables et la version de la base, nexus-v-schema.sql, sont livrées avec le code, dans
programme/donnees. Le code est rangé par couche : serveur.py (le serveur), donnees/ (l'accès aux données) et metier/
(les règles métier).
Le menu de l'en-tête de la page change de base, en ajoute, en crée ou en retire de la liste.
L'aide de la ligne de commande (HELP) donne l'usage.

Exigences : NXV_GEN_REQ_001, NXV_CONC_REQ_009, NXV_CONC_REQ_012, NXV_CONF_REQ_016.
"""
import argparse
import contextlib
import functools
import html
import io
import json
import os
import platform as system_info   # module standard ; « platform » désigne une plateforme NEXUS-V
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
import webbrowser
import zipfile
from http import HTTPStatus
from importlib import metadata
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlparse

from donnees.nexus_db import PROGRAM_VERSION, error_text

try:
    from donnees.configuration import (COMPUTED_VALUES, DEFAULT_CONFIG, FOLDER_VARIABLES, TAG_VARIABLES, Configuration,
                                       fold, plural, storage_path)
    from metier.couleurs import close_states, css
    from donnees.faits_db import SEVERITIES, FaitsTechniquesDatabase
    from donnees.fiches_db import FichesDatabase
    from metier.file_check import FileCheck
    from donnees.file_database import EXPECTED_TYPES, SOURCE_STATES, FileDatabase
    from donnees import journal
    from donnees.justifs_db import CONCLUSIONS, METHODS, JustificatifsDatabase
    from donnees.bases import BaseList, default_name, is_base, same_folder
    from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, SCHEMA_VERSION, STORAGE_FOLDER, NexusDatabase
    import openpyxl
    from donnees import migrations
    from donnees import ouverture
    from donnees import sauvegardes
    from donnees.plans_db import PlansDatabase, natural_key
    from donnees.releves_db import RelevesDatabase
    from metier.regles import (faits_rules_html, fiches_rules_html, justifs_rules_html, plans_rules_html,
                               requirements_rules_html, robot_rules_html, stdhl_rules_html)
    from donnees.requirements_db import VALIDATION_STATES, RequirementsDatabase, write_sheet
    from donnees.robot_db import RobotDatabase
    from donnees.stdhl_db import StdhlDatabase
    from metier.verification import Verification
except ModuleNotFoundError as missing:
    # En général, le serveur a été lancé avec un Python qui n'est pas celui du projet (.venv).
    sys.exit(f"Module Python manquant : {missing.name}\n"
             f"Python utilisé : {sys.executable}\n"
             f"Lancer NEXUS-V par nexus-v.py, qui utilise le Python du projet (.venv) s'il le faut,\n"
             f"ou installer les modules nécessaires : py -m pip install -r programme/requirements.txt")

# Aide de la ligne de commande, affichée à l'utilisateur.
HELP = """NEXUS-V — Le fil d’Ariane de la traçabilité, de la spécification à l'essai.

Serveur local de l'interface. Se lance par nexus-v.py, à la racine de NEXUS-V.

Usage (depuis la racine de NEXUS-V) :
    py nexus-v.py            puis ouvrir http://localhost:8000
    py nexus-v.py --port 8080 --sans-navigateur
    py nexus-v.py --base ../essai/base --release A --port 8001
                             (base d'essai, hors de la liste des bases ; --release pour une base neuve)
"""

ROOT = Path(__file__).resolve().parent   # programme/ : le code
APP_DIR = ROOT.parent                    # dossier de nexus-v.py, le fichier que lance l'utilisateur
INTERFACE_DIR = ROOT / "interface"
INDEX_PAGE = "Verification_coherence.html"
PIECE = 65536          # taille des morceaux d'une réponse, en octets
# Libellés des types de fichier, pour le journal.
KIND_LABELS = {"requirements": "Exigences", "plans": "Plan d'acceptation", "stdhl": "STDHL", "robot": "Fiche Robot",
               "fiches": "Résultats", "justifs": "Justificatifs", "faits": "Faits techniques"}
# La page des règles de chaque type de fichier (NXV_VERIF_REQ_010).
RULES = {"requirements": requirements_rules_html, "plans": plans_rules_html, "stdhl": stdhl_rules_html,
         "robot": robot_rules_html, "fiches": fiches_rules_html, "justifs": justifs_rules_html,
         "faits": faits_rules_html}
KINDS = "|".join(RULES)   # les types de fichier dans une adresse de l'API
FIELD_NAMES = {"title": "titre", "releases": "releases", "validation": "validation", "iadt": "IADT", "moc": "MOC",
               "delegation": "délégation", "is_key": "clé", "is_special": "spéciale"}
SLOT_LABELS = {"requirements": "exigences", "plan": "plan d'acceptation", "stdhl": "STDHL", "robot": "fiche Robot",
               "xml": "fichiers de résultats", "justif": "justificatifs", "ft": "faits techniques"}
# Refus d'un STDHL (vérification ou import) quand la plateforme de niveau système n'est pas réglée.
NO_SYSTEM_PLATFORM = ("un STDHL spécifie les exigences de la plateforme de niveau système : la régler d'abord "
                      "(Configuration > Général)")
# Refus d'un import ou d'une vérification avant import quand la base n'a pas de release (NXV_CONF_REQ_028).
NO_RELEASE = "release de la base non réglée : la régler dans Configuration > Général"
# Refus d'une fiche Robot (vérification ou import) quand la plateforme de niveau système n'est pas réglée.
NO_SYSTEM_PLATFORM_ROBOT = ("une fiche Robot est un test de la plateforme de niveau système : la régler d'abord "
                            "(Configuration > Général)")
# Refus d'un import pendant un autre (code 409 : la page le montre comme un message, pas comme un fichier rejeté).
IMPORT_BUSY = "un autre import est en cours, depuis cette page ou une autre : attendre sa fin, puis recommencer"


class ImportGuard:
    """Un seul import à la fois : l'enregistrement d'un fichier (exigences, plan, STDHL, fiche Robot, résultats,
    justificatifs, faits techniques) est refusé tant qu'un autre est en cours, quelle que soit la page ou le poste qui
    l'envoie ; la lecture d'un fichier (/analyse) et la vérification avant import restent possibles.
    Exigence : NXV_GEN_REQ_016."""

    def __init__(self):
        self._lock = threading.Lock()

    def take(self) -> bool:
        """Prend la main pour un import ; False, sans attendre, quand un autre import l'a déjà."""
        return self._lock.acquire(blocking=False)

    def release(self):
        self._lock.release()


IMPORTS = ImportGuard()

# Variables globales, toutes créées par open_storage avant le démarrage du serveur (déclarées ici avec leur type).
base_dir: Path                        # dossier des fichiers de NEXUS-V (--base pour les tests)
files_dir: Path                       # dossier des fichiers
database: FileDatabase                # FileDatabase du dossier des fichiers
configuration: Configuration          # Configuration du dossier des fichiers
requirements: RequirementsDatabase    # RequirementsDatabase du dossier des fichiers
plans: PlansDatabase                  # PlansDatabase du dossier des fichiers
stdhl: StdhlDatabase                  # StdhlDatabase du dossier des fichiers
robot: RobotDatabase                  # RobotDatabase du dossier des fichiers (fiches Robot)
fiches: FichesDatabase                # FichesDatabase du dossier des fichiers
faits: FaitsTechniquesDatabase        # faits techniques et leurs exigences
justifs: JustificatifsDatabase        # justificatifs des exigences vérifiées par Analyse ou Inspection
releves: RelevesDatabase              # relevés des statistiques de la plateforme de niveau système (page Évolution)
verification: Verification            # Verification du dossier des fichiers
file_check: FileCheck                 # FileCheck : fichiers vérifiés avant leur import
sql: NexusDatabase                    # NexusDatabase du dossier des fichiers (fichier nexus-v.db)


# --------------------------------------------------------------------------- #
# Dossier des fichiers
# --------------------------------------------------------------------------- #

def open_storage(base):
    """Utilise `base`, le dossier de la base (config.json, nexus-v.db) ; les fichiers importés sont dans le dossier
    general.storage_dir de la configuration, relatif au dossier fichiers-references de la base, un sous-dossier pour
    chaque type.
    Exigences : NXV_CONF_REQ_013, NXV_CONF_REQ_016."""
    # Les objets ci-dessous sont des variables globales du module partagées par chaque fil de requête ; ils sont tous
    # reconstruits ici, aussi quand le dossier des fichiers change.
    global base_dir, files_dir, database, configuration, requirements, plans, stdhl, robot, fiches, verification, sql
    global file_check, faits, justifs, releves
    base_dir = Path(base).resolve()
    # Le journal des actions, à côté de la base.
    journal.open_journal(base_dir)
    # Une base précédente (dossier des fichiers changé) est fermée avant l'ouverture de la nouvelle.
    if "sql" in globals():
        sql.close()
    sql = NexusDatabase(base_dir / DATABASE_NAME)
    # L'ordre compte : les référentiels, puis les fichiers, puis ce qui y renvoie.
    configuration = Configuration(base_dir / CONFIG_NAME, database=sql)
    files_dir = storage_path(configuration, base_dir / STORAGE_FOLDER)
    files_dir.mkdir(parents=True, exist_ok=True)
    database = FileDatabase(files_dir, sql, configuration)
    requirements = RequirementsDatabase(sql)
    plans = PlansDatabase(sql)
    stdhl = StdhlDatabase(sql)
    robot = RobotDatabase(sql)
    fiches = FichesDatabase(sql)
    faits = FaitsTechniquesDatabase(sql)
    justifs = JustificatifsDatabase(sql)
    releves = RelevesDatabase(sql)
    verification = Verification(configuration, requirements, plans, stdhl, fiches, robot, justifs)
    file_check = FileCheck(configuration, requirements, plans, stdhl, fiches, database, robot, justifs, faits)
    # Les documents dont le contenu manque dans la base (nouvelle base, migration, tables vidées) sont relus depuis leur
    # copie enregistrée : la base peut toujours être reconstruite à partir des fichiers.
    for base in (plans, stdhl, robot, fiches):   # un plan ne garde que sa traçabilité (plan_exi)
        for name in base.read_missing(database, configuration):
            print(f"Base : contenu de « {name} » lu et enregistré")
    # Les exigences dont le fichier n'est plus dans la base (supprimé avant que le lien soit gardé) sont abandonnées.
    known = {r["id"] for r in database.list()}
    # Les rapports des fichiers retirés et les rejets des tomes vidés (base supprimée, par exemple) partent aussi.
    database.prune_reports(requirements.tomes())
    for tome, n in requirements.prune_files(lambda f: f in known).items():
        print(f"Base des exigences : {n} {'exigences' if n > 1 else 'exigence'} du tome « {tome} » sans fichier d'origine "
              f"{'supprimées' if n > 1 else 'supprimée'}")
    check_sources()


def check_sources():
    """Compare chaque fichier importé à son fichier d'origine (MD5) et note dans le journal ceux qui sont modifiés
    depuis leur import ou introuvables. Renvoie {"modified": [n°], "missing": [n°]}.
    Exigence : NXV_IMPORT_REQ_072."""
    found = database.check_sources()
    if found["modified"] or found["missing"]:
        modified = plural(len(found["modified"]), "fichier modifié", "fichiers modifiés")
        missing = plural(len(found["missing"]), "fichier introuvable", "fichiers introuvables")
        journal.info("FICHIER", f"contrôle des fichiers d'origine : {modified} depuis leur import, {missing}")
    return found


def storage_info():
    """Chemins montrés par la page (dossier des fichiers, base, configuration), et la version du programme, montrée en
    tête de la page Configuration.
    Exigences : NXV_CONF_REQ_013, NXV_LIVR_REQ_005."""
    return {"files_dir": str(files_dir), "database": str(database.path), "config": str(configuration.path),
            "program_version": PROGRAM_VERSION,
            "requirements": str(requirements.path), "plans": str(plans.path), "sql": str(sql.path),
            "base": str(base_dir)}


# --------------------------------------------------------------------------- #
# Ouverture de la base : ouverte, à migrer avec l'accord de l'utilisateur, ou refusée
# --------------------------------------------------------------------------- #

# L'état de la base quand elle n'est pas ouverte (aucune, introuvable, à migrer ou refusée : ouverture.base_state et
# ouverture.closed_state), None quand elle l'est ; la migration en cours ou finie ; la liste des bases connues.
# Exigences : NXV_CONF_REQ_036, NXV_CONF_REQ_025, NXV_CONF_REQ_026.
pending: Optional[dict] = None
migration: Optional["ouverture.Migration"] = None
known_bases: Optional[BaseList] = None
base_lock = threading.Lock()


# Requêtes sur la base qui ne sont pas suivies par ACTIVITY : la remise d'une sauvegarde attend elle-même la fin des
# autres requêtes (ACTIVITY.switching), elle ne doit pas s'attendre elle-même.
UNTRACKED = ("/api/backups/restore",)


def is_base_route(path) -> bool:
    """Les adresses de l'API servies quand la base n'est pas ouverte : son état, sa migration et la liste des bases.
    Exigences : NXV_CONF_REQ_034, NXV_CONF_REQ_026."""
    return path in ("/api/base", "/api/base/migrate") or path == "/api/bases" or path.startswith("/api/bases/")


class BaseActivity:
    """Les requêtes en cours sur la base ouverte : le changement de base est refusé pendant un import ou une
    vérification, attend la fin des autres requêtes, et les requêtes qui arrivent pendant le changement attendent
    qu'il soit fini, puis vont à la nouvelle base.
    Exigence : NXV_CONF_REQ_037."""

    REFUSED = {"import": "un import", "vérification": "une vérification"}   # activités qui empêchent le changement
    WAIT = 10                               # secondes laissées aux autres requêtes pour finir

    def __init__(self):
        self._condition = threading.Condition()
        self._running = {}
        self._switching = False

    @staticmethod
    def kind(command, path) -> str:
        """L'activité d'une requête : « import », « vérification » (contrôle de traçabilité, vérification avant
        import, lecture d'un fichier avant son import) ou « » pour une autre."""
        if command == "POST" and path.endswith(("/import", "/load")):
            return "import"
        if path in ("/api/verification", "/api/verification/report") or path.startswith("/api/check/") \
                or path.endswith("/analyse"):
            return "vérification"
        return ""

    def busy(self) -> str:
        """La cause d'un refus du changement de base (import ou vérification en cours), ou « »."""
        with self._condition:
            running = [kind for kind in self.REFUSED if self._running.get(kind)]
        return " et ".join(self.REFUSED[kind] for kind in running) + " en cours" if running else ""

    @contextlib.contextmanager
    def use(self, kind):
        """Le temps d'une requête sur la base : with ACTIVITY.use(kind): … ; attend la fin d'un changement de base."""
        with self._condition:
            self._condition.wait_for(lambda: not self._switching)
            self._running[kind] = self._running.get(kind, 0) + 1
        try:
            yield
        finally:
            with self._condition:
                self._running[kind] -= 1
                self._condition.notify_all()

    @contextlib.contextmanager
    def switching(self):
        """Le temps d'un changement de base : with ACTIVITY.switching(): … ; ValueError pendant un import ou une
        vérification, ou quand les autres requêtes ne finissent pas à temps."""
        with self._condition:   # verrou réentrant : busy le reprend
            cause = self.busy()
            if cause:
                raise ValueError(f"changement de base impossible : {cause}, attendre sa fin")
            self._switching = True
            if not self._condition.wait_for(lambda: not any(self._running.values()), self.WAIT):
                self._switching = False
                self._condition.notify_all()
                raise ValueError("changement de base impossible : des requêtes sont en cours, recommencer")
        try:
            yield
        finally:
            with self._condition:
                self._switching = False
                self._condition.notify_all()


ACTIVITY = BaseActivity()


class ClosedBaseSettings:
    """Les réglages du démarrage (port, navigateur, slogan) quand la base n'est pas ouverte : lus dans la partie
    general de son config.json sans rien y écrire, les autres ayant leur valeur par défaut.
    Exigence : NXV_CONF_REQ_026."""

    STARTUP = ("server_port", "open_browser", "slogan")

    def __init__(self, folder):
        """folder : le dossier de la base ; None sans base (valeurs par défaut)."""
        self.values = dict(DEFAULT_CONFIG)
        general = ouverture.read_config(Path(folder)).get("general") if folder else None
        if isinstance(general, dict):
            self.values.update({k: general[k] for k in self.STARTUP if k in general})

    def get(self, name, default=None):
        """La valeur d'un réglage, comme Configuration.get."""
        return self.values.get(name, default)


def open_base(base, create=False, release=None):
    """Ouvre la base du dossier `base` quand elle est de la version du programme ; sinon la laisse fermée (pending),
    sans y toucher : aucune base (`base` None), base introuvable, à migrer ou refusée. La page montre alors la cause,
    demande l'accord de l'utilisateur pour la migrer, et propose de choisir, d'ajouter ou de créer une base. Une base
    neuve n'est créée qu'avec `create` (option --base, pour les tests), et avec sa `release` (option --release) :
    ValueError sans release, rien n'étant alors créé.
    Exigences : NXV_CONF_REQ_035, NXV_CONF_REQ_025, NXV_CONF_REQ_026, NXV_CONF_REQ_028, NXV_INSTALL_REQ_025."""
    global pending, base_dir, migration
    migration = None
    if base is None:
        base_dir, pending = None, ouverture.closed_state("", ouverture.NONE, "aucune base n'est choisie")
        return
    release = str(release or "").strip()
    new = create and not is_base(base)
    if new and not release:
        raise ValueError(f"une base neuve a besoin de sa release : ajouter --release à --base ({Path(base).resolve()})")
    if not create and not is_base(base):
        base_dir = Path(base).resolve()
        pending = ouverture.closed_state(base_dir, ouverture.MISSING, f"base introuvable : {base_dir}")
        return
    state = ouverture.base_state(base)
    if state["action"] == ouverture.OPEN:
        open_storage(base)
        if new:
            configuration.update({"release": release})
        pending = None
        journal_opening()
    else:
        base_dir = Path(base).resolve()
        pending = state


def base_info() -> dict:
    """GET /api/base : l'état de la base (action « open » quand elle est ouverte) et l'avancement de sa migration.
    Exigence : NXV_CONF_REQ_026."""
    state = dict(pending) if pending is not None else {
        "folder": str(base_dir), "version": SCHEMA_VERSION, "program": SCHEMA_VERSION, "action": ouverture.OPEN,
        "reason": "", "steps": [], "backups": str(base_dir / ouverture.BACKUP_FOLDER)}
    state["name"] = Path(state["folder"]).name if state["folder"] else ""
    # app_dir : le dossier de ce programme, par lequel l'installeur reconnaît un NEXUS-V en marche
    # (NXV_INSTALL_REQ_004).
    return {"state": state, "migration": migration.progress() if migration is not None else None,
            "app_dir": str(APP_DIR)}


def start_migration() -> dict:
    """POST /api/base/migrate : lance la migration de la base, avec l'accord de l'utilisateur donné dans la page, et
    renvoie base_info ; une migration déjà lancée n'est pas relancée, une migration qui a échoué peut l'être.
    ValueError quand la base n'a pas à être migrée.
    Exigence : NXV_CONF_REQ_026."""
    global migration
    with base_lock:
        if pending is None or pending["action"] != ouverture.MIGRATE:
            raise ValueError("la base n'a pas à être migrée")
        if migration is None or migration.error:
            migration = ouverture.Migration(pending["folder"])
            migration.start(migrated)
    return base_info()


def migrated(done):
    """Ouvre la base qui vient d'être migrée, puis écrit dans son journal la migration : étapes, sauvegarde, lignes et
    réglages de la configuration ajoutés, changés ou retirés.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_023, NXV_JOURNAL_REQ_001."""
    global pending
    with base_lock:
        try:
            open_storage(done.folder)
        except (ValueError, OSError, sqlite3.Error) as e:
            done.error = f"la base a été migrée, mais ne s'ouvre pas : {error_text(e)}"
            return
        pending = None
    r = done.result
    lines = ["migration de la base : " + ", ".join(f"{a} → {b}" for a, b in r["steps"]),
             f"sauvegarde avant migration : {r['backup']}", f"essai sur une copie réussi : {r['rows']} lignes"]
    if r["config_changes"]:
        lines += ["configuration :", *(f"  {line}" for line in r["config_changes"])]
    journal.info("BASE", "\n".join(lines))
    journal_opening()


def journal_opening():
    """Écrit l'ouverture de la base dans son journal, avec la version du programme.
    Exigences : NXV_JOURNAL_REQ_001, NXV_LIVR_REQ_005."""
    journal.info("BASE", f"ouverture : programme {PROGRAM_VERSION}, base {base_dir} (schéma {sql.version}), "
                         f"fichiers importés {files_dir}, release {configuration.get('release') or '(non réglée)'}")


# --------------------------------------------------------------------------- #
# Liste des bases et changement de base
# --------------------------------------------------------------------------- #

def bases_info() -> dict:
    """GET /api/bases : les bases de la liste [{folder, name, found}], la base ouverte (« » sans base ouverte), le
    dossier de la base montrée (ouverte ou non), la cause d'un bases.json illisible et le dossier de NEXUS-V.
    Exigence : NXV_CONF_REQ_034."""
    return {"bases": known_bases.entries(), "current": str(base_dir) if pending is None else "",
            "folder": str(base_dir or ""), "error": known_bases.error, "app_dir": str(APP_DIR)}


def state_text() -> str:
    """L'état de la base montrée, pour le journal du programme : « ouverte », « introuvable », « à migrer »…"""
    if pending is None:
        return "ouverte"
    return {ouverture.NONE: "aucune base", ouverture.MISSING: "introuvable", ouverture.MIGRATE: "à migrer",
            ouverture.REFUSE: "refusée"}.get(pending["action"], pending["action"])


def close_base():
    """Ferme la base ouverte, après avoir noté sa fermeture dans son journal ; sans effet quand aucune base n'est
    ouverte. À appeler sous base_lock, pendant ACTIVITY.switching.
    Exigence : NXV_CONF_REQ_036."""
    global pending
    if pending is None:
        journal.info("BASE", "fermeture")
        sql.close()
        journal.close_journal()
        pending = ouverture.closed_state("", ouverture.NONE, "aucune base n'est choisie")


def switch_base(folder) -> dict:
    """Ferme la base ouverte et ouvre celle de `folder` (ou la laisse fermée : à migrer, refusée), retient la dernière
    base ouverte et écrit le changement au journal du programme ; renvoie base_info. ValueError quand le changement
    est refusé (import, vérification ou migration en cours) ; la base ouverte le reste alors.
    Exigences : NXV_CONF_REQ_037, NXV_CONF_REQ_025, NXV_JOURNAL_REQ_005."""
    global base_dir, pending
    with base_lock:
        if migration is not None and not migration.finished:
            raise ValueError("changement de base impossible : une migration est en cours, attendre sa fin")
        before = str(base_dir) if base_dir else "(aucune base)"
        with ACTIVITY.switching():
            close_base()
            try:
                open_base(folder)
            except (ValueError, OSError, sqlite3.Error) as e:
                journal.close_journal()
                base_dir = Path(folder).resolve()
                pending = ouverture.closed_state(base_dir, ouverture.REFUSE, f"base inutilisable : {error_text(e)}")
        if pending is None or pending["action"] in (ouverture.MIGRATE, ouverture.REFUSE):
            known_bases.set_last(folder)
        journal.info("BASES", f"changement de base : {before} → {base_dir} ({state_text()})")
    return base_info()


def base_request(action, data) -> dict:
    """Une action du menu des bases ({"folder", "release", "project"}) : « open » (une base de la liste), « add » (une
    base existante, ajoutée puis ouverte), « create » (une base neuve, créée puis ouverte ; sans dossier, dans
    base-<projet>-<release> à côté de la base ouverte), « remove » (retirée de la liste, ses fichiers gardés). Renvoie
    bases_info avec, après une ouverture, base_info dans « base ». ValueError quand l'action est refusée ; rien n'est
    alors changé.
    Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_037, NXV_CONF_REQ_027, NXV_JOURNAL_REQ_005."""
    folder = str(data.get("folder") or "").strip()
    opening = action in ("open", "add", "create")
    if opening:
        # Refusé avant toute création ou tout ajout : rien n'est changé.
        cause = ACTIVITY.busy() or ("une migration est en cours" if migration is not None and not migration.finished
                                    else "")
        if cause:
            raise ValueError(f"changement de base impossible : {cause}, attendre sa fin")
    if action == "open":
        known = known_bases.find(folder) if folder else None
        if known is None:
            raise ValueError("choisir une base de la liste")
        if not is_base(known):
            raise ValueError(f"base introuvable : {known} (dossier déplacé ou supprimé ?)")
        folder = known
    elif action == "add":
        new = known_bases.find(folder) is None if folder else True
        folder = known_bases.add(folder)
        if new:
            journal.info("BASES", f"base ajoutée à la liste : {folder}")
    elif action == "create":
        release = str(data.get("release") or "").strip()
        if not folder and release:   # dossier proposé : base-<projet>-<release>, à côté de la base ouverte
            near = base_dir.parent if base_dir else APP_DIR.parent
            folder = str(near / default_name(data.get("project"), release))
        folder = known_bases.create(folder, release)
        journal.info("BASES", f"base créée : {folder} (release {release})")
    elif action == "remove":
        known = known_bases.find(folder) if folder else None
        if known is not None and pending is None and same_folder(known, base_dir):
            raise ValueError("c'est la base ouverte : ouvrir d'abord une autre base")
        folder = known_bases.remove(folder)
        journal.info("BASES", f"base retirée de la liste, ses fichiers gardés : {folder}")
    else:
        raise KeyError(action)
    opened = switch_base(folder) if opening and not (pending is None and same_folder(folder, base_dir)) else None
    return {**bases_info(), "base": opened or base_info()}


# --------------------------------------------------------------------------- #
# Sauvegardes de la base ouverte
# --------------------------------------------------------------------------- #

def backups_info() -> dict:
    """GET /api/backups : le dossier des sauvegardes de la base ouverte, ses sauvegardes, la plus récente d'abord,
    celles plus anciennes que les KEEP dernières (proposées à la suppression) et KEEP.
    Exigences : NXV_BASE_REQ_006, NXV_BASE_REQ_007."""
    return {"folder": str(base_dir / sauvegardes.BACKUP_FOLDER), "backups": sauvegardes.list_backups(base_dir),
            "old": sauvegardes.old_backups(base_dir), "keep": sauvegardes.KEEP}


def make_backup(with_files: bool) -> Path:
    """Une sauvegarde datée de la base ouverte et de sa configuration, avec ou sans les fichiers importés.
    Exigences : NXV_BASE_REQ_006, NXV_INSTALL_REQ_027."""
    return sauvegardes.backup(base_dir, files_dir=files_dir if with_files else None,
                              folders=[configuration.get(name) for name in FOLDER_VARIABLES])


def files_text(with_files: bool) -> str:
    """« avec les fichiers importés » ou « sans les fichiers importés », pour le journal."""
    return f"{'avec' if with_files else 'sans'} les fichiers importés"


def create_backup(with_files: bool) -> dict:
    """POST /api/backups : crée une sauvegarde de la base ouverte, sans arrêter le serveur, l'écrit au journal et
    renvoie backups_info avec son nom.
    Exigences : NXV_BASE_REQ_006, NXV_JOURNAL_REQ_001."""
    path = make_backup(with_files)
    journal.info("SAUVEGARDE", f"sauvegarde créée : {path.name} ({files_text(with_files)})")
    return {**backups_info(), "created": path.name}


def restore_backup(name) -> dict:
    """POST /api/backups/restore : remet la sauvegarde `name` de la base ouverte, après confirmation dans la page.
    L'état actuel est d'abord sauvegardé, fichiers importés compris ; la base est fermée, remise avec sa configuration
    et, quand la sauvegarde les contient, ses fichiers importés, puis rouverte. Une sauvegarde d'une version plus
    ancienne reste fermée, à migrer comme à l'ouverture ; une sauvegarde plus récente que le programme est refusée.
    Si la remise échoue, l'état d'avant est remis. Refusé pendant un import, une vérification ou une migration.
    Renvoie backups_info, avec la sauvegarde remise, celle de l'état d'avant, files (fichiers importés remis) et
    base_info.
    Exigences : NXV_BASE_REQ_007, NXV_CONF_REQ_026, NXV_INSTALL_REQ_027, NXV_JOURNAL_REQ_001."""
    with base_lock:
        if pending is not None:
            raise ValueError("aucune base n'est ouverte")
        if migration is not None and not migration.finished:
            raise ValueError("remise impossible : une migration est en cours, attendre sa fin")
        path = sauvegardes.backup_path(base_dir, name)
        version = sauvegardes.zip_version(path)
        cause = migrations.refusal(version, SCHEMA_VERSION)
        if cause:
            raise ValueError(f"sauvegarde refusée : {cause}")
        files = sauvegardes.has_files(path)
        folder = base_dir
        with ACTIVITY.switching():
            before = make_backup(True)
            journal.info("SAUVEGARDE", f"remise de la sauvegarde {name} (base {version or 'sans version'}, "
                                       f"{files_text(files)}) ; état actuel sauvegardé dans {before.name}")
            close_base()
            try:
                sauvegardes.restore(folder, path)
                open_base(folder)
            except (ValueError, OSError, sqlite3.Error, zipfile.BadZipFile) as e:
                journal.close_journal()
                sauvegardes.restore(folder, before)
                open_base(folder)
                journal.info("SAUVEGARDE", f"remise de la sauvegarde {name} en échec : {error_text(e)} ; état "
                                           f"d'avant remis depuis {before.name}")
                raise ValueError(f"remise impossible : {error_text(e)} ; la base a été remise telle qu'avant") \
                    from None
    if pending is None:
        journal.info("SAUVEGARDE", f"sauvegarde {name} remise")
    return {**backups_info(), "restored": name, "before": before.name, "files": files, "base": base_info()}


def prune_backups(names) -> dict:
    """POST /api/backups/prune : supprime, après confirmation dans la page, les sauvegardes de `names` plus anciennes
    que les KEEP dernières (jamais une des KEEP dernières), l'écrit au journal et renvoie backups_info.
    Exigences : NXV_BASE_REQ_007, NXV_JOURNAL_REQ_001."""
    removed = sauvegardes.prune(base_dir, [str(name) for name in names or []])
    if removed:
        journal.info("SAUVEGARDE", "sauvegardes anciennes supprimées : " + ", ".join(removed))
    return {**backups_info(), "removed": removed}


# Paquets Python installés dont NEXUS-V se sert (openpyxl lit et écrit les classeurs Excel ; et_xmlfile est sa
# dépendance), montrés avec leur version dans la fenêtre À propos.
PACKAGES = ("openpyxl", "et_xmlfile")


# Commit du code déployé : une copie déployée n'est pas sous git ; le constructeur de l'installeur
# (installer/construire_installeur.py) écrit donc le hash dans ce fichier.
COMMIT_FILE = ROOT / "commit.txt"
# Note de livraison de la version installée, approuvée et mise dans le programme par le constructeur de l'installeur ;
# montrée par la fenêtre À propos. Une copie de développement ne l'a pas : la note de la version en cours, dans
# installer/notes-de-livraison, la remplace si elle existe.
RELEASE_NOTE = ROOT / "note-de-livraison.txt"
DEV_RELEASE_NOTE = ROOT.parent / "installer" / "notes-de-livraison" / f"note-de-livraison-{PROGRAM_VERSION}.txt"
# Écrit par l'installeur à chaque installation ; une copie de développement ne l'a pas.
DELIVERY_FILE = ROOT / "livraison.json"


def release_note():
    """Le fichier de la note de livraison montrée par À propos, ou None."""
    return next((p for p in (RELEASE_NOTE, DEV_RELEASE_NOTE) if p.is_file()), None)


# Documentation livrée avec NEXUS-V (dossier documentation/, à côté de programme/), ouverte par les boutons de la
# fenêtre À propos : clé -> (libellé du bouton, fichier).
DOCS_DIR = ROOT.parent / "documentation"
DOCUMENTS = {"manuel": ("Manuel", "manuel-NEXUS-V.docx"),
             "architecture": ("Architecture", "architecture-NEXUS-V.docx"),
             "exigences": ("Exigences", "exigences-NEXUS-V.docx"),
             "presentation": ("Présentation", "presentation-NEXUS-V.pptx")}


# Le rapport d'exécution des tests unitaires joint à la livraison (NXV_CONC_REQ_028), installé avec la documentation.
# Même nom que tests/couverture.py (REPORT_NAME). Exigence : NXV_GEN_REQ_026.
TEST_REPORT = DOCS_DIR / "tests" / "rapport-des-tests-unitaires.html"


def test_report():
    """Le rapport d'exécution des tests unitaires de la livraison installée, ou None : rapport absent, ou programme qui
    ne vient pas d'une livraison (sans livraison.json).
    Exigence : NXV_GEN_REQ_026."""
    return TEST_REPORT if DELIVERY_FILE.is_file() and TEST_REPORT.is_file() else None


def refuse_unused(kind):
    """ValueError quand ce type de fichier (faits, justifs) n'est pas utilisé : il n'est ni vérifié ni importé.
    Exigences : NXV_PROCESS_REQ_007, NXV_PROCESS_REQ_008."""
    name = {"faits": "use_faits", "justifs": "use_justifs"}.get(kind)
    if name and not configuration.get(name):
        raise ValueError(f"les {KIND_LABELS[kind].lower()} ne sont pas utilisés (Configuration > Général)")


def open_document(key):
    """Ouvre un document de la documentation avec l'application du poste (Word, PowerPoint) : NEXUS-V tourne sur le
    poste de l'utilisateur. KeyError pour une clé inconnue, FileNotFoundError s'il manque, OSError si l'ouverture
    échoue.
    Exigences : NXV_GEN_REQ_012, NXV_GEN_REQ_023."""
    path = DOCS_DIR / DOCUMENTS[key][1]
    if not path.is_file():
        raise FileNotFoundError(f"{path.name} absent du dossier {DOCS_DIR}")
    if hasattr(os, "startfile"):   # Windows
        os.startfile(str(path))
    else:
        subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(path)])
    return path


def code_commit() -> str:
    """Commit du code : celui de commit.txt (copie déployée), sinon branche et hash (7 premiers caractères) lus dans
    le dossier .git le plus proche au-dessus de programme/ (sans lancer git), sinon « inconnu ».
    Exigence : NXV_GEN_REQ_022."""
    try:
        written = COMMIT_FILE.read_text(encoding="utf-8").strip()
        if written:
            return written
    except OSError:
        pass
    for folder in (ROOT, *ROOT.parents):
        git = folder / ".git"
        if not git.is_dir():
            continue
        try:
            head = (git / "HEAD").read_text(encoding="utf-8").strip()
            if not head.startswith("ref: "):
                return f"{head[:7]} (HEAD détachée)"
            ref = head[len("ref: "):]
            branch = ref.rsplit("/", 1)[-1]
            if (git / ref).is_file():
                return f"{(git / ref).read_text(encoding='utf-8').strip()[:7]} (branche {branch})"
            # Référence rangée dans packed-refs : une ligne « hash référence ».
            for line in (git / "packed-refs").read_text(encoding="utf-8").splitlines():
                parts = line.split()
                if len(parts) == 2 and parts[1] == ref:
                    return f"{parts[0][:7]} (branche {branch})"
        except OSError:
            pass
        return "inconnu"
    return "inconnu"


def test_coverage():
    """Couverture de test de la livraison installée, comptée par la suite de tests lancée pendant sa construction
    (« couverture » de livraison.json) : le nombre d'exigences à vérifier par Test et, pour chaque statut, leur nombre et
    leur pourcentage. None quand le programme ne vient pas d'une livraison, ou d'une livraison sans ces chiffres.
    Exigence : NXV_GEN_REQ_024."""
    try:
        counts = json.loads(DELIVERY_FILE.read_text(encoding="utf-8"))["couverture"]
        total = sum(counts.values())
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    if not total:
        return None
    return {"total": total,
            "statuses": [{"label": label, "count": count, "percent": round(100 * count / total, 1)}
                         for label, count in counts.items()]}


def about_info():
    """Versions pour la fenêtre À propos : programme, base, Python, SQLite, système et paquets utilisés ; release_note dit si la
    note de livraison est là (api/release-note), test_report si le rapport des tests de la livraison l'est
    (api/test-report).
    Exigences : NXV_GEN_REQ_022, NXV_GEN_REQ_023, NXV_GEN_REQ_024, NXV_GEN_REQ_026, NXV_LIVR_REQ_005."""
    packages = []
    for name in PACKAGES:
        try:
            packages.append({"name": name, "version": metadata.version(name)})
        except metadata.PackageNotFoundError:
            packages.append({"name": name, "version": "non installé"})
    return {"program_version": PROGRAM_VERSION,
            "base_version": sql.version,
            "test_coverage": test_coverage(),
            "test_report": test_report() is not None,
            "commit": code_commit(),
            "python": f"{system_info.python_version()} ({system_info.python_implementation()}, "
                      f"{system_info.architecture()[0]})",
            "sqlite": sqlite3.sqlite_version,
            "system": f"{system_info.system()} {system_info.release()} ({system_info.version()}, "
                      f"{system_info.machine()})",
            "packages": packages,
            "release_note": release_note() is not None,
            "documents": [{"key": key, "label": label, "file": name, "available": (DOCS_DIR / name).is_file()}
                          for key, (label, name) in DOCUMENTS.items()]}


def check_storage(path):
    """Le dossier en chemin résolu, créé si besoin et accessible en écriture. ValueError sinon."""
    path = (path or "").strip()
    if not path or not Path(path).is_absolute():
        raise ValueError("indiquer un chemin complet, par exemple D:\\NEXUS-V\\donnees")
    folder = Path(path).resolve()
    if folder.exists() and not folder.is_dir():
        raise ValueError("ce chemin désigne un fichier, pas un dossier")
    try:
        folder.mkdir(parents=True, exist_ok=True)
        # Écrire puis retirer un petit fichier est le seul moyen sûr de savoir que le dossier accepte l'écriture.
        probe = folder / ".nexus-v-test"
        probe.write_bytes(b"")
        probe.unlink()
    except OSError as e:
        raise ValueError(f"dossier inaccessible en écriture : {error_text(e)}") from None
    return folder


def change_storage(path, copy_files):
    """Utilise un autre dossier pour les fichiers importés, en y copiant éventuellement leurs sous-dossiers ; il est
    gardé dans config.json (general.storage_dir).
    Exigence : NXV_CONF_REQ_017."""
    target = check_storage(path)
    if target == files_dir:
        raise ValueError("c'est déjà le dossier des fichiers importés")
    folders = [configuration.get(name) for name in FOLDER_VARIABLES]
    if copy_files:
        # La copie n'écrase jamais : un dossier qui contient déjà des sous-dossiers de NEXUS-V est refusé.
        if any((target / name).exists() for name in folders):
            raise ValueError("ce dossier contient déjà des fichiers NEXUS-V : copie refusée pour ne rien écraser")
        for name in folders:
            if (files_dir / name).is_dir():
                shutil.copytree(files_dir / name, target / name)
    # Le nouveau dossier est enregistré dans config.json, puis chaque objet est reconstruit dessus.
    configuration.update({"storage_dir": str(target)})
    open_storage(base_dir)


def choose_directory(initial, title="NEXUS-V — dossier de stockage des données"):
    """Ouvre la fenêtre native de choix de dossier sur ce PC. Renvoie le dossier choisi, ou "" en cas d'annulation."""
    import tkinter
    from tkinter import filedialog
    # Une fenêtre Tk invisible, nécessaire seulement comme parent de la fenêtre native.
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)   # sinon la fenêtre peut s'ouvrir derrière le navigateur
    try:
        chosen = filedialog.askdirectory(parent=root, initialdir=initial, mustexist=False, title=title)
    finally:
        root.destroy()
    return str(Path(chosen)) if chosen else ""


# Chemins choisis dans la fenêtre de choix des fichiers depuis le lancement : seuls ceux-là, et les chemins des fichiers
# d'origine des fichiers importés, peuvent être lus par la page (GET /api/files/source).
# Exigences : NXV_IMPORT_REQ_071, NXV_IMPORT_REQ_080.
CHOSEN_SOURCES: set = set()
# Boîte de l'accueil -> type de fichier attendu (EXPECTED_TYPES de file_database).
SLOT_KINDS = {"requirements": "requirements", "plan": "plans", "stdhl": "stdhl", "robot": "robot", "xml": "fiches",
              "justif": "justifs", "ft": "faits"}


def choose_files(slot, multiple=True):
    """Ouvre la fenêtre native de choix des fichiers d'une boîte d'import sur ce PC. Renvoie les fichiers choisis
    [{name, path, size}] (aucun en cas d'annulation) ; leurs chemins peuvent ensuite être lus par la page.
    Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_071."""
    import tkinter
    from tkinter import filedialog
    box, what, extensions = EXPECTED_TYPES[SLOT_KINDS[slot]]
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)   # sinon la fenêtre peut s'ouvrir derrière le navigateur
    try:
        kinds = [(what[0].upper() + what[1:], " ".join(f"*{e}" for e in extensions))]
        title = f"NEXUS-V — {box} : fichiers à importer"
        chosen = (filedialog.askopenfilenames(parent=root, title=title, filetypes=kinds) if multiple
                  else filedialog.askopenfilename(parent=root, title=title, filetypes=kinds))
    finally:
        root.destroy()
    paths = [str(Path(c)) for c in ((chosen or ()) if multiple else ([chosen] if chosen else []))]
    CHOSEN_SOURCES.update(paths)
    return [{"name": Path(c).name, "path": c, "size": Path(c).stat().st_size} for c in paths]


def readable_source(path) -> bool:
    """Vrai quand la page peut lire ce chemin : choisi dans la fenêtre de choix des fichiers, ou fichier d'origine
    d'un fichier importé.
    Exigences : NXV_IMPORT_REQ_071, NXV_IMPORT_REQ_080."""
    return bool(path) and (str(path) in CHOSEN_SOURCES or database.known_source(path))


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #

def french_date(day) -> str:
    """Une date AAAA-MM-JJ au format JJ/MM/AAAA.
    Exigence : NXV_GEN_REQ_017."""
    return "/".join(reversed(str(day).split("-")))


def guarded(route):
    """Une méthode do_… : une erreur qu'elle n'a pas prévue est écrite au journal avec sa trace, et la page reçoit un
    message en français. Une page fermée pendant la réponse (ConnectionError) n'a rien à recevoir. Une requête sur la
    base est suivie (ACTIVITY) : un changement de base attend sa fin, ou est refusé pendant un import ou une
    vérification.
    Exigences : NXV_GEN_REQ_015, NXV_CONF_REQ_037."""
    @functools.wraps(route)
    def call(self):
        path = urlparse(self.path).path
        try:
            if not path.startswith("/api/") or is_base_route(path) or path in UNTRACKED:
                route(self)
            else:
                with ACTIVITY.use(BaseActivity.kind(self.command, path)):
                    route(self)
        except ConnectionError:
            raise
        except Exception as e:
            journal.unexpected(f"erreur inattendue : {self.command} {urlparse(self.path).path}")
            self.send_unexpected("cette action", e)
    return call


class Handler(SimpleHTTPRequestHandler):
    """Fichiers statiques de interface/ plus une petite API JSON sous /api/.
    Exigence : NXV_CONC_REQ_012."""

    # Types de la page, de sa feuille de style et de son code, fixés ici : sous Windows, le type d'une extension est lu
    # dans le registre, où .js et .css peuvent être mal déclarés (text/plain), et le navigateur refuse alors la feuille
    # de style.
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map,
                      ".html": "text/html; charset=utf-8",
                      ".css": "text/css; charset=utf-8",
                      ".js": "text/javascript; charset=utf-8"}

    def __init__(self, *args, **kwargs):
        """Les fichiers statiques sont servis depuis le dossier interface."""
        super().__init__(*args, directory=str(INTERFACE_DIR), **kwargs)

    def end_headers(self):
        """Ajoute l'en-tête de cache à chaque réponse."""
        # Le navigateur doit vérifier à chaque fois qu'il a la version actuelle de la page (et des réponses de l'API) :
        # sinon une page ouverte avant une mise à jour continue d'exécuter l'ancien code.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def copyfile(self, source, outputfile):
        """Les fichiers statiques aussi par morceaux, pour la même raison que dans send_body."""
        shutil.copyfileobj(source, outputfile, PIECE)

    def send_body(self, body, content_type, status=HTTPStatus.OK, file_name=None):
        """Envoie une réponse avec son type et sa longueur ; avec un nom de fichier, le navigateur l'enregistre."""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        if file_name:
            self.send_header("Content-Disposition", f'attachment; filename="{file_name}"')
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        # Par morceaux : une seule grande écriture s'est parfois bloquée 19 s, puis a été coupée à 130560 octets.
        for start in range(0, len(body), PIECE):
            self.wfile.write(body[start:start + PIECE])

    def send_json(self, data, status=HTTPStatus.OK):
        """Envoie une valeur en JSON."""
        self.send_body(json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", status)

    def send_text_error(self, status, message):
        """Envoie un message d'erreur, affiché tel quel par la page."""
        self.send_body(message.encode("utf-8"), "text/plain; charset=utf-8", status)

    def send_unexpected(self, action, error):
        """Répond à une erreur inattendue pendant `action` : sa cause en français et ce qu'il faut faire, sans trace
        (l'appelant l'a écrite au journal).
        Exigence : NXV_GEN_REQ_015."""
        self.send_text_error(HTTPStatus.INTERNAL_SERVER_ERROR,
                             f"erreur inattendue pendant {action} : {error_text(error)}. Recommencer ; si l'erreur "
                             "revient, son détail est dans la page Journal")

    def send_error(self, code, message=None, explain=None):
        """Les refus de la bibliothèque (adresse inconnue, requête mal formée), en français.
        Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015."""
        self.send_text_error(code, "adresse inconnue" if code == HTTPStatus.NOT_FOUND else
                             f"requête refusée par le serveur (code {int(code)})")

    def read_body(self):
        """Octets envoyés avec la requête."""
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def release_missing(self, path) -> bool:
        """Rien ne s'importe ni ne se vérifie avant import tant que la base n'a pas de release : chaque exigence et
        chaque fichier lui appartiennent. Renvoie vrai quand la requête est refusée.
        Exigence : NXV_CONF_REQ_028."""
        importing = path.startswith("/api/") and path.endswith(("/analyse", "/import", "/load"))
        if (importing or re.fullmatch(rf"/api/check/({KINDS})", path)) and not configuration.get("release"):
            self.send_text_error(HTTPStatus.BAD_REQUEST, NO_RELEASE)
            return True
        return False

    def base_closed(self) -> bool:
        """Quand la base n'est pas ouverte (aucune, introuvable, à migrer ou refusée), seuls la page, ses fichiers et
        les adresses de la base et de la liste des bases (is_base_route) sont servis ; une autre adresse de l'API est
        refusée. Renvoie vrai quand la requête l'est.
        Exigences : NXV_CONF_REQ_036, NXV_CONF_REQ_026."""
        path = urlparse(self.path).path
        if pending is None or not path.startswith("/api/") or is_base_route(path):
            return False
        self.send_text_error(HTTPStatus.CONFLICT, "la base n'est pas ouverte : "
                             + (pending["reason"] or "elle doit d'abord être migrée"))
        return True

    @staticmethod
    def source_of(query):
        """Chemin du fichier d'origine d'un import (paramètre path), gardé seulement s'il a été choisi dans la fenêtre
        de choix des fichiers ou s'il est celui d'un fichier importé ; sinon "" (chemin inconnu).
        Exigence : NXV_IMPORT_REQ_070."""
        path = query.get("path") or ""
        return path if readable_source(path) else ""

    def file_id(self, suffix=""):
        """Numéro de fichier d'une adresse /api/files/<n°><suffixe>, ou None."""
        m = re.fullmatch(rf"/api/files/(\d+){suffix}", urlparse(self.path).path)
        return int(m[1]) if m else None

    @guarded
    def do_GET(self):
        """Routes de lecture de l'API ; toute autre adresse est un fichier statique de l'interface.
        Exigence : NXV_JOURNAL_REQ_002."""
        path = urlparse(self.path).path
        if self.base_closed():
            return
        # L'adresse racine sert la page ; les autres adresses sont des routes de l'API, ou des fichiers statiques de
        # l'interface.
        if path == "/":
            self.path = "/" + INDEX_PAGE
        elif path == "/api/base":   # état de la base et de sa migration (NXV_CONF_REQ_026)
            self.send_json(base_info())
            return
        elif path == "/api/bases":   # liste des bases (NXV_CONF_REQ_034)
            self.send_json(bases_info())
            return
        elif path == "/api/backups":   # sauvegardes de la base ouverte (NXV_BASE_REQ_007)
            self.send_json(backups_info())
            return
        elif path == "/api/files":
            self.send_json(database.list())
            return
        elif path == "/api/files/source":
            # Octets d'un fichier choisi dans la fenêtre de choix des fichiers, ou du fichier d'origine d'un fichier
            # importé (réimport depuis son chemin) ; tout autre chemin est refusé.
            # Exigences : NXV_IMPORT_REQ_071, NXV_IMPORT_REQ_080.
            source = parse_qs(urlparse(self.path).query).get("path", [""])[0]
            if not readable_source(source):
                self.send_text_error(HTTPStatus.FORBIDDEN, "chemin non choisi dans la fenêtre de choix des fichiers")
                return
            try:
                content = Path(source).read_bytes()
            except OSError:
                self.send_text_error(HTTPStatus.NOT_FOUND, f"fichier introuvable : {source}")
                return
            self.send_body(content, "application/octet-stream")
            return
        elif path == "/api/config":
            self.send_json(configuration.to_dict())
            return
        # Couleurs d'état de la page, d'après le jeu choisi dans la configuration.
        # Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_021.
        elif path == "/couleurs.css":   # base fermée : couleurs par défaut
            self.send_body(css(configuration if pending is None else None).encode("utf-8"), "text/css; charset=utf-8")
            return
        elif path == "/api/requirements":   # avec la part de chaque tome et ses délégations
            colors = configuration.get("chart_colors")
            self.send_json({**requirements.to_dict(),
                            "distribution": requirements.distribution(colors.get("tomes")),
                            "delegation_shares": requirements.delegation_shares(colors.get("platforms")),
                            "platform_shares": requirements.platform_shares(colors.get("tomes")),
                            "iadt_shares": requirements.iadt_shares(list(configuration.get("iadt")),
                                                                    colors.get("iadt"), "delegation"),
                            "tome_iadt_shares": requirements.iadt_shares(list(configuration.get("iadt")),
                                                                         colors.get("iadt"), "tome")})
            return
        elif path == "/api/requirements/export":
            self.export_requirements()
            return
        elif path == "/api/requirements/trace":
            # Traçabilité d'une exigence (?id=numéro) : exigence, STDHL, test cases des fiches, et ses faits techniques.
            req_id = (parse_qs(urlparse(self.path).query).get("id") or [""])[0]
            try:
                result = verification.trace(req_id)
            except ValueError as e:
                self.send_text_error(HTTPStatus.NOT_FOUND, error_text(e))
                return
            known = faits.to_dict()
            result["faits"] = [{"number": f["number"], "description": f["description"], "severity": f["severity"]}
                               for f in known["faits"]
                               if configuration.get("use_faits") and f["id"] in known["by_requirement"].get(req_id, [])]
            self.send_json(result)
            return
        elif path == "/api/faits":   # faits techniques, avec leurs exigences
            self.send_json(faits.to_dict())
            return
        elif path == "/api/justifs":   # justificatifs, avec ce qui est à revoir
            self.send_json(justifs.to_dict())
            return
        elif path == "/api/plans":
            # Lignes vérifiées par rapport à la configuration actuelle (plateformes, IADT, MOC, délégation).
            self.send_json(plans.to_dict(configuration))
            return
        elif path == "/api/stdhl":
            self.send_json(stdhl.to_dict())
            return
        elif path == "/api/robot":
            self.send_json(robot.to_dict())
            return
        elif path == "/api/fiches":
            self.send_json(fiches.to_dict())
            return
        elif path in ("/api/verification", "/api/verification/report"):
            selected = []   # une release pour la base : tout est vérifié
            if path == "/api/verification":
                result = verification.run(selected)
                # Les étapes validées de chaque tome, calculées à chaque vérification : tous les tomes du référentiel,
                # dans son ordre, ceux sans exigence compris (has_requirements faux).
                # Une étape sans aucun fichier importé n'est jamais validée (chevron vert sans rien d'importé sinon).
                step_of = {"plan": "plan", "stdhl": "stdhl", "robot": "robot", "xml": "fiches"}
                loaded = {step_of[f["slot"]] for f in database.list() if f.get("slot") in step_of}
                steps = verification.tome_steps(result, loaded)
                result["tome_states"] = [{"tome": name, "has_requirements": name in steps, "done": steps.get(name, [])}
                                         for name in configuration.get("tomes")]
                self.send_json(result)
                return
            try:
                name, content = verification.report(selected)
            except ValueError as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            journal.info("EXPORT", f"rapport de vérification exporté : {name}")
            self.send_body(content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           file_name=name)
            return
        elif path == "/api/releves":
            # Les relevés des statistiques de la plateforme de niveau système, pour la page Évolution.
            self.send_json(releves.to_dict())
            return
        elif path == "/api/backup":
            # Toute la base en SQL, enregistrée par le navigateur.
            # Exigence : NXV_BASE_REQ_003.
            name = time.strftime("nexus-v_%Y-%m-%d_%H-%M.sql")
            self.send_body(sql.dump().encode("utf-8"), "application/sql; charset=utf-8", file_name=name)
            journal.info("EXPORT", f"sauvegarde de la base téléchargée : {name}")
            return
        elif path == "/api/journal":
            # Le journal des actions, les entrées les plus récentes d'abord, pour la page Journal.
            self.send_json(journal.read_entries())
            return
        elif path == "/api/tables":
            self.send_json(sql.table_list())
            return
        elif path == "/api/schema":
            # Schéma des tables, pour le dessin de la page Tables de la base.
            self.send_json(sql.schema())
            return
        elif m := re.fullmatch(r"/api/tables/(\w+)", path):
            try:
                self.send_json(sql.table(m[1]))
                return
            except KeyError:
                self.send_text_error(HTTPStatus.NOT_FOUND, "table inconnue")
                return
        elif path == "/api/info":
            self.send_json(storage_info())
            return
        elif path == "/api/about":
            self.send_json(about_info())
            return
        elif path == "/api/test-report":
            # Le rapport des tests de la livraison installée, ouvert dans un nouvel onglet (NXV_GEN_REQ_026).
            report = test_report()
            if report is None:
                self.send_text_error(HTTPStatus.NOT_FOUND, "aucun rapport des tests pour ce programme")
                return
            self.send_body(report.read_bytes(), "text/html; charset=utf-8")
            return
        elif path == "/api/release-note":
            try:
                note = release_note()
                if note is None:
                    raise FileNotFoundError
                self.send_body(note.read_bytes(), "text/plain; charset=utf-8")
            except OSError:
                self.send_text_error(HTTPStatus.NOT_FOUND, "aucune note de livraison pour cette version")
            return
        # Les règles d'un type de fichier et les vérifications faites, d'après la configuration en cours.
        elif m := re.fullmatch(rf"/api/rules/({KINDS})", path):
            self.send_body(RULES[m[1]](configuration).encode("utf-8"), "text/html; charset=utf-8")
            return
        # Rapport du dernier rejet d'un type, ouvert aussitôt après le rejet.
        elif m := re.fullmatch(rf"/api/rejects/({KINDS})", path):
            report = database.reject(m[1])
            if report is None:
                self.send_text_error(HTTPStatus.NOT_FOUND, "pas de rapport de rejet")
                return
            self.send_body(report.encode("utf-8"), "text/html; charset=utf-8")
            return
        # Rapport de l'import d'un fichier, ouvert par la page Gestion des fichiers dans une nouvelle fenêtre.
        elif (file_id := self.file_id("/rapport")) is not None:
            report = database.report(file_id)
            if report is None:
                self.send_text_error(HTTPStatus.NOT_FOUND, "pas de rapport pour ce fichier")
                return
            self.send_body(report.encode("utf-8"), "text/html; charset=utf-8")
            return
        # Octets bruts d'un fichier enregistré (la page y relit un fichier d'exigences).
        elif (file_id := self.file_id("/content")) is not None:
            content = database.content(file_id)
            if content is None:
                self.send_text_error(HTTPStatus.NOT_FOUND, "fichier introuvable")
                return
            self.send_body(content, "application/octet-stream")
            return
        super().do_GET()

    # noinspection PyPep8Naming
    def export_requirements(self, keep=None):
        """Envoie l'export Excel des exigences, une feuille par plateforme de délégation, avec leurs faits techniques et
        leur sévérité ; `keep` : les seules exigences à exporter, {(tome, numéro)} (filtre de la page Exigences).
        Exigences : NXV_EXPORT_REQ_002, NXV_EXPORT_REQ_007, NXV_FT_REQ_010."""
        known = faits.to_dict()
        by_id = {f["id"]: f for f in known["faits"]}
        facts = {req: sorted((by_id[i] for i in ids if i in by_id), key=lambda f: natural_key(f["number"]))
                 for req, ids in known["by_requirement"].items()}
        try:
            name, content = requirements.export_by_platform(facts, configuration, keep)
        except ValueError as e:
            self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
            return
        journal.info("EXPORT", f"exigences par plateforme exportées : {name}"
                               + (f" ({len(keep)} exigences du filtre de la page)" if keep is not None else ""))
        self.send_body(content, "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", file_name=name)

    @guarded
    def do_POST(self):
        """Routes qui importent ou modifient des données.
        Exigence : NXV_GEN_REQ_015."""
        url = urlparse(self.path)
        if self.base_closed():
            return
        if url.path == "/api/base/migrate":   # avec l'accord de l'utilisateur (NXV_CONF_REQ_026)
            try:
                self.send_json(start_migration())
            except ValueError as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, str(e))
            return
        if url.path == "/api/bases/choose":   # dossier d'une base à ajouter ou à créer (NXV_CONF_REQ_035)
            try:
                title = ("NEXUS-V — dossier vide de la nouvelle base" if parse_qs(url.query).get("for") == ["create"]
                         else "NEXUS-V — dossier d'une base existante")
                self.send_json({"path": choose_directory(str(base_dir.parent if base_dir else Path.home()), title)})
            except ImportError:
                self.send_text_error(HTTPStatus.NOT_IMPLEMENTED,
                                     "sélecteur de dossier indisponible (tkinter absent) : saisir le chemin")
            return
        if m := re.fullmatch(r"/api/bases/(open|add|create|remove)", url.path):   # NXV_CONF_REQ_034
            try:
                data = json.loads(self.read_body() or b"{}")
                self.send_json(base_request(m[1], data if isinstance(data, dict) else {}))
            except (ValueError, OSError, sqlite3.Error) as e:   # ValueError couvre aussi un JSON invalide
                busy = str(e).startswith("changement de base impossible")
                self.send_text_error(HTTPStatus.CONFLICT if busy else HTTPStatus.BAD_REQUEST, error_text(e))
            return
        if m := re.fullmatch(r"/api/backups(/restore|/prune)?", url.path):   # NXV_BASE_REQ_006, NXV_BASE_REQ_007
            try:
                data = json.loads(self.read_body() or b"{}")
                data = data if isinstance(data, dict) else {}
                if m[1] == "/restore":
                    self.send_json(restore_backup(data.get("name")))
                elif m[1] == "/prune":
                    self.send_json(prune_backups(data.get("names")))
                else:
                    self.send_json(create_backup(bool(data.get("files", True))))
            except (ValueError, OSError, sqlite3.Error, zipfile.BadZipFile) as e:   # ValueError : JSON invalide aussi
                busy = "impossible :" in str(e) and "en cours" in str(e)
                self.send_text_error(HTTPStatus.CONFLICT if busy else HTTPStatus.BAD_REQUEST, error_text(e))
            return
        if url.path == "/api/documentation/open":
            # Ouvre un document de la documentation sur le poste ({"name": clé de DOCUMENTS}).
            try:
                name = str(json.loads(self.read_body() or b"{}").get("name") or "")
                open_document(name)
            except KeyError:
                self.send_text_error(HTTPStatus.BAD_REQUEST, "document inconnu")
                return
            except FileNotFoundError as e:
                self.send_text_error(HTTPStatus.NOT_FOUND, error_text(e))
                return
            except (OSError, ValueError) as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, f"document non ouvert : {error_text(e)}")
                return
            self.send_json({"ok": True})
            return
        if url.path == "/api/colors/close":
            # Les états de couleurs trop proches parmi celles envoyées ({état: couleur}), pour la page Configuration.
            # Exigence : NXV_CONF_REQ_022.
            try:
                self.send_json(close_states(dict(json.loads(self.read_body() or b"{}"))))
            except (ValueError, TypeError) as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, f"couleurs illisibles : {error_text(e)}")
            return
        # Exigences : NXV_EXPORT_REQ_006, NXV_EXPORT_REQ_007.
        if url.path == "/api/stdhl/export":
            # Export Excel des lignes de la page STDHL montrées par son filtre, en une feuille :
            # {"rows": [[tome, STDHL, exigence, titre, test], ...]}.
            try:
                rows = [[str(v) for v in row][:5] for row in json.loads(self.read_body() or b"{}").get("rows") or []]
            except (ValueError, TypeError, AttributeError) as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, f"lignes illisibles : {error_text(e)}")
                return
            if not rows:
                self.send_text_error(HTTPStatus.BAD_REQUEST, "aucune ligne à exporter")
                return
            workbook = openpyxl.Workbook()
            if (active := workbook.active) is not None:   # la feuille vide du classeur neuf
                workbook.remove(active)
            ws = write_sheet(workbook, "STDHL", [["Tome", "STDHL", "Exigence", "Titre", "Test demandé"], *rows])
            ws.auto_filter.ref = ws.dimensions
            buffer = io.BytesIO()
            workbook.save(buffer)
            name = f"NEXUS-V_STDHL_{time.strftime('%Y-%m-%d')}.xlsx"
            journal.info("EXPORT", f"lignes des STDHL exportées : {name} ({len(rows)} lignes)")
            self.send_body(buffer.getvalue(), "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           file_name=name)
            return
        if url.path == "/api/requirements/export":
            # Export des seules exigences montrées par le filtre de la page : {"requirements": [[tome, numéro], ...]}.
            try:
                data = json.loads(self.read_body() or b"{}")
                keep = {(str(t), str(i)) for t, i in data.get("requirements") or []}
            except (ValueError, TypeError) as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, f"liste d'exigences illisible : {error_text(e)}")
                return
            self.export_requirements(keep)
            return
        if url.path == "/api/storage":
            try:
                data = json.loads(self.read_body() or b"{}")
                # {path, copy} : le nouveau dossier des fichiers et si les fichiers y sont copiés.
                old = files_dir
                change_storage(data.get("path"), bool(data.get("copy")))
                journal.info("CONFIG", f"dossier des fichiers importés : {old} → {files_dir}"
                                       + (" (fichiers copiés)" if data.get("copy") else ""))
            except ValueError as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            self.send_json(storage_info())
            return
        if m := re.fullmatch(r"/api/tables/(\w+)", url.path):
            table = m[1]
            self.change_table(lambda values: sql.insert_row(table, values), "ajout", table)
            return
        # Exigence : NXV_EVOL_REQ_001.
        if url.path == "/api/releves":
            # Relevé du jour des statistiques de la plateforme de niveau système, d'après la vérification de toute la
            # base ; il remplace un relevé du même jour.
            platform = configuration.get("system_platform")
            try:
                if not platform:
                    raise ValueError("régler d'abord la plateforme de niveau système "
                                     "(Configuration > Général)")
                result = verification.run([])
                if not result.get("rows"):
                    raise ValueError("aucune exigence vérifiée : rien à enregistrer")
                figures = releves.measure(result, fiches.documents(), robot.documents(), platform,
                                                configuration.get("tomes"))
                if not figures["tomes"]:
                    raise ValueError(f"aucune exigence déléguée à la plateforme {platform} : rien à enregistrer")
                releve_id, replaced = releves.save(figures, platform, configuration.get("release"))
            except ValueError as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            saved = next(r for r in releves.to_dict()["releves"] if r["id"] == releve_id)
            journal.info("STATISTIQUES", f"statistiques de la plateforme {platform} enregistrées pour le "
                                        f"{french_date(saved['date'])}"
                                         + (" (relevé du jour remplacé)" if replaced else ""))
            self.send_json({"releve": saved, "replaced": replaced})
            return
        if url.path == "/api/files/choose":
            # Fenêtre de choix des fichiers d'une boîte d'import, ouverte sur ce PC : la page reçoit leurs chemins.
            # Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_071.
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if query.get("slot") not in SLOT_KINDS:
                    raise ValueError(f"boîte d'import inconnue : {query.get('slot')}")
                self.send_json({"files": choose_files(query["slot"], query.get("multiple", "1") != "0")})
            except ValueError as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
            except ImportError:
                self.send_text_error(HTTPStatus.NOT_IMPLEMENTED,
                                     "fenêtre de choix des fichiers indisponible (tkinter absent)")
            return
        if url.path == "/api/files/check":
            # Contrôle des fichiers d'origine à la demande, puis la liste des fichiers avec leur état.
            # Exigences : NXV_IMPORT_REQ_072, NXV_IMPORT_REQ_075.
            check_sources()
            self.send_json(database.list())
            return
        if (file_id := self.file_id("/forget")) is not None:
            # Chemin du fichier d'origine oublié : le fichier reste, il n'est plus contrôlé.
            # Exigences : NXV_IMPORT_REQ_081, NXV_IMPORT_REQ_075.
            record = database.get(file_id)
            if record is None or not database.forget_source(file_id):
                self.send_text_error(HTTPStatus.NOT_FOUND, "fichier inconnu")
                return
            journal.info("FICHIER", f"chemin d'origine oublié : {record['name']} ({record['source_path']})")
            self.send_json(database.get(file_id))
            return
        # Exigence : NXV_IMPORT_REQ_055.
        if url.path == "/api/files/delete":
            # Plusieurs fichiers à la fois : {ids: [numéros de fichier]} ; les numéros déjà partis sont laissés de côté.
            try:
                ids = [int(i) for i in json.loads(self.read_body() or b"{}").get("ids", [])]
            except (ValueError, TypeError) as e:
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            # Une réponse par fichier retiré, dans l'ordre demandé.
            self.send_json([self.remove_file(i) for i in ids if database.get(i)])
            return
        # Exigences : NXV_GEN_REQ_037, NXV_GEN_REQ_051.
        if url.path == "/api/stdhl/edit":
            # Ligne d'un STDHL modifiée à la main : {file_id, action: add|update|delete|restore, requirement, test,
            # new_requirement, new_test}.
            try:
                data = json.loads(self.read_body() or b"{}")
                result = stdhl.edit(int(data.get("file_id") or 0), data.get("action"),
                                    data.get("requirement"), data.get("test"),
                                    data.get("new_requirement"), data.get("new_test"), configuration)
                record = database.get(int(data.get("file_id") or 0)) or {}
                line = f"{data.get('requirement')} / {data.get('test') or 'sans test'}"
                what = {"add": f"ligne ajoutée : {line}", "delete": f"ligne supprimée : {line}",
                        "restore": f"ligne rétablie : {line}",
                        "update": f"ligne modifiée : {line} → {data.get('new_requirement')} / "
                                  f"{data.get('new_test') or 'sans test'}"}.get(data.get("action"), line)
                journal.info("STDHL", f"{record.get('name', data.get('file_id'))} : {what}")
                if configuration.get("process_stdhl"):   # les tests demandés ont pu changer
                    self.reread_fiches()
                self.send_json(result)
                return
            except (ValueError, TypeError) as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
        # Exigence : NXV_RESULT_REQ_004.
        if url.path == "/api/fiches/result":
            # Résultat d'un test case d'un fichier de fiches changé à la main : {file_id, test, test_case, result}.
            try:
                data = json.loads(self.read_body() or b"{}")
                previous = fiches.set_result(int(data.get("file_id") or 0), data.get("test"), data.get("test_case"),
                                             data.get("result"))
                record = database.get(int(data.get("file_id") or 0)) or {}
                journal.info("RÉSULTATS", f"{record.get('name', data.get('file_id'))} : {data.get('test')} / "
                                      f"{data.get('test_case') or 'sans test case'} : résultat "
                                      f"{', '.join(previous) or '(aucun)'} → {data.get('result')}")
            except (ValueError, TypeError) as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            self.send_json({"ok": True})
            return
        # Sans exigence depuis la 1.8.0 : le nom du test n'est pas modifiable (NXV_GEN_REQ_037).
        if url.path == "/api/tests/rename":
            # Nom d'un test changé dans la page STDHL : {old, new} ; chaque STDHL et chaque fiche qui le cite suit.
            try:
                data = json.loads(self.read_body() or b"{}")
                name = sql.rename_test(data.get("old"), data.get("new"))
                journal.info("STDHL", f"test renommé : {data.get('old')} → {name}")
                self.send_json({"name": name})
                return
            except ValueError as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
        if url.path in ("/api/faits/edit", "/api/faits/assign", "/api/faits/link"):
            # Faits techniques : {action: add|update|delete|restore, id, number, description, severity} ; les faits
            # d'une exigence : {req_id, faits: [id]} ; un fait associé à une exigence ou retiré : {req_id, number,
            # action: add|remove}.
            try:
                data = json.loads(self.read_body() or b"{}")
                known = {f["id"]: f for f in faits.to_dict()["faits"]}
                if url.path == "/api/faits/edit":
                    old = known.get(data.get("id")) or {}
                    result = {"id": faits.edit(data.get("action"), data.get("id"), data.get("number"),
                                               data.get("description"), data.get("severity"))}
                    action = data.get("action")
                    new = {f["id"]: f for f in faits.to_dict()["faits"]}.get(result["id"]) or {}
                    label = lambda fact: SEVERITIES.get(fact.get("severity"), "")
                    if action == "add":
                        journal.info("FAIT", f"fait technique créé : {new.get('number')} ({label(new)}) — "
                                             f"{new.get('description')}")
                    elif action == "delete":
                        # Gardé barré quand il vient d'un fichier, retiré pour de bon quand il a été ajouté à la main.
                        journal.info("FAIT", f"fait technique supprimé : {old.get('number')} ({label(old)}) — "
                                             f"{old.get('description', '')}"
                                             + (f" (associé à {', '.join(old['requirements'])})"
                                                if old.get("requirements") else "")
                                             + (" ; gardé barré, il peut être rétabli" if result["id"] else ""))
                    elif action == "restore":
                        journal.info("FAIT", f"fait technique rétabli : {old.get('number')} ({label(old)})")
                    else:
                        lines = journal.changes({"numéro": old.get("number"), "description": old.get("description"),
                                                 "sévérité": label(old)},
                                                {"numéro": new.get("number"), "description": new.get("description"),
                                                 "sévérité": label(new)})
                        journal.info("FAIT", f"fait technique {old.get('number')} modifié"
                                             + ("\n" + "\n".join(lines) if lines else " (aucun changement)"))
                elif url.path == "/api/faits/link":
                    faits.link(data.get("req_id"), data.get("number"), data.get("action"))
                    journal.info("FAIT", f"{data.get('number')} " + ("associé à" if data.get("action") == "add"
                                                                       else "retiré de") + f" {data.get('req_id')}")
                    result = {"ok": True}
                else:
                    faits.assign(data.get("req_id"), data.get("faits") or [])
                    numbers = [known[i]["number"] for i in data.get("faits") or [] if i in known]
                    journal.info("FAIT", f"faits techniques de {data.get('req_id')} : {journal.text_of(numbers)}")
                    result = {"ok": True}
            except (ValueError, TypeError) as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            self.send_json(result)
            return
        # Exigence : NXV_JUSTIF_REQ_006.
        if url.path == "/api/justifs/edit":
            # Justificatif saisi à la main : {action: add|update|delete|restore, id, requirement, method, reference,
            # conclusion, date}.
            try:
                data = json.loads(self.read_body() or b"{}")
                old = next((j for j in justifs.justifs() if j["id"] == data.get("id")), None)
                result = {"id": justifs.edit(data.get("action"), data.get("id"), data)}
                new = next((j for j in justifs.justifs() if j["id"] == result["id"]), None)
                self.journal_justif(data.get("action"), old, new)
            except (ValueError, TypeError) as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            self.send_json(result)
            return
        if url.path == "/api/requirements/edit":
            # Modification à la main d'une exigence : {tome, action: add|update|delete|restore, id, requirement}, et ses
            # faits techniques (faits : [id]) quand la page les envoie.
            try:
                data = json.loads(self.read_body() or b"{}")
                if "faits" in data:   # contrôlés d'abord : une saisie refusée ne modifie rien
                    faits.checked(data.get("faits"))
                tome = str(data.get("tome") or "")
                old = next((r for r in (requirements.get(tome) or {}).get("requirements", [])
                            if r["id"] == data.get("id")), None)
                with sql.transaction():   # le changement et la relecture : tout, ou rien (NXV_EXIG_REQ_011)
                    req = requirements.edit(tome, data.get("action"), data.get("id"),
                                            data.get("requirement"), configuration)
                    # Les faits techniques envoyés : ceux de l'exigence (son id ne change pas quand son numéro change).
                    if req is not None and data.get("action") in ("add", "update") and "faits" in data:
                        faits.assign(req["id"], data.get("faits") or [])
                    self.reread_documents(tome)   # un numéro cité peut être devenu connu, ou ne plus l'être
                self.journal_requirement(tome, data.get("action"), data.get("id"), old, req)
            except ValueError as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            self.send_json({"requirement": req})
            return
        if self.release_missing(url.path):   # ni import ni vérification avant import sans release (NXV_CONF_REQ_028)
            return
        if url.path in ("/api/requirements/analyse", "/api/requirements/import"):
            # Fichier d'exigences envoyé tel quel (corps) ; sa lecture et l'import sont faits par RequirementsDatabase.
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            # Seules les exigences de la release de la base sont importées.
            selected = [configuration.get("release")]
            content = b""
            # Un seul import à la fois (NXV_GEN_REQ_016) : l'enregistrement est refusé pendant un autre.
            held = url.path.endswith("/import")
            if held and not IMPORTS.take():
                self.read_body()   # le fichier envoyé est lu, sinon la connexion est coupée avant la réponse
                self.send_text_error(HTTPStatus.CONFLICT, IMPORT_BUSY)
                return
            try:
                content = self.read_body()
                FileDatabase.expect_type("requirements", query.get("name"))   # NXV_IMPORT_REQ_058
                # Les choix de l'utilisateur, en JSON, viennent avant le fichier.
                # Le corps est le JSON des choix (choices_size octets : lignes et versions gardées), suivi
                # des octets du fichier Excel.
                size = int(query.get("choices_size") or 0)
                choices = json.loads(content[:size]) if size else None
                content = content[size:]
                if url.path.endswith("/analyse"):
                    # Le tome n'est jamais deviné d'après le nom du fichier : l'utilisateur le choisit.
                    self.send_json(requirements.analyse(content, query.get("sheet") or None,
                                                        (query.get("tome") or "").strip() or None,
                                                        configuration, selected, choices))
                    return
                # Import : le fichier est enregistré et ses exigences écrites, les conflits étant réglés par les choix.
                if not query.get("name") or not (query.get("tome") or "").strip():
                    raise ValueError("paramètres name / tome manquants")
                # Les différences avec le tome, calculées avant l'import, pour le journal.
                diff = requirements.analyse(content, query.get("sheet") or None, query["tome"].strip(),
                                            configuration, selected, choices).get("diff")
                # Le rapport de l'import : celui de la vérification avant import, sur la base d'avant l'import.
                # Calculé avec le tome choisi à l'import : le même rapport que la loupe pour ce tome.
                report = self.import_report("requirements", query["name"], content, sheet=query.get("sheet") or "",
                                            tome=query["tome"].strip())
                # L'import et la relecture des documents : tout est enregistré, ou rien ne l'est
                # (NXV_IMPORT_REQ_011, NXV_CONC_REQ_013).
                with sql.transaction(), database.importing_from(self.source_of(query)):
                    # Les changements faits à la main dans les STDHL sont mis de côté : l'import recrée les exigences.
                    # De même pour les résultats des fiches (NXV_GEN_REQ_046).
                    stdhl_marks, result_marks = stdhl.marks(), fiches.marks()
                    before = {r["id"] for r in requirements.requirements()}
                    # Choix toujours donnés depuis la page ({} sans choix) : une nouvelle plateforme non acceptée refuse
                    # l'import.
                    summary = requirements.import_file(database, content, query["name"], query["tome"].strip(),
                                                       query.get("sheet") or None, configuration, selected,
                                                       choices or {})
                    # Les documents ne gardent que des exigences de la base : relus, avec les changements faits à la
                    # main dans les STDHL.
                    self.reread_documents(summary["tome"], stdhl_marks, result_marks)
                    # Une exigence revenue dans la base retrouve ce que les fichiers déjà importés lui donnent.
                    back = {r["id"] for r in requirements.requirements()} - before
                    for base in (faits, justifs):
                        base.restore(database, configuration, requirements=back)
                if report:
                    database.save_report(summary["file_id"], report)
                summary["report"] = bool(report)   # la page propose de l'ouvrir
                database.remove_reject("requirements")
                self.journal_import(query, summary, diff)
            except ValueError as e:
                # Rejeté (analyse ou import) : son rapport de rejet est gardé.
                self.reject("requirements", query, content, error_text(e))
                return
            except Exception as e:   # erreur inattendue : tracée, et la page reçoit un message au lieu d'attendre
                journal.erreur("IMPORT", f"import d'exigences en échec : {query.get('name', '')}")
                self.send_unexpected("l'import", e)
                return
            finally:
                if held:
                    IMPORTS.release()
            self.send_json(summary)
            return
        if m := re.fullmatch(r"/api/(plans|stdhl|robot|fiches|justifs|faits)/(analyse|load)", url.path):
            # Fichier de plan, STDHL, fiche Robot ou fiches envoyé tel quel (corps) : la classe du sujet le lit et
            # l'enregistre.
            # Les deux mêmes temps pour chaque document : /analyse lit le fichier et renvoie ce que l'utilisateur doit
            # régler, rien n'est enregistré ; /load enregistre le fichier et son contenu avec les décisions de
            # l'utilisateur.
            base = {"plans": plans, "stdhl": stdhl, "robot": robot, "fiches": fiches, "justifs": justifs,
                    "faits": faits}[m[1]]
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            content = b""
            # Un seul import à la fois (NXV_GEN_REQ_016) : l'enregistrement est refusé pendant un autre.
            held = m[2] == "load"
            if held and not IMPORTS.take():
                self.read_body()   # le fichier envoyé est lu, sinon la connexion est coupée avant la réponse
                self.send_text_error(HTTPStatus.CONFLICT, IMPORT_BUSY)
                return
            try:
                content = self.read_body()
                if not query.get("name"):
                    raise ValueError("paramètre name manquant")
                FileDatabase.expect_type(m[1], query["name"])   # NXV_IMPORT_REQ_058
                # Un plan d'acceptation, un STDHL ou une fiche Robot ne s'importe que si son étape est dans le
                # processus retenu.
                step = {"plans": ("process_plan", "le plan d'acceptation n'est pas retenu"),
                        "stdhl": ("process_stdhl", "le STDHL n'est pas retenu"),
                        "robot": ("process_robot", "l'étape Robot n'est pas retenue")}.get(m[1])
                refuse_unused(m[1])
                if step and not configuration.get(step[0]):
                    raise ValueError(f"{step[1]} dans le processus de la release (Configuration > Général)")
                # Un STDHL spécifie les exigences de la plateforme de niveau système : sans elle, il n'est pas importé.
                if base is stdhl and not configuration.get("system_platform"):
                    raise ValueError(NO_SYSTEM_PLATFORM)
                if base is robot and not configuration.get("system_platform"):
                    raise ValueError(NO_SYSTEM_PLATFORM_ROBOT)
                if m[2] == "analyse":
                    if base is plans:   # avec tome et releases : inconnues et exigences d'un autre plan
                        self.send_json(plans.analyse(content, configuration, (query.get("tome") or "").strip(),
                                                     [configuration.get("release")], query["name"]))
                        return
                    if base is fiches:   # avec le tome (aucun : tous les tomes) : les numéros à ignorer
                        self.send_json(fiches.analyse(content, configuration, [configuration.get("release")],
                                                      (query.get("tome") or "").strip()))
                        return
                    if base is justifs:   # rien à décider : l'import accepte le fichier, ou le rejette
                        self.send_json({"rows": len(base.read(content, configuration)["rows"])})
                        return
                    if base is faits:   # les faits saisis à la main que l'import supprimerait (NXV_FT_REQ_008)
                        self.send_json(faits.analyse(content, configuration))
                        return
                    if base is robot:   # le test (nom du fichier), ses test cases et ses exigences
                        self.send_json(robot.analyse(requirements, content, query["name"], configuration))
                        return
                    args = (content, query["name"], configuration) if base is stdhl else (content, configuration)
                    self.send_json(base.analyse(*args))
                    return
                # Import : le tome choisi (aucun pour un fichier STDHL ou de fiches qui s'applique à tous les
                # tomes), les décisions sur les lignes à régler, et pour un fichier de fiches la plateforme d'où il
                # vient.
                extra = {}
                decisions = json.loads(query["decisions"]) if query.get("decisions") else None
                if base in (plans, fiches):   # décisions sur les lignes à régler, en JSON
                    extra = {**extra, "decisions": decisions}
                if base is fiches:   # la plateforme d'où vient le fichier de fiches
                    extra["platform"] = (query.get("platform") or "").strip()
                if base is faits:   # les faits ajoutés à la main absents du classeur à supprimer (NXV_GEN_REQ_053)
                    extra["manual_delete"] = [int(i) for i in (query.get("manual_delete") or "").split(",") if i]
                # Le rapport de l'import : celui de la vérification avant import, sur la base d'avant l'import.
                report = self.import_report(m[1], query["name"], content, str(extra.get("platform") or ""))
                # Le fichier, son contenu et ceux qu'il remplace : tout, ou rien (NXV_IMPORT_REQ_011).
                with sql.transaction(), database.importing_from(self.source_of(query)):
                    result = base.load_file(database, requirements, content, query["name"],
                                            (query.get("tome") or "").strip(), [configuration.get("release")],
                                            configuration, **extra)
                if report:
                    database.save_report(result["file_id"], report)
                result["report"] = bool(report)   # la page propose de l'ouvrir
                database.remove_reject(m[1])
                self.journal_load(m[1], query["name"], result, extra)
                if base is stdhl:   # de nouveaux tests demandés : les fiches sont relues avec eux
                    self.reread_fiches()
            except ValueError as e:
                # Rejeté (analyse ou import) : son rapport de rejet est gardé.
                self.reject(m[1], query, content, error_text(e))
                return
            except Exception as e:   # erreur inattendue : tracée, et la page reçoit un message au lieu d'attendre
                journal.erreur("IMPORT", f"import ({m[1]}) en échec : {query.get('name', '')}")
                self.send_unexpected("l'import", e)
                return
            finally:
                if held:
                    IMPORTS.release()
            self.send_json(result)
            return
        if m := re.fullmatch(rf"/api/check/({KINDS})", url.path):
            # Fichiers d'une étape vérifiés avant leur import, rien n'est enregistré : le corps est la liste JSON des
            # fichiers [{name, size}] (manifest_size octets), puis les octets de chaque fichier dans cet ordre. La
            # réponse porte le rapport HTML écrit par FileCheck.
            query = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                body = self.read_body()
                if m[1] == "stdhl" and not configuration.get("system_platform"):
                    raise ValueError(NO_SYSTEM_PLATFORM)
                if m[1] == "robot" and not configuration.get("system_platform"):
                    raise ValueError(NO_SYSTEM_PLATFORM_ROBOT)
                size = int(query.get("manifest_size") or 0)
                manifest = json.loads(body[:size] or b"[]")
                files, at = [], size
                for f in manifest:
                    # Un fichier de fiches vient avec la plateforme choisie pour lui, un classeur d'exigences avec la
                    # feuille choisie (s'il en a plusieurs).
                    files.append((str(f["name"]), body[at:at + int(f["size"])])
                                 + ((str(f.get("platform") or ""),) if m[1] == "fiches" else ())
                                 # Un classeur d'exigences : sa feuille, puis le tome choisi ("" : nouveau tome ;
                                 # absent : deviné).
                                 + ((str(f.get("sheet") or ""), None if f.get("tome") is None else str(f["tome"]))
                                    if m[1] == "requirements" else ()))
                    at += int(f["size"])
                if not files:
                    raise ValueError("aucun fichier à vérifier")
                refuse_unused(m[1])
                check = {"requirements": file_check.check_requirements, "plans": file_check.check_plans,
                         "stdhl": file_check.check_stdhl, "robot": file_check.check_robot,
                         "fiches": file_check.check_fiches, "justifs": file_check.check_justifs,
                         "faits": file_check.check_faits}[m[1]]
                self.send_json(check(files))
                return
            except (ValueError, KeyError, TypeError) as e:   # couvre aussi un JSON invalide
                self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
                return
            except Exception as e:   # erreur inattendue : tracée, et la page reçoit un message au lieu d'attendre
                journal.erreur("IMPORT", f"vérification avant import ({m[1]}) en échec")
                self.send_unexpected("la vérification", e)
                return
        if url.path == "/api/storage/choose":
            try:
                self.send_json({"path": choose_directory(str(files_dir))})
                return
            except ImportError:
                self.send_text_error(HTTPStatus.NOT_IMPLEMENTED,
                                     "sélecteur de dossier indisponible (tkinter absent) : saisir le chemin")
                return
        self.send_text_error(HTTPStatus.NOT_FOUND, "adresse inconnue")

    def change_table(self, change, action, table, row_id=None):
        """Applique la modification d'une ligne de table (page Tables de la base), d'après les valeurs envoyées en
        JSON, et la trace dans le journal avec les valeurs avant et après.
        Exigences : NXV_BASE_REQ_001, NXV_BASE_REQ_005, NXV_CONC_REQ_014."""
        row = lambda: sql.get_row(table, row_id) if table in sql.tables and row_id is not None else None
        try:
            before = row()
            values = json.loads(self.read_body() or b"{}")
            change(values)
        except KeyError:
            self.send_text_error(HTTPStatus.NOT_FOUND, "table inconnue")
            return
        except ValueError as e:   # couvre aussi un JSON invalide
            self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))
            return
        if action == "ajout":
            journal.info("TABLE", f"{table} : ligne ajoutée : " + journal.text_of(values))
        elif action == "suppression":
            journal.info("TABLE", f"{table} : ligne {row_id} supprimée : " + journal.text_of(dict(before or {})))
        else:
            lines = journal.changes(dict(before or {}), dict(row() or {}))
            journal.info("TABLE", f"{table} : ligne {row_id} modifiée" + ("\n" + "\n".join(lines) if lines else
                                                                            " (aucun changement)"))
        self.send_json({"ok": True})

    @staticmethod
    def import_report(kind, name, content, platform="", sheet="", tome=None) -> Optional[str]:
        """Le rapport HTML de l'import d'un fichier (voir import_check), ou None.
        Exigence : NXV_IMPORT_REQ_009."""
        result = Handler.import_check(kind, name, content, platform, sheet, tome)
        return result["html"] if result else None

    @staticmethod
    def import_check(kind, name, content, platform="", sheet="", tome=None) -> Optional[dict]:
        """Rapport HTML de l'import d'un fichier, le même que la vérification avant import, calculé sur la base telle
        qu'elle est avant l'import (pour un classeur d'exigences, sur la feuille importée) ; None quand le calcul
        échoue (l'import, lui, se fait quand même).
        Exigence : NXV_IMPORT_REQ_009."""
        # noinspection PyBroadException
        try:
            if kind == "requirements":
                # Avec le tome choisi à l'import (None : deviné, comme une loupe sans choix).
                result = file_check.check_requirements([(name, content, sheet, tome)])
            elif kind == "plans":
                result = file_check.check_plans([(name, content)])
            elif kind == "stdhl":
                result = file_check.check_stdhl([(name, content)])
            elif kind == "robot":
                result = file_check.check_robot([(name, content)])
            elif kind == "fiches":
                result = file_check.check_fiches([(name, content, platform)])
            elif kind == "justifs":
                result = file_check.check_justifs([(name, content)])
            elif kind == "faits":
                result = file_check.check_faits([(name, content)])
            else:
                return None
        # Le rapport n'est qu'un complément : quelle que soit l'erreur, l'import continue sans lui.
        except Exception:
            return None
        return result

    def reject(self, kind, query, content, message):
        """Fichier rejeté à l'import : écrit son rapport de rejet (la vérification avant import, avec le motif du
        refus en tête ; le motif seul quand elle n'a pas pu être faite), puis renvoie l'erreur à la page.
        Exigences : NXV_IMPORT_REQ_011, NXV_IMPORT_REQ_062, NXV_IMPORT_REQ_063."""
        name = query.get("name") or ""
        # Un motif de plusieurs lignes (erreurs de référence, une par ligne) garde ses sauts de ligne.
        reason = (f'<p class="reject" style="white-space: pre-line"><strong>Import rejeté</strong> : '
                  f'{html.escape(message)}</p>')
        tome = (query.get("tome") or "").strip() or None   # le tome choisi à l'import d'exigences, s'il l'a été
        result = (self.import_check(kind, name, content, query.get("platform") or "", query.get("sheet") or "", tome)
                  if content else None)
        report = result["html"] if result else None
        if report:
            # Le rapport détaille les problèmes : le bandeau ne fait que les compter (le motif complet reste quand le
            # rapport ne trouve aucun problème bloquant).
            blocking = (result or {}).get("summary", {}).get("blocking", 0)
            if blocking:
                reason = (f'<p class="reject"><strong>Import rejeté</strong> : '
                          f'{plural(blocking, "problème bloquant", "problèmes bloquants")}, '
                          f'détaillé{"s" if blocking > 1 else ""} ci-dessous.</p>')
            report = report.replace("</h1>", "</h1>\n" + reason, 1)
        else:
            report = (f'<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Rapport d\'import — '
                      f'import rejeté</title></head><body style="font-family: sans-serif; margin: 24px">'
                      f'<h1>Rapport d\'import — import rejeté</h1><p>{html.escape(name)}</p>{reason}</body></html>')
        # Gardé comme dernier rejet du type : le bouton Rapport de sa boîte l'ouvre.
        database.save_reject(kind, report)
        journal.refus("IMPORT", f"{KIND_LABELS.get(kind, kind)} {name} rejeté : {message}")
        self.send_text_error(HTTPStatus.BAD_REQUEST, message)
        return

    @staticmethod
    def reread_documents(tome, stdhl_marks=(), result_marks=()):
        """Les exigences d'un tome ont changé (import ou saisie à la main) : son plan d'acceptation est à réimporter, et
        les documents enregistrés sont relus depuis leur copie. `stdhl_marks` : les changements faits à la main dans
        les STDHL, à remettre avant de relire les fiches ; `result_marks` : les résultats des fiches, à remettre après.
        Appelé dans la transaction qui change les exigences.
        Exigences : NXV_IMPORT_REQ_012, NXV_IMPORT_REQ_036, NXV_EXIG_REQ_011, NXV_GEN_REQ_046."""
        plans.mark_stale([tome])
        plans.read_missing(database, configuration, again=True)
        stdhl.read_missing(database, configuration, again=True)
        stdhl.restore_marks(stdhl_marks)
        robot.read_missing(database, configuration, again=True)
        fiches.read_missing(database, configuration, again=True)
        fiches.restore_marks(result_marks)

    @staticmethod
    def reread_fiches():
        """Relit les fiches enregistrées depuis leur copie : les règles du STDHL (tests et test cases demandés)
        s'appliquent à celles de la plateforme de niveau système quand le STDHL est dans le processus retenu. Appelé
        quand le STDHL entre dans le processus ou en sort, quand les STDHL changent, ou la plateforme de niveau
        système. Les résultats changés à la main sont gardés (store_tests).
        Exigences : NXV_PROCESS_REQ_003, NXV_IMPORT_REQ_012."""
        names = fiches.read_missing(database, configuration, again=True)
        if names:
            journal.info("RÉSULTATS", f"fichiers de résultats relus ({len(names)}) : " + ", ".join(names))

    @staticmethod
    def remove_file(file_id):
        """Retire un fichier et ce qui en vient, avec les fichiers de son groupe (un fichier d'exigences part avec
        les autres fichiers d'exigences de son tome, que peut garder une base qui a connu le mode complément, supprimé
        dans la 1.8.0). Renvoie ce qui a été retiré.
        Exigence : NXV_IMPORT_REQ_053."""
        # Les exigences importées de ces fichiers quittent la base avec eux (la cascade SQL les retirerait aussi ; elles
        # sont retirées d'abord pour dire ce qui a été retiré).
        group = database.group(file_id)
        removed = {"deleted": file_id, "group": group, "requirements_removed": {}}
        records = [database.get(i) or {} for i in group]
        with sql.transaction():   # tout est retiré, ou rien (NXV_CONC_REQ_013)
            for i, record in zip(group, records):
                for tome, n in requirements.remove_file(i).items():
                    removed["requirements_removed"][tome] = removed["requirements_removed"].get(tome, 0) + n
                # Les justificatifs et les faits techniques d'un fichier partent avec lui, sauf ceux qu'un autre fichier
                # donne aussi (NXV_CONC_REQ_019).
                base = {"justif": justifs, "ft": faits}.get(record.get("slot") or "")
                lost = base.owned(i) if base else ()
                database.remove(i)
                if base:
                    base.restore(database, configuration, lost)
        # Les exigences de ces tomes ont changé : leurs plans d'acceptation sont à réimporter.
        plans.mark_stale(list(removed["requirements_removed"]))
        # Un STDHL retiré : les tests qu'il demandait ne le sont plus, les fiches sont relues.
        if configuration.get("process_stdhl") and any(r.get("slot") == "stdhl" for r in records):
            Handler.reread_fiches()
        # Sans plus aucune exigence, les derniers rejets n'ont plus d'objet.
        database.prune_reports(requirements.tomes())
        gone = removed["requirements_removed"]
        journal.info("FICHIER", "supprimé : " + ", ".join(f"{r.get('name')} ({SLOT_LABELS.get(r.get('slot') or '', r.get('slot'))})"
                                                          for r in records)
                     + (" ; exigences retirées : " + ", ".join(f"{t} ({n})" for t, n in gone.items()) if gone else ""))
        return removed

    @staticmethod
    def journal_requirement(tome, action: str, old_id, old, req):
        """Trace d'une exigence modifiée à la main : ajout (ses champs), modification (avant → après), suppression,
        rétablissement.
        Exigence : NXV_JOURNAL_REQ_001."""
        fields = lambda r: {"numéro": r.get("id"), "titre": r.get("title"), "releases": r.get("releases"),
                            "IADT": r.get("iadt"), "MOC": r.get("moc"), "délégation": r.get("delegation"),
                            "validation": VALIDATION_STATES.get(r.get("validation"), r.get("validation")),
                            "clé": "oui" if r.get("is_key") else "non",
                            "spéciale": "oui" if r.get("is_special") else "non"}
        if action == "add" and req:
            journal.info("EXIGENCE", f"{req['id']} ajoutée ({tome})\n"
                                     + "\n".join(f"{k} : {journal.text_of(v)}" for k, v in fields(req).items()))
        elif action == "update" and req:
            lines = journal.changes(fields(old or {}), fields(req))
            journal.info("EXIGENCE", f"{old_id} modifiée ({tome})" + ("\n" + "\n".join(lines) if lines
                                                                       else " (aucun changement)"))
        elif action == "delete":
            journal.info("EXIGENCE", f"{old_id} supprimée ({tome})")
        elif action == "restore":
            journal.info("EXIGENCE", f"{old_id} rétablie ({tome})")

    @staticmethod
    def journal_justif(action: str, old, new):
        """Trace d'un justificatif saisi, modifié (avant → après), supprimé ou rétabli à la main.
        Exigence : NXV_JOURNAL_REQ_001."""
        fields = lambda j: {"exigence": j["requirement"], "méthode": METHODS[j["method"]], "référence": j["reference"],
                            "conclusion": CONCLUSIONS[j["conform"]], "date": french_date(j["date"])} if j else {}
        name = lambda j: f"{j['requirement']} ({j['reference']})"
        if action == "delete":
            # Gardé barré quand il vient d'un fichier, retiré pour de bon quand il a été ajouté à la main.
            journal.info("JUSTIFICATIF", f"{name(old)} supprimé"
                         + (" ; gardé barré, il peut être rétabli" if new else ""))
        elif action == "restore":
            journal.info("JUSTIFICATIF", f"{name(old)} rétabli")
        elif action == "add":
            journal.info("JUSTIFICATIF", f"{name(new)} ajouté\n"
                         + "\n".join(f"{k} : {v}" for k, v in fields(new).items()))
        else:
            lines = journal.changes(fields(old), fields(new))
            journal.info("JUSTIFICATIF", f"{name(old)} modifié" + ("\n" + "\n".join(lines) if lines
                                                                  else " (revu, aucun changement)"))

    @staticmethod
    def journal_import(query, summary, diff):
        """Trace d'un fichier d'exigences importé : tome, nouveau ou remplacé, comptes, puis le détail des différences.
        Exigence : NXV_JOURNAL_REQ_001."""
        mode = "nouveau tome" if summary.get("created") else "remplacement"
        lines = [f"Exigences {query.get('name')} → {summary.get('tome')} ({mode}"
                 + (f", feuille {query['sheet']}" if query.get("sheet") else "") + ") : "
                 + f"{plural(summary.get('added', 0), 'ajoutée')}, {plural(summary.get('updated', 0), 'modifiée')}, "
                   f"{plural(summary.get('removed', 0), 'retirée')}, "
                   f"{plural(summary.get('total', 0), 'exigence')} dans le tome ; "
                   + plural(summary.get("rejected", 0), "ligne hors release ignorée", "lignes hors release ignorées")]
        if summary.get("rejected_numbers"):
            lines.append("numéros hors format ignorés : " + journal.text_of(summary["rejected_numbers"]))
        if summary.get("incomplete"):
            lines.append("lignes sans ID ou sans titre, ignorées : " + ", ".join(
                f"ligne {r['row']}" + (f" ({r['id']})" if r["id"] else "") for r in summary["incomplete"]))
        if summary.get("new_platforms"):
            lines.append("nouvelles plateformes : " + journal.text_of(summary["new_platforms"]))
        if summary.get("removed_files"):
            lines.append("fichiers précédents du tome supprimés : " + journal.text_of(summary["removed_files"]))
        if summary.get("removed_facts"):
            lines.append("faits techniques sans plus aucune exigence, supprimés : "
                         + journal.text_of(summary["removed_facts"]))
        if summary.get("kept_manual"):
            lines.append("exigences ajoutées à la main, absentes du fichier, gardées : "
                         + journal.text_of(summary["kept_manual"]))
        if summary.get("lost"):
            lines.append("corrections faites à la main remplacées par le fichier : " + journal.text_of(summary["lost"]))
        if diff:
            if diff.get("added"):
                lines.append("ajoutées : " + ", ".join(r["id"] for r in diff["added"]))
            for u in diff.get("updated", []):
                lines += [f"{u['id']} : {FIELD_NAMES.get(c['field'], c['field'])} : {journal.text_of(c['before'])} → "
                          f"{journal.text_of(c['after'])}" for c in u["changes"]]
            if diff.get("removed"):
                lines.append("retirées : " + ", ".join(r["id"] for r in diff["removed"]))
        journal.info("IMPORT", "\n".join(lines))

    @staticmethod
    def journal_load(kind, name, result, extra):
        """Trace d'un document importé (plan, STDHL, fiche Robot, résultats, justificatifs, faits techniques).
        Exigence : NXV_JOURNAL_REQ_001."""
        label = KIND_LABELS.get(kind, kind)
        parts = []
        if result.get("tome"):
            parts.append(f"tome {result['tome']}")
        if extra.get("platform"):
            parts.append(f"plateforme {extra['platform']}")
        if result.get("test") and kind == "robot":
            parts.append(f"test {result['test']}")
        for key, one, several in (("cases", "test case", "test cases"), ("rows", "ligne", "lignes"),
                                  ("ids", "exigence", "exigences"), ("ignored", "ignorée", "ignorées"),
                                  ("other_platform", "d'une autre plateforme", "d'une autre plateforme")):
            if isinstance(result.get(key), int):
                parts.append(plural(result[key], one, several))
        if extra.get("decisions"):
            parts.append(plural(len(extra["decisions"]), "décision", "décisions") + " sur les lignes à régler")
        if result.get("replaced"):
            parts.append("remplace " + journal.text_of(result["replaced"]))
        if result.get("removed_facts"):
            parts.append("faits techniques supprimés : " + journal.text_of(result["removed_facts"]))
        journal.info("IMPORT", f"{label} {name} importé" + (" : " + ", ".join(parts) if parts else ""))

    # noinspection PyPep8Naming
    @guarded
    def do_PUT(self):
        """Enregistre la configuration ou une ligne d'une table.
        Exigences : NXV_PROCESS_REQ_003, NXV_CONF_REQ_004, NXV_CONF_REQ_029, NXV_JOURNAL_REQ_001."""
        if self.base_closed():
            return
        if m := re.fullmatch(r"/api/tables/(\w+)/(-?\d+)", urlparse(self.path).path):
            # PUT /api/tables/<table>/<id> : une ligne modifiée dans la page Tables de la base.
            table, row_id = m[1], int(m[2])
            self.change_table(lambda values: sql.update_row(table, row_id, values), "modification", table, row_id)
            return
        if urlparse(self.path).path != "/api/config":
            self.send_text_error(HTTPStatus.NOT_FOUND, "adresse inconnue")
            return
        try:
            # Le contenu des STDHL dépend de ces réglages : quand ils changent, les fichiers enregistrés sont relus.
            # Les valeurs avant la mise à jour, pour savoir ensuite ce qui a changé.
            folders = {name: configuration.get(name) for name in FOLDER_VARIABLES}
            settings = ("requirement_regex", "fiche_regex", "headers_stdhl", "release",
                        "stdhl2_test_regex", "stdhl2_requirements_label", "stdhl2_test_case_regex",
                        "stdhl_skip_other_platform")
            # Le contenu des fiches Robot dépend de ces réglages, et de la plateforme de niveau système, qui se change
            # même après des imports, tant qu'aucun STDHL n'est importé (NXV_CONF_REQ_029).
            robot_settings = ("requirement_regex", "robot_test_name_regex", "robot_test_cases_section",
                              "robot_variables_section", "robot_documentation_keyword", "robot_requirements_tag",
                              "robot_requirements_param",
                              "robot_skip_unknown", "robot_skip_other_platform", "system_platform")
            tags = ("requirement_regex",) + TAG_VARIABLES
            # Le STDHL dans le processus ou non, et la plateforme de niveau système : les règles du STDHL appliquées
            # aux fiches changent, elles sont relues.
            process = ("process_stdhl", "system_platform")
            before = {name: configuration.get(name) for name in settings + tags + process + robot_settings}
            snapshot = {k: v for k, v in configuration.to_dict().items() if k not in COMPUTED_VALUES}
            result = configuration.update(json.loads(self.read_body() or b"{}"))
            lines = journal.changes(snapshot, {k: v for k, v in configuration.to_dict().items()
                                               if k not in COMPUTED_VALUES})
            if lines:
                journal.info("CONFIG", "configuration modifiée\n" + "\n".join(lines))
            # Seuls les documents dont les réglages de lecture ont changé sont relus.
            changed = {name for name, value in before.items() if configuration.get(name) != value}
            if changed & set(settings):
                stdhl.read_missing(database, configuration, again=True)
            if changed & set(robot_settings):
                robot.read_missing(database, configuration, again=True)
            if changed & set(tags + process) or changed & set(settings) and configuration.get("process_stdhl"):
                self.reread_fiches()
            # Un sous-dossier renommé garde ses fichiers.
            for name, old in folders.items():
                new = configuration.get(name)
                if new != old and (files_dir / old).is_dir() and not (files_dir / new).exists():
                    (files_dir / old).rename(files_dir / new)
            self.send_json(result)
        except ValueError as e:   # couvre aussi un JSON invalide
            self.send_text_error(HTTPStatus.BAD_REQUEST, error_text(e))

    # noinspection PyPep8Naming
    @guarded
    def do_DELETE(self):
        """Retire une ligne d'une table, un relevé des statistiques ou un fichier.
        Exigences : NXV_IMPORT_REQ_053, NXV_EVOL_REQ_008, NXV_BASE_REQ_001."""
        if self.base_closed():
            return
        if m := re.fullmatch(r"/api/tables/(\w+)/(-?\d+)", urlparse(self.path).path):
            # Une ligne de fichier est retirée comme depuis la page Gestion des fichiers : sa copie et son contenu
            # partent avec elle.
            if m[1] == "files":   # avec sa copie enregistrée
                if database.get(int(m[2])):
                    self.send_json(self.remove_file(int(m[2])))
                else:
                    self.send_text_error(HTTPStatus.NOT_FOUND, "fichier introuvable")
                return
            table, row_id = m[1], int(m[2])
            self.change_table(lambda values: sql.delete_row(table, row_id), "suppression", table, row_id)
            return
        if m := re.fullmatch(r"/api/releves/(\d+)", urlparse(self.path).path):
            # Un relevé de la page Évolution, avec ses tomes.
            try:
                day = releves.delete(int(m[1]))
            except ValueError as e:
                self.send_text_error(HTTPStatus.NOT_FOUND, error_text(e))
                return
            journal.info("STATISTIQUES", f"relevé des statistiques du {french_date(day)} supprimé")
            self.send_json({"ok": True})
            return
        file_id = self.file_id()
        if file_id is None or database.get(file_id) is None:
            self.send_text_error(HTTPStatus.NOT_FOUND, "fichier introuvable")
            return
        self.send_json(self.remove_file(file_id))


class Server(ThreadingHTTPServer):
    """Un fil par requête : une connexion de navigateur laissée ouverte ne doit pas bloquer les autres ; la base a
    son verrou."""
    request_queue_size = 64

    def handle_error(self, request, client_address):
        """Une erreur inattendue pendant une requête : gardée dans le journal avec sa trace, puis affichée.
        Exigence : NXV_GEN_REQ_015."""
        journal.unexpected(f"erreur inattendue pendant une requête de {client_address[0]}")
        super().handle_error(request, client_address)
    # Sous Windows, la réutilisation d'adresse laisserait deux serveurs partager un port, et écrire tour à tour dans la
    # même base.
    allow_reuse_address = sys.platform != "win32"


def main():
    """Lit les options, rouvre la dernière base ouverte (ou la base de --base, créée au besoin avec la release de
    --release), ou la laisse fermée (aucune, introuvable, à migrer ou refusée), et lance le serveur.
    Exigences : NXV_GEN_REQ_004, NXV_GEN_REQ_013, NXV_CONF_REQ_015, NXV_CONF_REQ_025, NXV_CONF_REQ_026,
    NXV_CONF_REQ_028, NXV_JOURNAL_REQ_005, NXV_LIVR_REQ_005."""
    global known_bases
    parser = argparse.ArgumentParser(description=HELP, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", type=Path,
                        help="Dossier d'une base (config.json, nexus-v.db), créée au besoin, pour les essais "
                             "(défaut : la dernière base ouverte, dans bases.json)")
    parser.add_argument("--release", help="Release d'une base neuve créée par --base (obligatoire dans ce cas)")
    parser.add_argument("--port", type=int, help="Port d'écoute (défaut : variable server_port de la configuration)")
    parser.add_argument("--sans-navigateur", dest="no_browser", action="store_true",
                        help="Ne pas ouvrir le navigateur au démarrage (défaut : variable open_browser)")
    args = parser.parse_args()

    # Le journal du programme, dans le dossier de NEXUS-V, est ouvert avant la base.
    journal.open_program_journal(APP_DIR)
    known_bases = BaseList(APP_DIR)
    if known_bases.error:
        journal.info("BASES", known_bases.error)
    try:
        open_base(args.base, create=True, release=args.release) if args.base else open_base(known_bases.last)
    except (ValueError, OSError, sqlite3.Error) as e:
        sys.exit(f"Base inutilisable : {error_text(e)}")
    # Base fermée : les réglages du démarrage sont lus sans ouvrir la base.
    settings = configuration if pending is None else ClosedBaseSettings(base_dir)

    # Le port donné en ligne de commande l'emporte sur la configuration.
    port = args.port or settings.get("server_port")
    # Usage local seulement : écoute sur l'interface de bouclage, pas sur le réseau.
    try:
        server = Server(("127.0.0.1", port), Handler)
    except OSError:
        if pending is None:
            journal.info("BASE", "fermeture : le serveur n'a pas pu démarrer")
        sys.exit(f"Le port {port} est déjà utilisé : un serveur NEXUS-V tourne sans doute déjà. Fermer sa fenêtre, "
                 "ou choisir un autre port avec --port.")
    url = f"http://localhost:{port}/"
    journal.info("SERVEUR", f"démarrage : programme {PROGRAM_VERSION}, port {port}, "
                            + (f"base {base_dir} ({state_text()})" if base_dir else "aucune base"))
    if pending is None:
        print(f"NEXUS-V — {configuration.get('slogan')}\n"
              f"Interface : {url}\nBase : {base_dir}\nFichiers importés : {files_dir}\nCtrl+C pour arrêter.",
              flush=True)
    else:
        what = {ouverture.MIGRATE: f"en version {pending['version']}, à migrer : ouvrir la page pour donner son accord",
                ouverture.NONE: "aucune : ouvrir la page pour en choisir, en ajouter ou en créer une",
                ouverture.MISSING: "introuvable : ouvrir la page pour en choisir, en ajouter ou en créer une"
                }.get(pending["action"], f"en version {pending['version']}, refusée : {pending['reason']}")
        where = f"{base_dir}, " if base_dir else ""
        print(f"NEXUS-V — {settings.get('slogan')}\nInterface : {url}\nBase : {where}{what}"
              f"\nCtrl+C pour arrêter.", flush=True)
    if settings.get("open_browser") and not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
        if pending is None:
            journal.info("BASE", "fermeture")
        journal.info("SERVEUR", f"arrêt : programme {PROGRAM_VERSION}")
        journal.close_all()


if __name__ == "__main__":
    main()
