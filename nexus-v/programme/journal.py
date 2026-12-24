#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Les deux journaux de NEXUS-V :
- le journal du programme, nexus-v.log dans le dossier de NEXUS-V : démarrages et arrêts du serveur, bases ajoutées,
  créées, retirées ou changées, erreurs survenues sans base ouverte (catégories SERVEUR, BASES ; INSTALLATION est
  écrite par l'installeur) ;
- le journal de la base ouverte, base.log à côté de nexus-v.db : chaque action qui modifie cette base ; jusqu'à la
  1.6, il s'appelait nexus-v.log (renommé par la migration 1.6 -> 1.7, migrations.py).

La catégorie d'une entrée choisit son journal : celles du programme (PROGRAM_CATEGORIES) ne sont jamais écrites dans
le journal d'une base ; les autres vont au journal de la base ouverte. Une erreur inattendue (unexpected) va au journal
de la base ouverte, sous la catégorie BASE, ou, sans base ouverte, au journal du programme, sous la catégorie SERVEUR.

Une entrée par action : « date | niveau | catégorie | message », le message éventuellement sur plusieurs lignes (les
lignes suivantes commencent par quatre espaces). Niveaux : INFO, REFUS (fichier rejeté), ERREUR (erreur inattendue du
serveur). Catégories d'une base : BASE (ouverture, fermeture, migration, erreurs), IMPORT, FICHIER, EXIGENCE, STDHL,
RÉSULTATS, FICHE, FAIT, JUSTIFICATIF, CONFIG, TABLE, EXPORT, STATISTIQUES. Les consultations (pages, lectures,
vérification recalculée, vérification avant import) ne sont pas tracées.

Chaque journal est découpé par taille : MAX_BYTES par fichier, BACKUPS anciens fichiers gardés (base.log.1, .2…). La
page Journal lit les entrées des deux journaux par read_entries, fusionnées, les plus récentes d'abord.

Exigences : NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_003, NXV_JOURNAL_REQ_004, NXV_JOURNAL_REQ_005.
"""
import logging
import logging.handlers
import re
import traceback
from pathlib import Path
from typing import Any, Optional

LOG_NAME = "base.log"              # journal d'une base, dans son dossier
PROGRAM_LOG_NAME = "nexus-v.log"   # journal du programme, dans le dossier de NEXUS-V
PROGRAM_JOURNAL = "NEXUS-V"        # nom du journal du programme dans la page Journal
# Catégories du journal du programme, jamais employées dans le journal d'une base (NXV_JOURNAL_REQ_005).
PROGRAM_CATEGORIES = ("INSTALLATION", "SERVEUR", "BASES")
MAX_BYTES = 5 * 1024 * 1024   # taille d'un fichier du journal
BACKUPS = 5                   # anciens fichiers gardés
REFUS = 25                    # niveau d'un fichier rejeté, entre INFO et WARNING
logging.addLevelName(REFUS, "REFUS")
logging.addLevelName(logging.ERROR, "ERREUR")
ENTRY = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| (\S+)\s*\| (\S+)\s*\| ?(.*)$")


class Journal:
    """Un journal : un fichier découpé en tranches, écrit par son propre logger.
    Exigence : NXV_JOURNAL_REQ_004."""

    def __init__(self, logger_name: str, file_name: str):
        self.logger = logging.getLogger(logger_name)
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        self.file_name = file_name
        self.path: Optional[Path] = None

    def open(self, folder):
        """Écrit désormais dans <folder>/<file_name>, le dossier créé au besoin (base neuve) ; un fichier déjà ouvert est
        fermé."""
        self.close()
        Path(folder).mkdir(parents=True, exist_ok=True)
        self.path = Path(folder) / self.file_name
        handler = logging.handlers.RotatingFileHandler(self.path, maxBytes=MAX_BYTES, backupCount=BACKUPS,
                                                       encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-6s | %(category)-8s | %(message)s",
                                               datefmt="%Y-%m-%d %H:%M:%S"))
        self.logger.addHandler(handler)

    def close(self):
        """Ferme le fichier : plus rien n'y est écrit."""
        for handler in list(self.logger.handlers):
            self.logger.removeHandler(handler)
            handler.close()
        self.path = None

    def entries(self) -> list[dict[str, str]]:
        """Les entrées de toutes les tranches, de la plus ancienne à la plus récente.
        Exigence : NXV_JOURNAL_REQ_003."""
        if self.path is None:
            return []
        files = [self.path.with_name(f"{self.file_name}.{k}") for k in range(BACKUPS, 0, -1)] + [self.path]
        entries = []
        for path in files:   # du plus ancien au plus récent
            if not path.is_file():
                continue
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                m = ENTRY.match(line)
                if m:
                    entries.append({"date": m[1], "level": m[2], "category": m[3], "message": m[4]})
                elif entries:   # suite d'un message de plusieurs lignes, ou trace d'une erreur
                    entries[-1]["message"] += "\n" + (line[4:] if line.startswith("    ") else line)
        return entries


_program = Journal("nexus-v.journal.programme", PROGRAM_LOG_NAME)
_base = Journal("nexus-v.journal", LOG_NAME)


def open_program_journal(folder):
    """Écrit désormais le journal du programme dans <folder>/nexus-v.log (le dossier de NEXUS-V).
    Exigence : NXV_JOURNAL_REQ_005."""
    _program.open(folder)


def open_journal(folder):
    """Écrit désormais le journal de la base dans <folder>/base.log (le dossier de la base) ; le journal d'une base
    déjà ouverte est fermé.
    Exigences : NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_004."""
    _base.open(folder)


def close_journal():
    """Ferme le journal de la base (base fermée) : les entrées suivantes vont au journal du programme.
    Exigence : NXV_JOURNAL_REQ_005."""
    _base.close()


def close_all():
    """Ferme les deux journaux (arrêt du serveur, fin d'un test)."""
    _base.close()
    _program.close()


def _write(level, category, message):
    """Une entrée, dans le journal de sa catégorie ; les lignes suivantes d'un message de plusieurs lignes sont décalées
    de quatre espaces.
    Exigences : NXV_GEN_REQ_017, NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_005."""
    text = str(message).replace("\r", "").rstrip("\n").replace("\n", "\n    ")
    target = _program if category in PROGRAM_CATEGORIES or _base.path is None else _base
    # Le journal ne doit jamais empêcher une action : une erreur d'écriture est laissée de côté.
    # noinspection PyBroadException
    try:
        target.logger.log(level, text, extra={"category": category})
    except Exception:
        pass


def info(category, message):
    """Une action faite.
    Exigences : NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_005."""
    _write(logging.INFO, category, message)


def refus(category, message):
    """Un fichier rejeté, avec son motif.
    Exigence : NXV_JOURNAL_REQ_001."""
    _write(REFUS, category, message)


def erreur(category, message):
    """Une erreur inattendue, avec sa trace (à appeler pendant le traitement de l'exception) : la trace fait partie
    du message, décalée comme lui.
    Exigences : NXV_GEN_REQ_015, NXV_JOURNAL_REQ_001."""
    _write(logging.ERROR, category, f"{message}\n{traceback.format_exc()}")


def unexpected(message):
    """Une erreur inattendue du serveur, avec sa trace : au journal de la base ouverte (catégorie BASE), ou, sans base
    ouverte, au journal du programme (catégorie SERVEUR).
    Exigences : NXV_GEN_REQ_015, NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_005."""
    erreur("SERVEUR" if _base.path is None else "BASE", message)


# ------------------------------------------------------------------ textes des différences
def text_of(value) -> str:
    """Une valeur en texte : liste jointe par des virgules, dictionnaire « clé : valeur », vide « (vide) »."""
    if value is None or value == "" or (isinstance(value, (list, dict)) and not value):
        return "(vide)"
    if isinstance(value, bool):
        return "oui" if value else "non"
    if isinstance(value, (list, tuple, set)):
        return ", ".join(text_of(v) for v in value)
    if isinstance(value, dict):
        return " ; ".join(f"{k} : {text_of(v)}" for k, v in value.items())
    return str(value)


def changes(before: dict, after: dict, labels: Optional[dict] = None) -> list[str]:
    """Les champs qui changent entre deux états, « champ : avant → après », dans l'ordre de `after` puis de `before`.
    Une liste change par ses éléments ajoutés (+) et retirés (−) ; un dictionnaire, clé par clé.
    Exigence : NXV_JOURNAL_REQ_001."""
    labels = labels or {}
    out = []
    for key in list(dict.fromkeys([*after, *before])):
        old, new = before.get(key), after.get(key)
        if old == new:
            continue
        name = labels.get(key, key)
        if isinstance(old, list) and isinstance(new, list):
            added = [v for v in new if v not in old]
            gone = [v for v in old if v not in new]
            parts = ([f"+ {text_of(added)}"] if added else []) + ([f"− {text_of(gone)}"] if gone else [])
            out.append(f"{name} : " + (" ; ".join(parts) if parts else f"ordre {text_of(old)} → {text_of(new)}"))
        elif isinstance(old, dict) and isinstance(new, dict):
            out += [f"{name} › {line}" for line in changes(old, new)]
        else:
            out.append(f"{name} : {text_of(old)} → {text_of(new)}")
    return out


# ------------------------------------------------------------------ lecture, pour la page Journal
def read_entries(limit=5000) -> dict[str, Any]:
    """Les entrées du journal du programme et de celui de la base ouverte, fusionnées, les plus récentes d'abord
    (`limit` au plus, anciennes tranches comprises), chacune avec son journal (« NEXUS-V » ou le nom du dossier de la
    base) : {"files": [chemins des journaux], "entries": [{journal, date, level, category, message}],
    "truncated": bool}. À la même seconde, l'entrée du programme est tenue pour la plus ancienne (un démarrage
    précède l'ouverture de la base).
    Exigence : NXV_JOURNAL_REQ_003."""
    entries, files = [], []
    for journal, name in ((_program, PROGRAM_JOURNAL), (_base, _base.path.parent.name if _base.path else "")):
        if journal.path is not None:
            files.append(str(journal.path))
            entries += [{"journal": name, **entry} for entry in journal.entries()]
    entries.sort(key=lambda entry: entry["date"])   # tri stable : à la même seconde, le programme d'abord
    entries.reverse()
    return {"files": files, "entries": entries[:limit], "truncated": len(entries) > limit}
