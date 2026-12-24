#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Migrations d'une base de NEXUS-V et de son config.json, faites par NEXUS-V à l'ouverture de la base, avec l'accord
de l'utilisateur (ouverture.py : sauvegarde, essai sur une copie, puis migration) ; l'installeur ne migre pas les bases.

upgrade(chemin de la base, schéma) fait passer une base d'une version plus ancienne à celle du schéma livré, pas à pas
(MIGRATIONS : {version: fonction(connexion, schéma, dossier de la base) -> version suivante}), puis applique le schéma
(CREATE … IF NOT EXISTS : nouvelles tables, index et déclencheurs) et écrit la nouvelle version dans meta. Une base
d'une version sans migration connue est refusée sans être touchée.

Pour une nouvelle version : écrire migrate_<version d'avant> ici, l'ajouter à MIGRATIONS, et changer SCHEMA_VERSION et
le schéma du programme. La plus ancienne version migrable (OLDEST) est la plus ancienne clé de MIGRATIONS.

Bibliothèque standard seulement, compatible Python 3.9 (le Python du poste) : l'installeur s'en sert encore tant qu'il
n'est pas limité au programme (NXV_INSTALL_REQ_032).

Exigences : NXV_CONC_REQ_003, NXV_CONF_REQ_026, NXV_INSTALL_REQ_025.
"""
import json
import os
import re
import sqlite3
from pathlib import Path
from typing import Callable, Optional

CONFIG_NAME = "config.json"
DATABASE_NAME = "nexus-v.db"   # la base, à côté de config.json (nexus_db.DATABASE_NAME)


def schema_version(schema):
    """La version d'un schéma : son commentaire « -- version : x.y »."""
    m = re.search(r"^--\s*version\s*:\s*(\S+)", schema, re.M)
    if not m:
        raise ValueError("version introuvable dans le schéma livré")
    return m[1]


def version_key(version):
    """Clé de tri d'un numéro de version (« 1.4 » < « 1.10 »)."""
    return tuple(int(n) if n.isdigit() else 0 for n in str(version).split("."))


def write_settings(folder, settings):
    """Écrit dans le config.json du dossier de la base les réglages de `settings` ({partie: {réglage: valeur}}) qui y
    manquent ; un réglage déjà présent est laissé tel quel. Rien n'est écrit quand rien ne change.
    Exigence : NXV_INSTALL_REQ_023."""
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
    if changed:
        # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)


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


def migrate_1_4(db: sqlite3.Connection, schema: str, folder: Path) -> str:
    """1.4 -> 1.5. Tables : files admet la source « robot » ; SQLite ne sachant pas changer une contrainte CHECK, la
    table est reconstruite à l'identique (mêmes lignes, mêmes numéros), clés étrangères suspendues le temps de la
    copie puis vérifiées (foreign_key_check). releves et releves_tomes reçoivent la colonne robot (0 pour les relevés
    déjà enregistrés). Les déclencheurs de TRIGGERS_1_5 sont supprimés ; robot_exi, son déclencheur et les
    déclencheurs supprimés sont créés par le schéma après la migration. config.json : les réglages de SETTINGS_1_5
    sont écrits quand ils manquent (étape Robot non retenue). Renvoie la nouvelle version. ValueError quand la copie
    de files échoue ou laisse un lien cassé : la base est alors laissée telle qu'avant.
    Exigences : NXV_CONC_REQ_024, NXV_CONF_REQ_026."""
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
    write_settings(folder, SETTINGS_1_5)
    return "1.5"


# Format des numéros d'exigence (config.json, partie requirements, requirement_regex) : la valeur par défaut de la 1.5,
# et celle de la 1.6, qui reconnaît aussi SOL_PREPA_ER_E_nnn et SOL_PREPA_ER_N_nnn.
REQUIREMENT_REGEX_1_5 = r"\b(?:SSS_(?:T\d+_)?[A-Za-z0-9_-]+?_REQ_\d+|HQ1/2_WF_\d+(?:_REQ_\d+)?)\b"
REQUIREMENT_REGEX_1_6 = r"\b(?:SSS_(?:T\d+_)?[A-Za-z0-9_-]+?_REQ_\d+|SOL_PREPA_ER_[EN]_\d+|HQ1/2_WF_\d+(?:_REQ_\d+)?)\b"


def replace_setting(folder, part, key, old, new):
    """Dans le config.json du dossier de la base, remplace le réglage `key` de la partie `part` par `new` quand il vaut
    `old` (la valeur par défaut d'avant) ; une valeur modifiée sur le poste est gardée. Renvoie True s'il a été
    remplacé.
    Exigence : NXV_INSTALL_REQ_023."""
    path = Path(folder) / CONFIG_NAME
    if not path.is_file():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    values = data.get(part) if isinstance(data, dict) else None
    if not isinstance(values, dict) or values.get(key) != old:
        return False
    values[key] = new
    # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)
    return True


# Parts au plus d'un camembert depuis la 1.6.1 (configuration.CHART_MAX_PARTS) : une valeur plus grande est ramenée à
# cette limite.
CHART_MAX_PARTS_1_6_1 = 15
# Les palettes passent de 10 à 15 couleurs en 1.6.1 : les 5 couleurs ajoutées à la fin de chaque palette.
PALETTE_ADDED_1_6_1 = {"palette_normal": ["#FFBBAA", "#888833", "#005555", "#DD55FF", "#AA2244"],
                       "palette_daltonian": ["#DD6688", "#3355AA", "#00DD99", "#BB8800", "#449988"]}


# Tables des référentiels dont la base garde la couleur (jeu normal) : {table: colonne du nom}.
REFERENTIAL_TABLES_1_6_1 = {"list_plateformes": "name", "list_tomes": "name", "list_iadt": "code", "list_moc": "code"}


def update_1_6_1(folder):
    """Dans le config.json du dossier de la base, ramène chart_max_parts et chart_max_parts_platforms (partie general) à
    CHART_MAX_PARTS_1_6_1 quand ils la dépassent, et complète une palette de 10 couleurs (partie couleurs) par les 5 de
    PALETTE_ADDED_1_6_1 ; les couleurs réglées sur le poste sont gardées. Sans cela, le programme 1.6.1 refuserait de
    démarrer. Quand la palette du jeu normal est complétée, les couleurs données en double par la 1.6.0 au-delà de la
    dixième valeur d'un référentiel sont corrigées dans la base (recolor_duplicates) : cela ne se fait qu'une fois.
    Appelé à chaque installation, même sans changement de version de la base (un poste en 1.6.0 a encore 20 parts et
    des palettes de 10 couleurs). Renvoie les changements faits, en texte (liste vide : rien n'a changé).
    Exigences : NXV_INSTALL_REQ_023, NXV_CONF_REQ_019, NXV_CONF_REQ_023."""
    path = Path(folder) / CONFIG_NAME
    if not path.is_file():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return []
    general = data.get("general") if isinstance(data.get("general"), dict) else {}
    changes = []
    for key in ("chart_max_parts", "chart_max_parts_platforms"):
        value = general.get(key)
        if isinstance(value, int) and not isinstance(value, bool) and value > CHART_MAX_PARTS_1_6_1:
            general[key] = CHART_MAX_PARTS_1_6_1
            changes.append(f"config.json : {key} {value} → {CHART_MAX_PARTS_1_6_1}")
    colors = data.get("couleurs")
    old_normal = None
    for key, added in PALETTE_ADDED_1_6_1.items():
        palette = colors.get(key) if isinstance(colors, dict) else None
        if isinstance(palette, list) and len(palette) == 10:
            if key == "palette_normal":
                old_normal = palette
            colors[key] = palette + added
            changes.append(f"config.json : {key} complétée à 15 couleurs")
    if changes:
        # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    if old_normal is not None:
        changes += [f"{table} « {name} » : couleur {old} → {new} (en double)" for table, name, old, new
                    in recolor_duplicates(Path(folder) / DATABASE_NAME, old_normal, colors["palette_normal"])]
    return changes


def recolor_duplicates(path, old_palette, palette):
    """Dans la base `path`, pour chaque référentiel (REFERENTIAL_TABLES_1_6_1, par numéro de ligne) : une valeur dont la
    couleur est une couleur de `old_palette` déjà portée par une valeur plus ancienne reçoit la première couleur libre de
    `palette`. En 1.6.0, la onzième valeur reprenait une couleur prise ; la première qui la porte la garde, et une
    couleur hors de la palette, choisie sur le poste, n'est pas touchée. Une seule transaction. Renvoie [(table, valeur,
    ancienne couleur, nouvelle couleur)].
    Exigences : NXV_INSTALL_REQ_023, NXV_CONF_REQ_023."""
    path = Path(path)
    if not path.is_file():
        return []
    old = {str(c).lower() for c in old_palette}
    done = []
    db = sqlite3.connect(path)
    try:
        with db:
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
            for table, key in REFERENTIAL_TABLES_1_6_1.items():
                if table not in tables:
                    continue
                rows = db.execute(f"SELECT id, {key}, color FROM {table} ORDER BY id").fetchall()
                taken = [str(color).lower() for _, _, color in rows if color]
                seen = set()
                for row_id, name, color in rows:
                    color = str(color or "").lower()
                    if color in old and color in seen:
                        # La couleur la moins portée de la palette, comme couleurs.first_free.
                        new = min(palette, key=lambda c: taken.count(c.lower()))
                        taken.remove(color)
                        taken.append(new.lower())
                        db.execute(f"UPDATE {table} SET color = ? WHERE id = ?", (new, row_id))
                        done.append((table, name, color, new))
                    elif color:
                        seen.add(color)
    finally:
        db.close()
    return done


# Colonnes du fichier d'exigences ajoutées en 1.6 : {texte d'en-tête: champ}.
HEADERS_1_6 = {"Clé": "is_key", "Spéciale": "is_special"}
# Réglages écrits dans config.json par la migration 1.5 -> 1.6 : les faits techniques et les justificatifs utilisés, et
# leurs fichiers (sous-dossier et en-têtes attendus) ; les deux jeux de couleurs.
SETTINGS_1_6 = {
    "general": {"use_faits": True, "use_justifs": True},
    "justificatifs": {"folder": "justificatifs",
                      "headers_justifs": {"ID": "requirement", "Méthode": "method", "Référence": "reference",
                                          "Conclusion": "conclusion", "Date": "date"}},
    "faits_techniques": {"folder": "faits-techniques",
                         "headers_faits": {"Numéro": "number", "Titre": "title", "Exigences": "requirements"}},
    "couleurs": {"color_set": "normal",
                 "state_colors_normal": {"passed": "#1D7A46", "partially_passed": "#9FD36B", "failed": "#E8211A",
                                         "incomplete": "#E0A800", "partial": "#C2410C", "todo": "#8A93A3",
                                         "to_check": "#8A5A00", "info": "#1F5FBF", "ignored": "#6B2FB3",
                                         "qualified": "#8FD4A4", "out_of_scope": "#2F3540"},
                 "palette_normal": ["#2A78D6", "#EDA100", "#9C5A2C", "#B5179E", "#1F3A93", "#00A3D9", "#7B5EA7",
                                    "#5D4037", "#EB6834", "#E87BA4", "#FFBBAA", "#888833", "#005555", "#DD55FF",
                                    "#AA2244"],
                 "state_colors_daltonian": {"passed": "#0F3962", "partially_passed": "#A3E2FD", "failed": "#B35E14",
                                            "incomplete": "#FFEE00", "partial": "#E59C69", "todo": "#A0A3A6",
                                            "to_check": "#523915", "info": "#0F08F9", "ignored": "#AD7ECF",
                                            "qualified": "#1F7B69", "out_of_scope": "#101318"},
                 "palette_daltonian": ["#197F4C", "#CCCCCC", "#996699", "#E5B219", "#333333", "#1919B2", "#7FB2E5",
                                       "#663300", "#9966FF", "#FF0066", "#DD6688", "#3355AA", "#00DD99", "#BB8800",
                                       "#449988"]},
}
# Couleurs des exigences qualifiées et hors scope, réglages de la partie general jusqu'en 1.5 : {réglage: état}. Ce sont
# des couleurs d'état comme les autres en 1.6.
ENDED_COLORS_1_5 = {"qualified_color": "qualified", "out_of_scope_color": "out_of_scope"}
# Tables dont la définition change en 1.6 : files admet les sources « justif » et « ft » ; un fait technique et son
# association à une exigence gardent le fichier d'où ils viennent (file_id, vide : saisie à la main).
TABLES_1_6 = ("files", "faits_techniques", "exi_ft")


def add_headers(folder, part, key, headers):
    """Dans le config.json du dossier de la base, ajoute à la fin du réglage d'en-têtes `key` de la partie `part` les
    colonnes de `headers` ({texte: champ}) dont le champ manque ; une colonne de même texte (casse ignorée), vérifiée ou
    seulement documentée jusque-là, prend le champ. Renvoie True si le réglage a changé.
    Exigence : NXV_INSTALL_REQ_023."""
    path = Path(folder) / CONFIG_NAME
    if not path.is_file():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    values = data.get(part) if isinstance(data, dict) else None
    current = values.get(key) if isinstance(values, dict) else None
    if not isinstance(current, dict):
        return False   # réglage absent : le programme écrira sa valeur par défaut
    changed = False
    for text, field in headers.items():
        if field not in current.values():
            same = next((t for t in current if t.strip().casefold() == text.casefold()), text)
            current[same] = field
            changed = True
    if changed:
        # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    return changed


def move_ended_colors(folder):
    """Dans le config.json du dossier de la base, déplace les couleurs des exigences qualifiées et hors scope (réglages
    de ENDED_COLORS_1_5) dans les couleurs d'état du jeu normal : celles réglées sur le poste sont gardées. À appeler
    après write_settings, qui écrit les couleurs d'état. Renvoie True si le fichier a changé.
    Exigences : NXV_INSTALL_REQ_023, NXV_CONF_REQ_020."""
    path = Path(folder) / CONFIG_NAME
    if not path.is_file():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    general = data.get("general") if isinstance(data, dict) else None
    if not isinstance(general, dict) or not any(name in general for name in ENDED_COLORS_1_5):
        return False
    states = data["couleurs"]["state_colors_normal"]
    for name, state in ENDED_COLORS_1_5.items():
        states[state] = general.pop(name, states[state])
    # Écrit dans un fichier temporaire puis renommé, comme Configuration.write.
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)
    return True


def rebuild_table(db: sqlite3.Connection, schema: str, table: str) -> None:
    """Reconstruit une table d'après sa définition dans `schema`, avec les mêmes lignes et les mêmes numéros ; une
    colonne nouvelle prend sa valeur par défaut. À appeler dans une transaction, clés étrangères suspendues : SQLite ne
    sait pas changer une contrainte d'une table existante. ValueError quand la table n'est pas dans le schéma.
    Exigence : NXV_CONC_REQ_024."""
    create = re.search(rf"CREATE TABLE IF NOT EXISTS {table} \((.*?)\n\);", schema, re.S)
    if not create:
        raise ValueError(f"table {table} introuvable dans le schéma")
    columns = ", ".join(r[1] for r in db.execute(f"PRAGMA table_info({table})"))
    db.execute(f"CREATE TABLE {table}_new ({create[1]}\n)")
    db.execute(f"INSERT INTO {table}_new ({columns}) SELECT {columns} FROM {table}")
    db.execute(f"DROP TABLE {table}")
    db.execute(f"ALTER TABLE {table}_new RENAME TO {table}")


def migrate_1_5(db: sqlite3.Connection, schema: str, folder: Path) -> str:
    """1.5 -> 1.6. Tables : requirements reçoit les colonnes is_key et is_special (exigence clé, exigence spéciale),
    à 0 (faux) pour les exigences déjà enregistrées ; les tables de TABLES_1_6 sont reconstruites (mêmes lignes, mêmes
    numéros), les faits techniques et leurs associations déjà enregistrés étant des saisies à la main ; justificatifs
    est créée par le schéma après la migration. config.json : les réglages de SETTINGS_1_6 sont écrits quand ils
    manquent, les colonnes « Clé » et « Spéciale » sont ajoutées aux en-têtes du fichier d'exigences
    (headers_requirements), et le format des numéros d'exigence (requirement_regex) prend la valeur par défaut de la 1.6
    quand il a encore celle de la 1.5 ; une expression modifiée sur le poste est gardée. Les couleurs des exigences
    qualifiées et hors scope passent dans les couleurs d'état du jeu normal. Renvoie la nouvelle version.
    ValueError quand une étape échoue ou laisse un lien cassé : la base est alors laissée telle qu'avant.
    Exigences : NXV_CONC_REQ_024, NXV_CONF_REQ_026."""
    db.commit()
    db.execute("PRAGMA foreign_keys = OFF")   # sans effet dans une transaction : posé avant
    try:
        # En une transaction : toutes les tables, ou aucune.
        db.execute("BEGIN")
        for column in ("is_key", "is_special"):
            db.execute(f"ALTER TABLE requirements ADD COLUMN {column} INTEGER NOT NULL DEFAULT 0")
        for table in TABLES_1_6:
            rebuild_table(db, schema, table)
        broken = db.execute("PRAGMA foreign_key_check").fetchall()
        if broken:
            raise ValueError(f"{len(broken)} lien(s) cassé(s) après la copie des tables")
        db.execute("COMMIT")
    except (sqlite3.Error, ValueError) as e:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise ValueError(f"migration 1.5 -> 1.6 : {e}") from None
    finally:
        db.execute("PRAGMA foreign_keys = ON")
    write_settings(folder, SETTINGS_1_6)
    move_ended_colors(folder)
    add_headers(folder, "requirements", "headers_requirements", HEADERS_1_6)
    replace_setting(folder, "requirements", "requirement_regex", REQUIREMENT_REGEX_1_5, REQUIREMENT_REGEX_1_6)
    return "1.6"


# Journal d'une base : nexus-v.log jusqu'à la 1.6, base.log depuis la 1.7 (journal.LOG_NAME), avec ses tranches
# (.1 à .5).
OLD_LOG_NAME, LOG_NAME_1_7, LOG_SLICES = "nexus-v.log", "base.log", 5


def rename_journal(folder):
    """Renomme le journal du dossier de la base, nexus-v.log et ses tranches (nexus-v.log.1 à .5), en base.log et ses
    tranches. Une tranche dont le nouveau nom existe déjà est laissée sous son ancien nom. Renvoie les fichiers
    renommés.
    Exigence : NXV_INSTALL_REQ_031."""
    folder = Path(folder)
    done = []
    for suffix in [""] + [f".{k}" for k in range(1, LOG_SLICES + 1)]:
        old, new = folder / (OLD_LOG_NAME + suffix), folder / (LOG_NAME_1_7 + suffix)
        if old.is_file() and not new.exists():
            old.rename(new)
            done.append(f"{old.name} → {new.name}")
    return done


# noinspection PyUnusedLocal
def migrate_1_6(db: sqlite3.Connection, schema: str, folder: Path) -> str:
    """1.6 -> 1.7. Tables : aucun changement. config.json : les réglages bornés et les palettes de la 1.6.1
    (update_1_6_1), pour une base laissée par la 1.6.0. Journal : nexus-v.log et ses tranches deviennent base.log
    (rename_journal), le nom nexus-v.log étant désormais celui du journal du programme. Renvoie la nouvelle version.
    Exigences : NXV_CONF_REQ_026, NXV_INSTALL_REQ_023, NXV_INSTALL_REQ_031."""
    db.commit()   # update_1_6_1 corrige des couleurs par sa propre connexion
    update_1_6_1(folder)
    rename_journal(folder)
    return "1.7"


# Migrations des bases d'une version plus ancienne : {version: fonction(connexion, schéma, dossier de la base) ->
# version suivante}, appelées pas à pas jusqu'à la version du schéma.
MIGRATIONS: dict[str, Callable[[sqlite3.Connection, str, Path], str]] = {"1.4": migrate_1_4, "1.5": migrate_1_5,
                                                                         "1.6": migrate_1_6}
# La plus ancienne version qu'une migration sait faire évoluer. Exigence : NXV_INSTALL_REQ_025.
OLDEST = min(MIGRATIONS, key=version_key)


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
    if version_key(version) < version_key(OLDEST):
        return (f"base en version {version}, antérieure à la plus ancienne version que ce programme sait migrer "
                f"({OLDEST}) : la migrer d'abord avec une version plus ancienne de NEXUS-V")
    current, seen = version, set()
    while current != target:
        if current not in MIGRATIONS or current in seen:
            return (f"base en version {version} : aucune migration connue de la version {current} vers la version "
                    f"{target}")
        seen.add(current)
        current = PLANNED[current]
    return None


# Version obtenue par chaque migration, sans la faire : pour annoncer les étapes avant l'accord de l'utilisateur.
PLANNED = {"1.4": "1.5", "1.5": "1.6", "1.6": "1.7"}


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
