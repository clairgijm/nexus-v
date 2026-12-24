#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Journal d'une base de NEXUS-V : chaque action qui modifie quelque chose, dans base.log, à côté de la base
(nexus-v.db) ; jusqu'à la 1.6, il s'appelait nexus-v.log (renommé par la migration 1.6 -> 1.7, migrations.py).

Une entrée par action : « date | niveau | catégorie | message », le message éventuellement sur plusieurs lignes (les
lignes suivantes commencent par quatre espaces). Niveaux : INFO, REFUS (fichier rejeté), ERREUR (erreur inattendue du
serveur). Catégories : SERVEUR, BASE (migration), IMPORT, FICHIER, EXIGENCE, STDHL, FICHE, FAIT, CONFIG, TABLE,
EXPORT. Les consultations (pages, lectures, vérification recalculée, vérification avant import) ne sont pas tracées.

Le fichier est découpé par taille : MAX_BYTES par fichier, BACKUPS anciens fichiers gardés (base.log.1, .2…). La page
Journal lit les entrées par read_entries, les plus récentes d'abord.

Exigences : NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_004.
"""
import logging
import logging.handlers
import re
import traceback
from pathlib import Path
from typing import Any, Optional

LOG_NAME = "base.log"
MAX_BYTES = 5 * 1024 * 1024   # taille d'un fichier du journal
BACKUPS = 5                   # anciens fichiers gardés
REFUS = 25                    # niveau d'un fichier rejeté, entre INFO et WARNING
logging.addLevelName(REFUS, "REFUS")
logging.addLevelName(logging.ERROR, "ERREUR")

_logger = logging.getLogger("nexus-v.journal")
_logger.setLevel(logging.INFO)
_logger.propagate = False
_path: Optional[Path] = None
ENTRY = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| (\S+)\s*\| (\S+)\s*\| ?(.*)$")


def open_journal(folder):
    """Écrit désormais dans <folder>/base.log (le dossier de la base) ; un journal déjà ouvert est fermé.
    Exigence : NXV_JOURNAL_REQ_004."""
    global _path
    for handler in list(_logger.handlers):
        _logger.removeHandler(handler)
        handler.close()
    path = Path(folder) / LOG_NAME
    _path = path
    handler = logging.handlers.RotatingFileHandler(path, maxBytes=MAX_BYTES, backupCount=BACKUPS, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-6s | %(category)-8s | %(message)s",
                                           datefmt="%Y-%m-%d %H:%M:%S"))
    _logger.addHandler(handler)


def _write(level, category, message):
    """Une entrée ; les lignes suivantes d'un message de plusieurs lignes sont décalées de quatre espaces.
    Exigences : NXV_GEN_REQ_017, NXV_JOURNAL_REQ_001."""
    text = str(message).replace("\r", "").rstrip("\n").replace("\n", "\n    ")
    # Le journal ne doit jamais empêcher une action : une erreur d'écriture est laissée de côté.
    # noinspection PyBroadException
    try:
        _logger.log(level, text, extra={"category": category})
    except Exception:
        pass


def info(category, message):
    """Une action faite.
    Exigence : NXV_JOURNAL_REQ_001."""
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
    """Les entrées du journal, les plus récentes d'abord (`limit` au plus, anciens fichiers compris) :
    {"path", "entries": [{date, level, category, message}], "truncated": bool}.
    Exigence : NXV_JOURNAL_REQ_003."""
    if _path is None:
        return {"path": "", "entries": [], "truncated": False}
    files = [_path.with_name(f"{LOG_NAME}.{k}") for k in range(BACKUPS, 0, -1)] + [_path]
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
    entries.reverse()
    return {"path": str(_path), "entries": entries[:limit], "truncated": len(entries) > limit}
