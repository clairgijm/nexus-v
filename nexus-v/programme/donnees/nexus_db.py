#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Base SQL de NEXUS-V : un fichier SQLite, nexus-v.db, dans le dossier base de NEXUS-V.

Les lectures et les écritures vont directement dans ce fichier ; une transaction validée y est enregistrée. dump()
donne une sauvegarde de toute la base en SQL (un fichier .sql), à partir de laquelle elle peut être reconstruite.

Les tables (colonnes, clés, liens, index) et la version de la base sont définies dans nexus-v-schema.sql, livré avec
le code dans le dossier programme : une mise à jour du programme apporte son schéma, et la base est migrée à
l'ouverture.

Référentiels communs (gérés depuis la page Configuration, voir configuration.py) : tomes, plateformes, iadt, mocs,
avec leur couleur ; la release, une seule, est un réglage de config.json. Leur ordre est celui de leur id : une
nouvelle valeur vient en dernier. Les autres tables y renvoient par id : renommer une valeur la change partout sans
toucher à ces tables. Une valeur encore utilisée ne peut pas être retirée de la configuration. Le référentiel des
tests (fe_tests) est rempli par les STDHL et les fiches ; un test que plus rien ne cite est retiré (déclencheurs
SQL).

Liens (clés étrangères) : retirer un fichier retire ce qui en vient (exigences, lignes de plan, couverture des STDHL
et des fiches), par cascade. La table meta contient la version du schéma et le prochain numéro de fichier. Le module
sqlite3 fait partie de Python.

Exigences : NXV_CONC_REQ_004, NXV_CONC_REQ_014, NXV_CONC_REQ_015.
"""
import contextlib
import errno
import json
import os
import re
import sqlite3
import threading
from pathlib import Path
from typing import Any, Optional
from xml.etree import ElementTree

from metier.couleurs import DEFAULT_PALETTES, first_free

# Fichiers propres à NEXUS-V, dans un dossier de nom fixe, relatif au dossier de NEXUS-V : réglages, définition des
# tables, base. Il se trouve dans le dossier des fichiers importés, à côté de leurs sous-dossiers.
BASE_FOLDER = "fichiers-references/base"
# Dans le dossier d'une base : le dossier des fichiers importés quand general.storage_dir vaut « . » (NXV_CONC_REQ_009).
STORAGE_FOLDER = "fichiers-references"
CONFIG_NAME = "config.json"
SCHEMA_NAME = "nexus-v-schema.sql"
DATABASE_NAME = "nexus-v.db"


def read_schema(path):
    """(version de la base, noms des tables dans l'ordre du fichier, SQL qui les crée) d'après un fichier de schéma.
    La version est le commentaire « -- version : x » du fichier ; elle ne change que lorsqu'une migration est
    décidée. ValueError quand le fichier manque ou est invalide.
    Exigences : NXV_CONC_REQ_016, NXV_CONC_REQ_017, NXV_CONC_REQ_018, NXV_CONC_REQ_019, NXV_CONC_REQ_021,
    NXV_CONC_REQ_022, NXV_CONC_REQ_023."""
    try:
        sql = Path(path).read_text(encoding="utf-8")
    except OSError:
        raise ValueError(f"définition des tables introuvable : {path}") from None
    version = re.search(r"^--\s*version\s*:\s*(\S+)", sql, re.M)
    try:
        # Le schéma est essayé sur une base vide en mémoire : une erreur de syntaxe est signalée avant de toucher la
        # vraie base, et les noms des tables sortent dans l'ordre du fichier.
        check = sqlite3.connect(":memory:")
        check.executescript(sql)
        tables = tuple(r[0] for r in check.execute("SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY rowid"))
        check.close()
    except sqlite3.Error as e:
        raise ValueError(f"{path} : définition des tables invalide ({error_text(e)})") from None
    if version is None or not tables:
        raise ValueError(f"{path} : version ou tables absentes")
    return version[1], tables, sql


def natural_key(text):
    """Clé de tri qui met VS2 avant VS10.
    Exigence : NXV_GEN_REQ_008."""
    return [int(t) if t.isdigit() else t.casefold() for t in re.split(r"(\d+)", str(text))]


# Messages des bibliothèques (en anglais) et leur équivalent pour l'utilisateur.
# Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015.
SQLITE_CAUSES = (("locked", "base occupée par un autre programme : le fermer, puis recommencer"),
                 ("readonly", "base en lecture seule : vérifier les droits sur son dossier"),
                 ("full", "disque plein : libérer de la place, puis recommencer"),
                 ("malformed", "base abîmée : remettre une sauvegarde"),
                 ("not a database", "le fichier n'est pas une base SQLite : remettre une sauvegarde"),
                 ("unable to open", "base impossible à ouvrir : vérifier son dossier et ses droits"),
                 ("UNIQUE", "cette valeur existe déjà"),
                 ("NOT NULL", "une valeur obligatoire est vide"),
                 ("FOREIGN KEY", "valeur liée à une ligne qui n'existe pas, ou ligne encore utilisée ailleurs"),
                 ("CHECK", "valeur non permise"))
PYTHON_VALUE_ERROR = re.compile(r"invalid literal|could not convert|to unpack|time data|embedded null|out of range|"
                                r"must be |expected ")


def error_text(error) -> str:
    """La cause d'une erreur, en français et sans texte technique : un message de NEXUS-V (ValueError) tel quel, celui
    d'une bibliothèque remplacé par sa cause et l'action possible. La trace est écrite au journal par l'appelant.
    Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015."""
    if isinstance(error, json.JSONDecodeError):
        return f"JSON mal formé, ligne {error.lineno}, colonne {error.colno}"
    if isinstance(error, ElementTree.ParseError):
        line, column = getattr(error, "position", (0, 0))
        return f"XML mal formé, ligne {line}, colonne {column + 1}"
    if isinstance(error, re.error):
        return "syntaxe incorrecte" + (f" au caractère {error.pos + 1}" if error.pos is not None else "")
    if isinstance(error, UnicodeError):
        return "texte illisible : l'enregistrer en UTF-8"
    if isinstance(error, sqlite3.Error):
        return next((text for word, text in SQLITE_CAUSES if word in str(error)), "erreur de la base SQLite")
    if isinstance(error, PermissionError):
        return "accès refusé : fermer le fichier s'il est ouvert dans un autre programme, ou vérifier les droits"
    if isinstance(error, FileNotFoundError):
        name = Path(str(error.filename)).name if error.filename else ""
        return "fichier ou dossier introuvable" + (f" : {name}" if name else "")
    if isinstance(error, OSError):
        return ("disque plein : libérer de la place" if error.errno == errno.ENOSPC
                else "lecture ou écriture impossible sur le disque")
    if isinstance(error, MemoryError):
        return "mémoire insuffisante : fermer d'autres programmes"
    if isinstance(error, ValueError):
        return "valeur incorrecte" if PYTHON_VALUE_ERROR.search(str(error)) else str(error)
    if isinstance(error, (KeyError, TypeError, AttributeError)):
        return "données incomplètes ou incorrectes"
    return "erreur interne du programme"


# Première rangée d'onglets de la page Tables de la base : les fichiers et le contenu des documents, le long de la
# chaîne.
FIRST_TABLES = ("files", "requirements", "faits_techniques", "exi_ft", "justificatifs", "plan_exi", "stdhl_exi",
                "fe_tests", "fe_test_case",
                "stdhl_test_case", "fiches_essai")

# Nom du référentiel (comme dans la configuration) -> table, colonne clé, colonne libellé (None : une simple liste).
REFERENTIALS = {
    "tomes": ("list_tomes", "name", None),
    "platforms": ("list_plateformes", "name", None),
    "iadt": ("list_iadt", "code", "label"),
    "mocs": ("list_moc", "code", "description"),
}

# Lignes qui utilisent une valeur de référentiel : (libellé, SQL qui compte les utilisations de chaque valeur donnée par
# ?).
USES = {
    "tomes": [("exigence", "exigences", "SELECT COUNT(*) FROM requirements WHERE tome_id = (SELECT id FROM list_tomes WHERE name = ?)"),
              ("fichier", "fichiers", "SELECT COUNT(*) FROM files WHERE tome_id = (SELECT id FROM list_tomes WHERE name = ?)")],
    "platforms": [("exigence", "exigences", "SELECT COUNT(*) FROM requirements WHERE delegation_id = "
                   "(SELECT id FROM list_plateformes WHERE name = ?)"),
                  ("fichier de fiches", "fichiers de fiches", "SELECT COUNT(*) FROM files WHERE platform_id = "
                   "(SELECT id FROM list_plateformes WHERE name = ?)")],
    "iadt": [("exigence", "exigences", "SELECT COUNT(*) FROM requirements WHERE iadt_id = "
              "(SELECT id FROM list_iadt WHERE code = ?)")],
    "mocs": [("exigence", "exigences", "SELECT COUNT(*) FROM requirements WHERE moc_id = "
              "(SELECT id FROM list_moc WHERE code = ?)")],
}


def value_id(db, table, key, value):
    """Id d'une valeur d'un référentiel, dans une transaction. Une valeur qu'il n'a pas est ajoutée (ligne de
    commande seulement : la page fait régler chaque valeur à l'import)."""
    row = db.execute(f"SELECT id FROM {table} WHERE {key} = ?", (value,)).fetchone()
    return row[0] if row else db.execute(f"INSERT INTO {table} ({key}) VALUES (?)", (value,)).lastrowid


def test_id(db, name):
    """Id d'un test du référentiel fe_tests (dans une transaction), ajouté s'il est nouveau."""
    db.execute("INSERT OR IGNORE INTO fe_tests (name) VALUES (?)", (name,))
    return db.execute("SELECT id FROM fe_tests WHERE name = ?", (name,)).fetchone()[0]


# Réglages retirés de config.json au fil des versions, dans n'importe quelle partie du fichier : le tome deviné d'après
# le nom d'un fichier d'exigences, les fiches Excel des autres plateformes (partie « traceability »), l'option des
# exigences inconnues, le séparateur de plusieurs plateformes dans la cellule Délégation d'un plan,
# stdhl2_skip_unknown (nom provisoire, jamais déployé, de stdhl_skip_unknown) et la balise des exigences du format
# « balises » des fichiers de résultats (requirement_tag, remplacée en 1.3 par la propriété requirement_property), les
# premiers noms des options d'affichage des qualifiées et hors scope (coverage_show_*, remplacés par show_qualified et
# show_out_of_scope, valables pour tous les affichages) et le tome du graphique des résultats de la page Évolution
# (results_tome, jamais déployé). Configuration les retire aussi à la lecture.
# Exigence : NXV_INSTALL_REQ_023.
OBSOLETE_SETTINGS = ("requirements_tome_regex", "traceability", "traceability_folder", "skip_unknown_req",
                     "delegation_separator_regex", "stdhl2_skip_unknown", "requirement_tag",
                     "coverage_show_qualified", "coverage_show_out_of_scope", "results_tome",
                     "evolution_results_tome", "qualified_color", "out_of_scope_color")


def clean_config(folder):
    """Retire du config.json du dossier de la base les réglages obsolètes (OBSOLETE_SETTINGS) ; rien n'est écrit quand
    il n'en a pas. Les réglages nouveaux n'ont pas besoin d'y être ajoutés : Configuration écrit leur valeur par défaut.
    Appelé à la création d'une base neuve à côté d'un ancien config.json.
    Exigence : NXV_INSTALL_REQ_023."""
    path = Path(folder) / CONFIG_NAME
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return
    changed = False
    for part in [data] + [v for v in data.values() if isinstance(v, dict)]:
        for name in OBSOLETE_SETTINGS:
            changed = part.pop(name, None) is not None or changed
    if changed:
        # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)


# Version de la base attendue par ce programme, à changer avec chaque nouvelle version ; c'est aussi celle de son
# nexus-v-schema.sql (SCHEMA_PATH, dans le dossier programme, livré avec le code). NexusDatabase refuse une base d'une
# autre version : le serveur migre une base plus ancienne à son ouverture, avec l'accord de l'utilisateur, après l'avoir
# sauvegardée et l'avoir essayée sur une copie (ouverture.py, migrations dans migrations.py).
SCHEMA_VERSION = "1.8"
# Version du programme : celle de la base, suivie d'un indice de révision. L'indice augmente de 1 à chaque livraison qui
# garde la même version de base (1.6.0, puis 1.6.1), et revient à 0 quand la version de la base change. Le constructeur
# et l'installeur lisent ces deux lignes sans exécuter le programme. Exigence : NXV_LIVR_REQ_005.
REVISION = 0
PROGRAM_VERSION = f"{SCHEMA_VERSION}.{REVISION}"
SCHEMA_PATH = Path(__file__).resolve().parent / SCHEMA_NAME


def version_key(version):
    """Clé de tri d'un numéro de version (« 1.4 » < « 1.10 »)."""
    return tuple(int(n) if n.isdigit() else 0 for n in str(version).split("."))


class NexusDatabase:
    """Base SQLite de NEXUS-V. Chaque module de documents (file_database, requirements_db, plans_db, stdhl_db,
    fiches_db) et la configuration travaillent dessus.
    Exigences : NXV_CONC_REQ_015, NXV_CONC_REQ_025."""

    def __init__(self, path):
        """path : le fichier de la base (nexus-v.db), créé s'il manque ; ses tables sont définies par le
        nexus-v-schema.sql du programme (SCHEMA_PATH). ValueError quand le schéma manque ou n'est pas de la version
        du programme (SCHEMA_VERSION), ou que la base est d'une autre version (sans y toucher : NEXUS-V la migre à
        son ouverture, ouverture.py).
        Exigences : NXV_CONC_REQ_017, NXV_CONC_REQ_023."""
        self.path = Path(path)
        self.release = ""   # la release de la base, fixée par Configuration (general.release)
        self.palette = DEFAULT_PALETTES["normal"]   # palette des référentiels, fixée par Configuration
        self.use_facts = True   # faits techniques utilisés, fixé par Configuration (general.use_faits)
        self.version, self.tables, schema = read_schema(SCHEMA_PATH)
        if self.version != SCHEMA_VERSION:   # avant de toucher la base
            raise ValueError(f"{SCHEMA_PATH} est en version {self.version}, ce programme attend la version "
                             f"{SCHEMA_VERSION} : réinstaller le programme")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self._depth = 0           # imbrication de transaction() : seule la plus extérieure valide
        self._on_commit = []      # ce qu'il reste à faire sur les fichiers quand la transaction est validée
        self._on_rollback = []    # ... ou quand elle est annulée
        # Une connexion partagée par les fils du serveur, protégée par le verrou.
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        with self.lock:
            self.db.execute("PRAGMA foreign_keys = ON")
            # Journal d'écriture anticipée (WAL) : les écritures et les petites requêtes sont bien plus rapides. Il faut
            # un disque local ; après une coupure de courant, les dernières transactions peuvent être perdues, le
            # fichier reste valide. Les fichiers -wal et -shm existent tant que la base est ouverte.
            self.db.execute("PRAGMA journal_mode = WAL")
            self.db.execute("PRAGMA synchronous = NORMAL")
            # Une base d'une autre version est refusée avant d'y toucher : NEXUS-V la migre à son ouverture.
            stored = self.db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'meta'").fetchone()
            version = self.db.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone() if stored else None
            version = version[0] if version else None
            if version not in (None, self.version):
                self.db.close()
                newer = version_key(version) > version_key(self.version)
                raise ValueError(f"{self.path} : base en version {version}, ce programme attend la version "
                                 f"{self.version} ; " + ("installer un programme plus récent" if newer else
                                                         "l'ouvrir par la page de NEXUS-V pour la migrer"))
            if version is None:   # une base neuve, peut-être à côté d'un ancien config.json
                clean_config(self.path.parent)
            # CREATE TABLE IF NOT EXISTS : une nouvelle base reçoit ses tables, une base de la version du programme
            # est laissée telle quelle.
            self.db.executescript(schema)
            self.created = version is None   # une nouvelle base : Configuration y écrit les référentiels par défaut
            with self.db:
                self.set_meta("schema_version", self.version)

    def checkpoint(self):
        """Fait tout passer dans le fichier principal, pour qu'il puisse être copié seul."""
        with self.lock:
            self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")

    def dump(self):
        """Sauvegarde de toute la base, en instructions SQL.
        Exigence : NXV_BASE_REQ_003."""
        with self.lock:
            return "\n".join(self.db.iterdump()) + "\n"

    def close(self):
        """Ferme le fichier de la base."""
        with self.lock:
            self.db.close()

    @contextlib.contextmanager
    def transaction(self):
        """Verrou + transaction : tout ce qui est dedans est écrit, ou rien (exception).
        Exigence : NXV_CONC_REQ_013."""
        with self.lock:
            # Les transactions peuvent être imbriquées (une méthode qui en appelle une autre) : seule la plus extérieure
            # valide, ou annule tout sur une exception. Le verrou est réentrant (RLock) pour la même raison.
            outer = self._depth == 0
            self._depth += 1
            done = False
            try:
                if outer:
                    with self.db:
                        yield self.db
                    done = True
                else:
                    yield self.db
            # Une contrainte non respectée (valeur unique, lien vers une ligne absente) devient un message pour la page.
            except sqlite3.IntegrityError as e:
                raise ValueError(f"base SQL : contrainte non respectée, {error_text(e)}") from None
            finally:
                self._depth -= 1
                if outer:
                    actions = self._on_commit if done else self._on_rollback
                    self._on_commit, self._on_rollback = [], []
                    for action in actions:
                        action()

    def on_commit(self, action):
        """Appelle `action` quand la transaction en cours est validée (jamais si elle est annulée) ; tout de suite
        hors d'une transaction. Pour ce qu'une transaction ne sait pas annuler : effacer un fichier du disque.
        Exigences : NXV_CONC_REQ_013, NXV_IMPORT_REQ_060."""
        with self.lock:
            if self._depth:
                self._on_commit.append(action)
            else:
                action()

    def on_rollback(self, action):
        """Appelle `action` si la transaction en cours est annulée : effacer un fichier qu'elle a écrit.
        Exigence : NXV_IMPORT_REQ_062."""
        with self.lock:
            if self._depth:
                self._on_rollback.append(action)

    def query(self, sql, params=()) -> list[dict[str, Any]]:
        """Lignes d'un SELECT, sous forme de dicts."""
        with self.lock:
            return [dict(r) for r in self.db.execute(sql, params)]

    def scalar(self, sql, params=()) -> Any:
        """Première valeur de la première ligne d'une requête, ou None."""
        with self.lock:
            row = self.db.execute(sql, params).fetchone()
            return row[0] if row else None

    # ------------------------------------------------------------------ #
    # meta
    # ------------------------------------------------------------------ #

    def rename_test(self, old, new):
        """Renomme un test du référentiel fe_tests : chaque STDHL et chaque fiche qui le cite montre le nouveau nom.
        Refusé (ValueError) pour un nom vide, un test inconnu ou un nom déjà pris par un autre test. Les documents ne
        sont pas changés : relus, ils redonnent le nom qu'ils contiennent.
        Sans exigence depuis la 1.8.0 : le nom du test n'est pas modifiable (NXV_GEN_REQ_037)."""
        old, new = str(old or "").strip(), str(new or "").strip()
        if not new:
            raise ValueError("nom de test vide")
        with self.transaction() as db:
            row = db.execute("SELECT id FROM fe_tests WHERE name = ?", (old,)).fetchone()
            if row is None:
                raise ValueError(f"test inconnu : « {old} »")
            if new == old:
                return new
            if db.execute("SELECT 1 FROM fe_tests WHERE name = ?", (new,)).fetchone():
                raise ValueError(f"le test « {new} » existe déjà : un nom de test est unique")
            db.execute("UPDATE fe_tests SET name = ? WHERE id = ?", (new, row[0]))
        return new

    def meta(self, key, default=None):
        """Réglage interne de la table meta, ou `default`."""
        value = self.scalar("SELECT value FROM meta WHERE key = ?", (key,))
        return default if value is None else value

    def set_meta(self, key, value, db=None):
        """Écrit un réglage interne, dans la transaction `db` quand elle est donnée."""
        (db or self.db).execute("INSERT INTO meta (key, value) VALUES (?, ?) "
                                "ON CONFLICT (key) DO UPDATE SET value = excluded.value", (key, str(value)))

    # ------------------------------------------------------------------ #
    # Référentiels
    # ------------------------------------------------------------------ #

    @staticmethod
    def _table(kind):
        """(table, colonne clé, colonne libellé) d'un référentiel. KeyError s'il est inconnu."""
        if kind not in REFERENTIALS:
            raise KeyError(kind)
        return REFERENTIALS[kind]

    def get(self, kind) -> Any:
        """Contenu d'un référentiel sous la forme de la configuration : une liste de noms (tomes et plateformes, par
        ordre alphabétique, fct2 avant fct10), ou un dict code -> libellé (dans l'ordre de la configuration).
        Exigence : NXV_GEN_REQ_008."""
        table, key, label = self._table(kind)
        if label is None:
            return sorted((r[key] for r in self.query(f"SELECT {key} FROM {table} ORDER BY id")), key=natural_key)
        return {r[key]: r[label] for r in self.query(f"SELECT {key}, {label} FROM {table} ORDER BY id")}

    def set_many(self, values):
        """Remplace le contenu de plusieurs référentiels en une transaction : {type: liste ou dict}.

        Les valeurs doivent déjà être validées (voir Configuration._check) : noms uniques, codes en majuscules. Une
        valeur encore utilisée (tome avec des exigences ou des fichiers, plateforme ou code d'une ligne de plan) ne
        peut pas être retirée.
        """
        with self.lock:
            # Chaque référentiel est vérifié avant toute écriture : un refus laisse la base inchangée.
            for kind, value in values.items():
                self._check_removal(kind, value)
            with self.transaction() as db:
                for kind, value in values.items():
                    table, key, label = self._table(kind)
                    # Les valeurs retirées de la liste sont supprimées (celles encore utilisées ont été refusées plus
                    # haut) ; les autres sont insérées, ou leur libellé mis à jour : une valeur existante garde son id,
                    # les lignes qui l'utilisent ne sont donc pas touchées.
                    items = [(name, "") for name in value] if label is None else list(value.items())
                    kept = [name for name, _ in items]
                    others = f"WHERE {key} NOT IN ({','.join('?' * len(kept))})"
                    db.execute(f"DELETE FROM {table} {others}", kept)   # valeurs utilisées : refusées avant
                    changes = [f"{label} = excluded.{label}"] if label else []
                    action = f"DO UPDATE SET {', '.join(changes)}" if changes else "DO NOTHING"
                    for name, text in items:
                        columns, values = ((key, label), (name, text)) if label else ((key,), (name,))
                        db.execute(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join('?' * len(values))}) "
                                   f"ON CONFLICT ({key}) {action}", values)

    def _check_removal(self, kind, value):
        """ValueError qui nomme les valeurs qui seraient retirées alors qu'elles sont encore utilisées.
        Exigence : NXV_CONC_REQ_020."""
        if kind not in USES:
            return
        kept = {str(v).casefold() for v in value}
        removed = [v for v in self.get(kind) if v.casefold() not in kept]
        problems = []
        # Pour chaque valeur retirée : combien de lignes l'utilisent encore, par type d'utilisation (voir USES).
        for name in removed:
            uses = [f"{n} {several if n > 1 else one}" for one, several, sql in USES[kind] if (n := self.scalar(sql, (name,)))]
            if uses:
                problems.append(f"« {name} » ({', '.join(uses)})")
        if problems:
            # Nom (singulier, pluriel) et accord de chaque référentiel.
            noun, nouns, feminine = {"tomes": ("tome", "tomes", False), "platforms": ("plateforme", "plateformes", True),
                                     "iadt": ("code IADT", "codes IADT", False), "mocs": ("code MOC", "codes MOC", False)}[kind]
            many = len(problems) > 1
            used = "utilisé" + ("e" if feminine else "") + ("s" if many else "")
            raise ValueError(f"{nouns if many else noun} encore {used}, suppression impossible : {', '.join(problems)}")

    def colors(self, kind):
        """{nom ou code: couleur} des valeurs d'un référentiel (plateformes, tomes, iadt, mocs) ; une valeur sans
        couleur reçoit la première couleur libre de la palette du jeu normal (gardée dans la base).
        Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_009, NXV_CONF_REQ_023."""
        table, key, _ = self._table(kind)
        with self.lock:
            rows = self.query(f"SELECT id, {key} AS name, color FROM {table} ORDER BY id")
            taken = [r["color"] for r in rows if r["color"]]
            # Une valeur sans couleur (ajoutée par la ligne de commande ou un import) en reçoit une maintenant, gardée
            # dans la base pour qu'elle soit partout la même.
            missing = [r for r in rows if not r["color"]]
            if missing:
                with self.transaction() as db:
                    for r in missing:
                        r["color"] = first_free(self.palette, taken)
                        taken.append(r["color"])
                        db.execute(f"UPDATE {table} SET color = ? WHERE id = ?", (r["color"], r["id"]))
            return {r["name"]: r["color"] for r in rows}

    def tome_descriptions(self):
        """{tome: description} des tomes (ce que chacun contient, donné par l'utilisateur).
        Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_007."""
        return {r["name"]: r["description"] for r in self.query("SELECT name, description FROM list_tomes ORDER BY id")}

    def platform_labels(self):
        """{plateforme: libellé} des plateformes (donné par l'utilisateur, vide par défaut).
        Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_007."""
        return {r["name"]: r["label"] for r in self.query("SELECT name, label FROM list_plateformes ORDER BY id")}

    def set_platform_labels(self, labels):
        """Libellés des plateformes : {nom: texte}.
        Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_007."""
        with self.transaction() as db:
            for name, text in labels.items():
                db.execute("UPDATE list_plateformes SET label = ? WHERE name = ?", (str(text).strip(), name))

    def set_tome_descriptions(self, descriptions):
        """Descriptions des tomes : {nom: texte}.
        Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_007."""
        with self.transaction() as db:
            for name, text in descriptions.items():
                db.execute("UPDATE list_tomes SET description = ? WHERE name = ?", (str(text).strip(), name))

    def set_colors(self, colors):
        """Couleurs des valeurs des référentiels : {type: {nom ou code: "#rrggbb"}}.
        Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_009."""
        with self.transaction() as db:
            for kind, values in colors.items():
                table, key, _ = self._table(kind)
                for name, color in values.items():
                    db.execute(f"UPDATE {table} SET color = ? WHERE {key} = ?", (color, name))

    def set(self, kind, value):
        """Remplace le contenu d'un référentiel (voir set_many)."""
        self.set_many({kind: value})

    # ------------------------------------------------------------------ #
    # Accès direct aux tables (page Tables de la base)
    # ------------------------------------------------------------------ #

    def _columns(self, table):
        """Colonnes d'une table : [{name, type, required, key, listed}]. listed : la colonne prend ses valeurs dans une
        autre table (clé étrangère) ou dans une liste fixe (CHECK ... IN) ; la page Tables de la base la filtre par
        valeurs, les autres par une recherche. KeyError pour une table inconnue.
        Exigences : NXV_BASE_REQ_001, NXV_GEN_REQ_033."""
        if table not in self.tables:
            raise KeyError(table)
        linked = {f["from"] for f in self.query(f"PRAGMA foreign_key_list({table})")}
        sql = self.query("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = ?", (table,))[0]["sql"]
        linked |= set(re.findall(r"CHECK\s*\(\s*(\w+)\s+IN\s*\(", sql, re.I))
        return [{"name": c["name"], "type": c["type"].upper(), "required": bool(c["notnull"]), "key": bool(c["pk"]),
                 "listed": c["name"] in linked}
                for c in self.query(f"PRAGMA table_info({table})")]

    def table_list(self):
        """Les tables avec leur nombre de lignes et leur groupe, les rangées d'onglets de la page Tables de la base :
        1 les fichiers et le contenu des documents (FIRST_TABLES, dans cet ordre), 2 les autres : meta d'abord, puis
        les listes de la configuration (list_*) et toute autre table, dans l'ordre du fichier de schéma.
        Exigence : NXV_BASE_REQ_001."""
        # Deux rangées d'onglets : le contenu le long de la chaîne d'abord, puis meta et les référentiels.
        group = lambda t: 1 if t in FIRST_TABLES else 2
        order = [t for t in FIRST_TABLES if t in self.tables] + sorted(
            (t for t in self.tables if t not in FIRST_TABLES),
            key=lambda t: (t != "meta", not t.startswith("list_"), self.tables.index(t)))
        return [{"name": t, "rows": self.row_count(t), "group": group(t)} for t in order]

    def schema(self):
        """Le schéma des tables pour le dessin de la page : {"tables": [{name, level, columns: [{name, type, key,
        required, ref: {table, column, cascade} ou None}]}]}, dans l'ordre du dessin.

        level : la colonne du dessin. Une table sans lien est au niveau 0, une autre juste à droite des tables qu'elle
        cite. Dans chaque niveau, les tables suivent la position moyenne des tables qu'elles citent, pour limiter les
        croisements des liens ; les tables sans lien ni citation (meta) viennent en dernier.
        Exigence : NXV_BASE_REQ_002."""
        tables = {}
        for t in self.tables:
            refs = {f["from"]: {"table": f["table"], "column": f["to"] or "id", "cascade": f["on_delete"] == "CASCADE"}
                    for f in self.query(f"PRAGMA foreign_key_list({t})")}
            tables[t] = [{"name": c["name"], "type": c["type"].upper(), "key": bool(c["pk"]),
                          "required": bool(c["notnull"]), "ref": refs.get(c["name"])}
                         for c in self.query(f"PRAGMA table_info({t})")]
        cited = lambda name: [c["ref"]["table"] for c in tables[name] if c["ref"] and c["ref"]["table"] in tables]
        level: dict[str, int] = {}

        def level_of(name, seen=()) -> int:
            if name not in level:
                parents = [p for p in cited(name) if p != name and p not in seen]
                level[name] = 1 + max((level_of(p, seen + (name,)) for p in parents), default=-1)
            return level[name]

        for t in tables:
            level_of(t)
        used = {p for t in tables for p in cited(t)}
        position, ordered = {}, []
        for lvl in range(max(level.values(), default=0) + 1):
            names = [t for t in self.tables if level[t] == lvl]
            mean = lambda name: (sum(position[p] for p in cited(name)) / len(cited(name))) if cited(name) else 0
            # Niveau 0 : les tables citées d'abord, dans l'ordre du schéma ; ensuite, la moyenne des tables citées.
            names.sort(key=lambda name: (not cited(name) and name not in used,
                                         mean(name) if lvl else self.tables.index(name)))
            for k, t in enumerate(names):
                position[t] = k
                ordered.append({"name": t, "level": lvl, "columns": tables[t]})
        return {"tables": ordered}

    def table(self, table):
        """Contenu d'une table : {name, columns, rows: [{rowid, values: {colonne: valeur}}]}.
        Exigence : NXV_BASE_REQ_001."""
        columns: list[dict[str, Any]] = self._columns(table)
        # rowid repère une ligne même dans une table dont la clé n'est pas un nombre (meta).
        rows = self.query(f"SELECT rowid AS rowid_, * FROM {table} ORDER BY rowid")
        return {"name": table, "columns": columns,
                "rows": [{"rowid": r["rowid_"], "values": {c["name"]: r[c["name"]] for c in columns}} for r in rows]}

    def _cell_values(self, table, values):
        """Valeurs saisies pour une ligne, converties : un nombre entier pour une colonne INTEGER, NULL pour une
        valeur facultative vide.
        Exigence : NXV_BASE_REQ_001."""
        columns = {c["name"]: c for c in self._columns(table)}
        clean = {}
        for name, value in values.items():
            if name not in columns:
                raise ValueError(f"colonne inconnue : {name}")
            text = "" if value is None else str(value)
            # La page envoie chaque valeur en texte : une colonne INTEGER prend un nombre entier, une valeur facultative
            # vide devient NULL.
            if columns[name]["type"] == "INTEGER":
                try:
                    clean[name] = int(text) if text.strip() else None
                except ValueError:
                    raise ValueError(f"{name} : nombre entier attendu") from None
            else:
                clean[name] = None if not text and not columns[name]["required"] else text
        return clean

    def row_count(self, table) -> int:
        """Le nombre de lignes d'une table ; KeyError pour une table inconnue.
        Exigences : NXV_BASE_REQ_001, NXV_CONC_REQ_014."""
        if table not in self.tables:
            raise KeyError(table)
        return self.scalar(f"SELECT COUNT(*) FROM {table}")

    def get_row(self, table, rowid) -> Optional[dict[str, Any]]:
        """Une ligne d'une table, par son rowid : {colonne: valeur}, ou None quand elle n'existe pas ; KeyError pour une
        table inconnue.
        Exigences : NXV_BASE_REQ_001, NXV_BASE_REQ_005, NXV_CONC_REQ_014."""
        if table not in self.tables:
            raise KeyError(table)
        found = self.query(f"SELECT * FROM {table} WHERE rowid = ?", (rowid,))
        return found[0] if found else None

    def insert_row(self, table, values):
        """Ajoute une ligne ; les colonnes laissées vides prennent leur valeur par défaut.
        Exigence : NXV_BASE_REQ_001."""
        if table == "files":
            raise ValueError("un fichier s'importe depuis la page Accueil : il faut aussi sa copie stockée")
        clean = {k: v for k, v in self._cell_values(table, values).items() if v not in (None, "")}
        if not clean:
            raise ValueError("ligne vide")
        with self.transaction() as db:
            db.execute(f"INSERT INTO {table} ({', '.join(clean)}) VALUES ({', '.join('?' * len(clean))})", list(clean.values()))

    def update_row(self, table, rowid, values):
        """Change des valeurs d'une ligne. Les liens entre tables restent vérifiés par la base.
        Exigence : NXV_BASE_REQ_001."""
        clean = self._cell_values(table, values)
        if clean:
            with self.transaction() as db:
                db.execute(f"UPDATE {table} SET {', '.join(f'{k} = ?' for k in clean)} WHERE rowid = ?",
                           [*clean.values(), rowid])

    def delete_row(self, table, rowid):
        """Retire une ligne (et ce qui en dépend par cascade) ; refusé quand d'autres lignes l'utilisent encore.
        Exigence : NXV_BASE_REQ_001."""
        self._columns(table)
        with self.transaction() as db:
            db.execute(f"DELETE FROM {table} WHERE rowid = ?", (rowid,))

    def stdhl_count(self) -> int:
        """Le nombre de STDHL importés : tant qu'il y en a, la plateforme de niveau système ne change pas.
        Exigence : NXV_CONF_REQ_029."""
        return self.scalar("SELECT COUNT(*) FROM files WHERE source = 'stdhl'")

    def requirement_platforms(self):
        """Les plateformes auxquelles les exigences (non supprimées) sont déléguées, dans l'ordre du référentiel.
        Exigence : NXV_CONF_REQ_006."""
        return [r["name"] for r in self.query(
            "SELECT DISTINCT p.id, p.name FROM requirements q JOIN list_plateformes p ON p.id = q.delegation_id "
            "WHERE q.deleted = 0 ORDER BY p.id")]

    def file_releases(self):
        """Release de chaque fichier : {numéro de fichier: [la release de la base]} — une release pour toute la base
        (configuration general.release, gardée dans self.release par Configuration).
        Exigence : NXV_GEN_REQ_006."""
        if not self.release:
            return {}
        return {r["id"]: [self.release] for r in self.query("SELECT id FROM files")}

    def tome_id(self, name):
        """Id d'un tome, d'après son nom ; None s'il est inconnu."""
        return self.scalar("SELECT id FROM list_tomes WHERE name = ?", (name,))

    def rename(self, renames):
        """Renomme des valeurs des référentiels : {type: {ancien nom: nouveau nom}}. Une seule mise à jour du
        référentiel : ce qui y renvoie par id suit."""
        with self.lock:
            for kind, names in renames.items():
                table, key, _ = self._table(kind)
                for old, new in names.items():
                    # Chaque renommage est vérifié d'abord (ancienne valeur connue, nouvelle valeur libre), puis tous
                    # sont appliqués en une transaction.
                    current = self.scalar(f"SELECT id FROM {table} WHERE {key} = ?", (old,))
                    if current is None:
                        raise ValueError(f"valeur inconnue dans {kind} : « {old} »")
                    if self.scalar(f"SELECT id FROM {table} WHERE {key} = ?", (new,)) not in (None, current):
                        raise ValueError(f"« {new} » existe déjà dans {kind}")
            with self.transaction() as db:
                for kind, names in renames.items():
                    table, key, _ = self._table(kind)
                    for old, new in names.items():
                        db.execute(f"UPDATE {table} SET {key} = ? WHERE {key} = ?", (new, old))

    def ensure(self, kind, names, db=None):
        """Ajoute à un référentiel en liste (tomes) les noms qu'il n'a pas encore, à la fin."""
        table, key, label = self._table(kind)
        db = db or self.db
        for name in names:
            if name and not db.execute(f"SELECT 1 FROM {table} WHERE {key} = ?", (name,)).fetchone():
                db.execute(f"INSERT INTO {table} ({key}) VALUES (?)", (name,))
