#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Base SQL de NEXUS-V : un fichier SQLite, nexus-v.db, dans le dossier base de NEXUS-V.

Les lectures et les écritures vont directement dans ce fichier ; une transaction validée y est enregistrée. dump()
donne une sauvegarde de toute la base en SQL (un fichier .sql), à partir de laquelle elle peut être reconstruite.

Les tables (colonnes, clés, liens, index) et la version de la base sont définies dans nexus-v-schema.sql, à côté de
la base et de config.json.

Référentiels communs (gérés depuis la page Configuration, voir configuration.py) : tomes, plateformes, iadt, mocs,
avec leur couleur ; la release, une seule, est un réglage de config.json. Leur ordre est celui de leur id : une
nouvelle valeur vient en dernier. Les autres tables y renvoient par id : renommer une valeur la change partout sans
toucher à ces tables. Une valeur encore utilisée ne peut pas être retirée de la configuration. Le référentiel des
tests (fe_tests) est rempli par les STDHL et les fiches ; un test que plus rien ne cite est retiré (déclencheurs
SQL).

Liens (clés étrangères) : retirer un fichier retire ce qui en vient (exigences, lignes de plan, couverture des STDHL
et des fiches), par cascade. La table meta contient la version du schéma et le prochain numéro de fichier. Le module
sqlite3 fait partie de Python.
"""
import colorsys
import contextlib
import json
import os
import random
import re
import sqlite3
import threading
from pathlib import Path
from typing import Any

# Fichiers propres à NEXUS-V, dans un dossier de nom fixe, relatif au dossier de NEXUS-V : réglages, définition des
# tables, base. Il se trouve dans le dossier des fichiers importés, à côté de leurs sous-dossiers.
BASE_FOLDER = "fichiers-references/base"
CONFIG_NAME = "config.json"
SCHEMA_NAME = "nexus-v-schema.sql"
DATABASE_NAME = "nexus-v.db"


def read_schema(path):
    """(version de la base, noms des tables dans l'ordre du fichier, SQL qui les crée) d'après un fichier de schéma.
    La version est le commentaire « -- version : x » du fichier ; elle ne change que lorsqu'une migration est
    décidée. ValueError quand le fichier manque ou est invalide."""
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
        raise ValueError(f"{path} : définition des tables invalide ({e})") from None
    if version is None or not tables:
        raise ValueError(f"{path} : version ou tables absentes")
    return version[1], tables, sql


# Teintes (degrés) des couleurs réservées, jamais données à une plateforme : rouge (non couvert), vert (couvert) ; les
# gris sont évités par une saturation d'au moins 55 %.
RESERVED_HUES = ((0, 25), (330, 360), (62, 175))




def random_platform_color(taken=()):
    """Une couleur tirée au hasard pour une plateforme : saturée, de luminosité moyenne, hors des teintes rouge et
    verte, et aussi loin que possible des couleurs déjà prises."""
    # Teinte (0-360°) d'une couleur #rrggbb, et distance entre deux teintes sur le cercle chromatique.
    def hue_of(color) -> float:
        r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
        return colorsys.rgb_to_hls(r, g, b)[0] * 360

    def gap(h1, h2) -> float:
        return min(abs(h1 - h2), 360 - abs(h1 - h2))

    used = [hue_of(c) for c in taken if re.fullmatch(r"#[0-9a-fA-F]{6}", c or "")]
    best, best_gap = 0.0, -1.0
    for _ in range(40):   # la plus éloignée de 40 tirages des teintes déjà utilisées
        hue = random.uniform(0, 360)
        if any(low <= hue < high for low, high in RESERVED_HUES):
            continue
        distance = min((gap(hue, h) for h in used), default=360)
        if distance > best_gap:
            best, best_gap = hue, distance
    # Luminosité moyenne et forte saturation : jamais un gris, lisible sur la page claire et la page sombre.
    rgb = colorsys.hls_to_rgb(best / 360, random.uniform(0.40, 0.55), random.uniform(0.55, 0.80))
    return "#" + "".join(f"{round(v * 255):02x}" for v in rgb)


# Première rangée d'onglets de la page Tables de la base : les fichiers et le contenu des documents, le long de la
# chaîne.
FIRST_TABLES = ("files", "requirements", "faits_techniques", "exi_ft", "plan_exi", "stdhl_exi", "fe_tests", "fe_test_case",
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
# « balises » des fiches d'essai (requirement_tag, remplacée en 1.3 par la propriété requirement_property), les
# premiers noms des options d'affichage des qualifiées et hors scope (coverage_show_*, remplacés par show_qualified et
# show_out_of_scope, valables pour tous les affichages) et le tome du graphique des résultats de la page Évolution
# (results_tome, jamais déployé). Configuration les retire aussi à la lecture.
OBSOLETE_SETTINGS = ("requirements_tome_regex", "traceability", "traceability_folder", "skip_unknown_req",
                     "delegation_separator_regex", "stdhl2_skip_unknown", "requirement_tag",
                     "coverage_show_qualified", "coverage_show_out_of_scope", "results_tome",
                     "evolution_results_tome")


def clean_config(folder):
    """Retire du config.json du dossier de la base les réglages obsolètes (OBSOLETE_SETTINGS) ; rien n'est écrit quand
    il n'en a pas. Les réglages nouveaux n'ont pas besoin d'y être ajoutés : Configuration écrit leur valeur par défaut.
    Appelé par la migration, et à la création d'une base neuve à côté d'un ancien config.json."""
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


# Réglages écrits dans config.json par la migration 1.2 -> 1.3, partie par partie, avec leur valeur à la migration.
# « stdhl » : les exigences inconnues ou déléguées à une autre plateforme refusent encore le STDHL (décochés : une base
# migrée garde le comportement d'avant). « general » : les parts des exigences qualifiées et hors scope sont montrées
# dans tous les affichages. « evolution » : les choix d'affichage de la page Évolution (tous les relevés, aucune courbe
# masquée, tous les graphiques montrés). Un réglage déjà présent y est laissé tel quel.
SETTINGS_1_3 = {
    "stdhl": {"stdhl_skip_unknown": False, "stdhl_skip_other_platform": False},
    "general": {"show_qualified": True, "show_out_of_scope": True},
    "evolution": {"months": 0, "hidden_tomes": [], "show_stdhl": True, "show_fiches": True, "show_tests": True,
                  "show_test_cases": True, "show_results": True},
}
# Partie « fiches » en 1.3 : les noms de l'export de l'outil de campagne, seul format des fiches d'essai ; ils
# remplacent les balises du format « balises » retiré (test, test_case), même déjà présents.
FICHES_1_3 = {"test_tag": "TestSuite", "test_case_tag": "TestCase", "step_tag": "TestStep",
              "title_property": "Title", "requirement_property": "VerifiedRequirements",
              "result_property": "RunResult"}


def migrate_1_2(db, schema, folder):
    """1.2 -> 1.3. Tables : releves et releves_tomes (relevés des statistiques de la plateforme de niveau système,
    page Évolution) sont ajoutées ; elles sont créées vides par le schéma après la migration (CREATE TABLE IF NOT
    EXISTS) ; les autres tables ne changent pas, et les fiches déjà chargées ne sont pas relues (leur contenu est dans
    la base). config.json : les réglages obsolètes sont retirés (clean_config : delegation_separator_regex, une seule
    plateforme étant admise dans la cellule Délégation d'un plan ; requirement_tag, du format « balises » des fiches
    retiré…) ; les réglages de SETTINGS_1_3 sont écrits dans leur partie quand ils manquent ; la partie « fiches »
    reçoit les noms de FICHES_1_3. Renvoie la nouvelle version."""
    clean_config(folder)
    write_settings(folder, SETTINGS_1_3, {"fiches": FICHES_1_3})
    return "1.3"


def write_settings(folder, settings, forced=None):
    """Écrit dans le config.json du dossier de la base les réglages de `settings` ({partie: {réglage: valeur}}) qui y
    manquent ; un réglage déjà présent est laissé tel quel. Les réglages de `forced` (même forme) sont écrits quelle
    que soit leur valeur. Rien n'est écrit quand rien ne change."""
    path = Path(folder) / CONFIG_NAME
    if not path.is_file():
        return
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return
    changed = False
    for name, values in settings.items():
        part = data.setdefault(name, {})
        if isinstance(part, dict):
            for key, value in values.items():
                if key not in part:
                    part[key] = value
                    changed = True
    for name, values in (forced or {}).items():
        part = data.setdefault(name, {})
        if isinstance(part, dict) and any(part.get(n) != v for n, v in values.items()):
            part.update(values)
            changed = True
    if changed:
        # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)


# Réglages écrits dans config.json par la migration 1.3 -> 1.4 : chaque camembert de la page d'accueil peut être
# masqué (Configuration > Général) ; une base migrée les montre tous. show_moc_chart existait déjà (réglé
# jusque-là dans Configuration > MOC) : sa valeur est gardée.
SETTINGS_1_4 = {
    "general": {"show_platform_chart": True, "show_iadt_chart": True, "show_moc_chart": True,
                "show_coverage_chart": True, "show_results_chart": True, "show_system_results_chart": True},
}


def migrate_1_3(db, schema, folder):
    """1.3 -> 1.4. Les tables ne changent pas. config.json : les réglages d'affichage des camemberts de la page
    d'accueil (SETTINGS_1_4) sont écrits dans la partie « general » quand ils manquent. Renvoie la nouvelle version."""
    clean_config(folder)
    write_settings(folder, SETTINGS_1_4)
    return "1.4"


# Réglages écrits dans config.json par la migration 1.4 -> 1.5 : l'étape Robot (fiches Robot, le code qui produit
# les fiches d'essai XML, entre le STDHL et les fiches) n'est pas retenue dans le processus d'une base migrée ; une
# exigence inconnue ou déléguée à une autre plateforme y est signalée et ignorée, sans refuser le fichier.
SETTINGS_1_5 = {
    "general": {"process_robot": False},
    "robot": {"folder": "robot", "test_name_regex": r"^(?:\d{4}-\d{2}-\d{2}[_-])?(.+)$",
              "test_cases_section": "*** Test Cases ***", "variables_section": "*** Variables ***",
              "documentation_keyword": "Documentation", "requirements_tag": "@requirements:",
              "robot_skip_unknown": True, "robot_skip_other_platform": True},
}
# Déclencheurs du référentiel des tests qui changent en 1.5 (ils regardent aussi robot_exi) : supprimés par la
# migration, le schéma les recrée dans leur nouvelle forme.
TRIGGERS_1_5 = ("stdhl_exi_test_unused", "fiches_essai_test_unused", "fe_test_case_test_unused")


def migrate_1_4(db, schema, folder):
    """1.4 -> 1.5. Tables : files admet la source « robot » ; SQLite ne sachant pas changer une contrainte CHECK, la
    table est reconstruite à l'identique (mêmes lignes, mêmes numéros), clés étrangères suspendues le temps de la
    copie puis vérifiées (foreign_key_check). releves et releves_tomes reçoivent la colonne robot (0 pour les relevés
    déjà enregistrés). Les déclencheurs de TRIGGERS_1_5 sont supprimés ; robot_exi, son déclencheur et les
    déclencheurs supprimés sont créés par le schéma après la migration. config.json : les réglages de SETTINGS_1_5
    sont écrits quand ils manquent (étape Robot non retenue). Renvoie la nouvelle version. ValueError quand la copie
    de files échoue ou laisse un lien cassé : la base est alors laissée telle qu'avant."""
    create = re.search(r"CREATE TABLE IF NOT EXISTS files \((.*?)\n\);", schema, re.S)
    if not create:
        raise ValueError("migration 1.4 -> 1.5 : table files introuvable dans le schéma")
    columns = ", ".join(r[1] for r in db.execute("PRAGMA table_info(files)"))
    db.commit()
    db.execute("PRAGMA foreign_keys = OFF")   # sans effet dans une transaction : posé avant
    try:
        db.executescript(
            "BEGIN;\n"
            f"CREATE TABLE files_15 ({create[1]}\n);\n"
            f"INSERT INTO files_15 ({columns}) SELECT {columns} FROM files;\n"
            "DROP TABLE files;\n"
            "ALTER TABLE files_15 RENAME TO files;\n"
            + "".join(f"DROP TRIGGER IF EXISTS {t};\n" for t in TRIGGERS_1_5)
            + "ALTER TABLE releves ADD COLUMN robot INTEGER NOT NULL DEFAULT 0;\n"
              "ALTER TABLE releves_tomes ADD COLUMN robot INTEGER NOT NULL DEFAULT 0;\n")
        broken = db.execute("PRAGMA foreign_key_check").fetchall()
        if broken:
            raise ValueError(f"migration 1.4 -> 1.5 : {len(broken)} lien(s) cassé(s) après la copie de files")
        db.execute("COMMIT")
    except (sqlite3.Error, ValueError) as e:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise ValueError(str(e) if isinstance(e, ValueError) else f"migration 1.4 -> 1.5 : {e}") from None
    finally:
        db.execute("PRAGMA foreign_keys = ON")
    clean_config(folder)
    write_settings(folder, SETTINGS_1_5)
    return "1.5"


# Migrations des bases d'une version plus ancienne : {version: fonction(connexion, schéma, dossier de la base) ->
# version suivante}. Chacune est appelée au démarrage, pas à pas, jusqu'à la version du schéma. Les bases déployées
# sont en 1.4 ; les migrations depuis 1.2 sont gardées. Une base plus ancienne est refusée (version inconnue).
MIGRATIONS = {"1.2": migrate_1_2, "1.3": migrate_1_3, "1.4": migrate_1_4}

# Version de la base attendue par ce programme : celle du nexus-v-schema.sql livré avec lui, à changer avec chaque
# migration. Le fichier de schéma est rangé avec les données (dossier base), que le déploiement du programme ne remplace
# pas : un schéma resté d'une version plus ancienne ne déclencherait aucune migration, et le programme travaillerait
# sur une base et un config.json qu'il ne sait pas lire. Le démarrage est alors refusé (check_schema_version).
SCHEMA_VERSION = "1.5"


def check_schema_version(version, path):
    """ValueError, avec la marche à suivre, quand le fichier de schéma `path` (de version `version`) n'est pas celui
    de ce programme (SCHEMA_VERSION)."""
    if version == SCHEMA_VERSION:
        return
    key = lambda v: tuple(int(n) if n.isdigit() else 0 for n in v.split("."))
    if key(version) < key(SCHEMA_VERSION):
        raise ValueError(f"{path} est en version {version}, ce programme attend la version {SCHEMA_VERSION}. "
                         f"Arrêter NEXUS-V, sauvegarder le dossier {Path(path).parent}, y remplacer {SCHEMA_NAME} par "
                         f"celui livré avec le programme, puis redémarrer : la base et config.json sont migrés au "
                         f"démarrage.")
    raise ValueError(f"{path} est en version {version}, plus récente que celle de ce programme ({SCHEMA_VERSION}) : "
                     f"déployer le programme livré avec ce fichier de schéma.")


class NexusDatabase:
    """Base SQLite de NEXUS-V. Chaque module de documents (file_database, requirements_db, plans_db, stdhl_db,
    fiches_db) et la configuration travaillent dessus."""

    def __init__(self, path):
        """path : le fichier de la base (nexus-v.db), créé s'il manque ; ses tables sont définies par
        nexus-v-schema.sql dans le même dossier. ValueError quand ce fichier manque, n'est pas de la version de
        ce programme (SCHEMA_VERSION), ou que la base est d'une autre version."""
        self.path = Path(path)
        self.release = ""   # la release de la base, fixée par Configuration (general.release)
        self.version, self.tables, schema = read_schema(self.path.parent / SCHEMA_NAME)
        check_schema_version(self.version, self.path.parent / SCHEMA_NAME)   # avant de toucher la base
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.lock = threading.RLock()
        self._depth = 0           # imbrication de transaction() : seule la plus extérieure valide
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
            # CREATE TABLE IF NOT EXISTS : une nouvelle base reçoit ses tables, une base existante est laissée telle
            # quelle (un changement de table demande une migration).
            # Une base plus ancienne d'une version connue est d'abord migrée, pas à pas, jusqu'à la version du schéma :
            # ses tables n'ont pas les colonnes dont les index et déclencheurs du schéma ont besoin.
            stored = self.db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'meta'").fetchone()
            version = self.db.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone() if stored else None
            version = version[0] if version else None
            self.migrations = []   # [(version, version suivante)] faites à l'ouverture, pour le journal
            while version in MIGRATIONS and version != self.version:
                previous, version = version, MIGRATIONS[str(version)](self.db, schema, self.path.parent)
                self.migrations.append((previous, version))
            if version is None:   # une base neuve, peut-être à côté d'un ancien config.json
                clean_config(self.path.parent)
            self.db.executescript(schema)
            self.created = version is None   # une nouvelle base : Configuration y écrit les référentiels par défaut
            if version not in (None, self.version):
                self.db.close()
                raise ValueError(f"{self.path} : base en version {version}, version attendue : {self.version} ; "
                                 "une migration est nécessaire")
            with self.db:
                self.set_meta("schema_version", self.version)

    def checkpoint(self):
        """Fait tout passer dans le fichier principal, pour qu'il puisse être copié seul."""
        with self.lock:
            self.db.execute("PRAGMA wal_checkpoint(TRUNCATE)")

    def dump(self):
        """Sauvegarde de toute la base, en instructions SQL."""
        with self.lock:
            return "\n".join(self.db.iterdump()) + "\n"

    def close(self):
        """Ferme le fichier de la base."""
        with self.lock:
            self.db.close()

    @contextlib.contextmanager
    def transaction(self):
        """Verrou + transaction : tout ce qui est dedans est écrit, ou rien (exception)."""
        with self.lock:
            # Les transactions peuvent être imbriquées (une méthode qui en appelle une autre) : seule la plus extérieure
            # valide, ou annule tout sur une exception. Le verrou est réentrant (RLock) pour la même raison.
            outer = self._depth == 0
            self._depth += 1
            try:
                if outer:
                    with self.db:
                        yield self.db
                else:
                    yield self.db
            # Une contrainte non respectée (valeur unique, lien vers une ligne absente) devient un message pour la page.
            except sqlite3.IntegrityError as e:
                raise ValueError(f"base SQL : contrainte non respectée ({e})") from None
            finally:
                self._depth -= 1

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
        sont pas changés : relus, ils redonnent le nom qu'ils contiennent."""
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
        """Contenu d'un référentiel sous la forme de la configuration : une liste de noms, ou un dict code ->
        libellé."""
        table, key, label = self._table(kind)
        if label is None:
            return [r[key] for r in self.query(f"SELECT {key} FROM {table} ORDER BY id")]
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
        """ValueError qui nomme les valeurs qui seraient retirées alors qu'elles sont encore utilisées."""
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
        couleur en reçoit une tirée au hasard (gardée dans la base)."""
        table, key, _ = self._table(kind)
        with self.lock:
            rows = self.query(f"SELECT id, {key} AS name, color FROM {table} ORDER BY id")
            taken = {r["color"].lower() for r in rows if r["color"]}
            # Une valeur sans couleur (ajoutée par la ligne de commande ou un import) en reçoit une maintenant, gardée
            # dans la base pour qu'elle soit partout la même.
            missing = [r for r in rows if not r["color"]]
            if missing:
                with self.transaction() as db:
                    for r in missing:
                        r["color"] = random_platform_color(taken)
                        taken.add(r["color"])
                        db.execute(f"UPDATE {table} SET color = ? WHERE id = ?", (r["color"], r["id"]))
            return {r["name"]: r["color"] for r in rows}

    def tome_descriptions(self):
        """{tome: description} des tomes (ce que chacun contient, donné par l'utilisateur)."""
        return {r["name"]: r["description"] for r in self.query("SELECT name, description FROM list_tomes ORDER BY id")}

    def platform_labels(self):
        """{plateforme: libellé} des plateformes (donné par l'utilisateur, vide par défaut)."""
        return {r["name"]: r["label"] for r in self.query("SELECT name, label FROM list_plateformes ORDER BY id")}

    def set_platform_labels(self, labels):
        """Libellés des plateformes : {nom: texte}."""
        with self.transaction() as db:
            for name, text in labels.items():
                db.execute("UPDATE list_plateformes SET label = ? WHERE name = ?", (str(text).strip(), name))

    def set_tome_descriptions(self, descriptions):
        """Descriptions des tomes : {nom: texte}."""
        with self.transaction() as db:
            for name, text in descriptions.items():
                db.execute("UPDATE list_tomes SET description = ? WHERE name = ?", (str(text).strip(), name))

    def set_colors(self, colors):
        """Couleurs des valeurs des référentiels : {type: {nom ou code: "#rrggbb"}}."""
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
        """Colonnes d'une table : [{name, type, required, key}]. KeyError pour une table inconnue."""
        if table not in self.tables:
            raise KeyError(table)
        return [{"name": c["name"], "type": c["type"].upper(), "required": bool(c["notnull"]), "key": bool(c["pk"])}
                for c in self.query(f"PRAGMA table_info({table})")]

    def table_list(self):
        """Les tables avec leur nombre de lignes et leur groupe, les rangées d'onglets de la page Tables de la base :
        1 les fichiers et le contenu des documents (FIRST_TABLES, dans cet ordre), 2 les autres : meta d'abord, puis
        les listes de la configuration (list_*) et toute autre table, dans l'ordre du fichier de schéma."""
        # Deux rangées d'onglets : le contenu le long de la chaîne d'abord, puis meta et les référentiels.
        group = lambda t: 1 if t in FIRST_TABLES else 2
        order = [t for t in FIRST_TABLES if t in self.tables] + sorted(
            (t for t in self.tables if t not in FIRST_TABLES),
            key=lambda t: (t != "meta", not t.startswith("list_"), self.tables.index(t)))
        return [{"name": t, "rows": self.scalar(f"SELECT COUNT(*) FROM {t}"), "group": group(t)} for t in order]

    def schema(self):
        """Le schéma des tables pour le dessin de la page : {"tables": [{name, level, columns: [{name, type, key,
        required, ref: {table, column, cascade} ou None}]}]}, dans l'ordre du dessin.

        level : la colonne du dessin. Une table sans lien est au niveau 0, une autre juste à droite des tables qu'elle
        cite. Dans chaque niveau, les tables suivent la position moyenne des tables qu'elles citent, pour limiter les
        croisements des liens ; les tables sans lien ni citation (meta) viennent en dernier."""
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
        """Contenu d'une table : {name, columns, rows: [{rowid, values: {colonne: valeur}}]}."""
        columns: list[dict[str, Any]] = self._columns(table)
        # rowid repère une ligne même dans une table dont la clé n'est pas un nombre (meta).
        rows = self.query(f"SELECT rowid AS rowid_, * FROM {table} ORDER BY rowid")
        return {"name": table, "columns": columns,
                "rows": [{"rowid": r["rowid_"], "values": {c["name"]: r[c["name"]] for c in columns}} for r in rows]}

    def _cell_values(self, table, values):
        """Valeurs saisies pour une ligne, converties : un nombre entier pour une colonne INTEGER, NULL pour une
        valeur facultative vide."""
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

    def insert_row(self, table, values):
        """Ajoute une ligne ; les colonnes laissées vides prennent leur valeur par défaut."""
        if table == "files":
            raise ValueError("un fichier se charge depuis la page Vérification : il faut aussi sa copie stockée")
        clean = {k: v for k, v in self._cell_values(table, values).items() if v not in (None, "")}
        if not clean:
            raise ValueError("ligne vide")
        with self.transaction() as db:
            db.execute(f"INSERT INTO {table} ({', '.join(clean)}) VALUES ({', '.join('?' * len(clean))})", list(clean.values()))

    def update_row(self, table, rowid, values):
        """Change des valeurs d'une ligne. Les liens entre tables restent vérifiés par la base."""
        clean = self._cell_values(table, values)
        if clean:
            with self.transaction() as db:
                db.execute(f"UPDATE {table} SET {', '.join(f'{k} = ?' for k in clean)} WHERE rowid = ?",
                           [*clean.values(), rowid])

    def delete_row(self, table, rowid):
        """Retire une ligne (et ce qui en dépend par cascade) ; refusé quand d'autres lignes l'utilisent encore."""
        self._columns(table)
        with self.transaction() as db:
            db.execute(f"DELETE FROM {table} WHERE rowid = ?", (rowid,))

    def requirement_platforms(self):
        """Les plateformes auxquelles les exigences (non supprimées) sont déléguées, dans l'ordre du référentiel."""
        return [r["name"] for r in self.query(
            "SELECT DISTINCT p.id, p.name FROM requirements q JOIN list_plateformes p ON p.id = q.delegation_id "
            "WHERE q.deleted = 0 ORDER BY p.id")]

    def file_releases(self):
        """Release de chaque fichier : {numéro de fichier: [la release de la base]} — une release pour toute la base
        (configuration general.release, gardée dans self.release par Configuration)."""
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
