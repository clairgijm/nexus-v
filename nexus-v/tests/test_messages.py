#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests des messages d'erreur : en français, avec la cause et l'action possible, sans texte technique ni
trace ; la trace va au journal. Le serveur n'est pas lancé. Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015."""
import errno
import json
import re
import sqlite3
from xml.etree import ElementTree

import pytest

from donnees import journal
import serveur
from donnees.configuration import Configuration
from donnees.fiches_db import FichesDatabase
from donnees.file_database import WordDocument
from donnees.nexus_db import error_text
from donnees.requirements_db import RequirementsDatabase

ENGLISH = re.compile(r"\b(not|file|found|error|line|column|expected|invalid|failed|token|element|the|is)\b", re.I)


def raised(action):
    """L'erreur levée par une action."""
    with pytest.raises(Exception) as caught:
        action()
    return caught.value


@pytest.mark.parametrize("action, words", [
    (lambda: json.loads("{"), "JSON mal formé, ligne 1"),
    (lambda: ElementTree.fromstring("<a>"), "XML mal formé, ligne 1"),
    (lambda: re.compile("("), "syntaxe incorrecte"),
    (lambda: b"\xff".decode("utf-8"), "UTF-8"),
    (lambda: open("absent.txt", encoding="utf-8"), "introuvable : absent.txt"),
    (lambda: int("abc"), "valeur incorrecte"),
    (lambda: {}["clé"], "données incomplètes"),
    (lambda: sqlite3.connect(":memory:").execute("SELECT * FROM x"), "base SQLite"),
    (lambda: 1 / 0, "erreur interne"),
])
def test_a_library_error_is_given_in_french(action, words):
    """Le texte anglais d'une bibliothèque est remplacé par la cause, en français.
    Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015."""
    text = error_text(raised(action))
    assert words in text and not ENGLISH.search(text)


@pytest.mark.parametrize("error, words", [
    (PermissionError(13, "Permission denied"), "fermer le fichier"),
    (OSError(errno.ENOSPC, "No space left"), "disque plein"), (OSError(5, "I/O error"), "disque"),
    (sqlite3.OperationalError("database is locked"), "occupée"),
    (sqlite3.IntegrityError("UNIQUE constraint failed: list_tomes.name"), "existe déjà"),
    (MemoryError(), "mémoire"), (ValueError("release inconnue : B"), "release inconnue : B")])
def test_the_cause_and_what_to_do(error, words):
    """La cause et l'action possible ; un message de NEXUS-V est gardé tel quel.
    Exigence : NXV_GEN_REQ_015."""
    assert words in error_text(error)


@pytest.mark.parametrize("content", [b"", b"abc", b"PK\x03\x04abc"], ids=repr)
def test_an_unreadable_file_is_refused_in_french(content):
    """Un classeur, un document Word ou un XML illisible est refusé en français.
    Exigences : NXV_GEN_REQ_005, NXV_IMPORT_REQ_059."""
    for read in (RequirementsDatabase.sheet_names, WordDocument, FichesDatabase.read_xml):
        error = raised(lambda: read(content))
        assert isinstance(error, ValueError) and not ENGLISH.search(str(error)), str(error)


def test_an_unreadable_configuration_is_refused_in_french(chain):
    """Un config.json mal formé donne la ligne de l'erreur.
    Exigences : NXV_GEN_REQ_005, NXV_CONF_REQ_015."""
    chain.config.path.write_text('{\n"general": ', encoding="utf-8")
    text = str(raised(lambda: Configuration(chain.config.path, database=chain.sql)))
    assert "JSON mal formé, ligne 2" in text and "Expecting" not in text


class Request:
    """Une requête sans réseau : ce que le serveur répond est gardé dans `sent`."""
    command, path = "GET", "/api/verification?x=1"
    send_unexpected, send_error = serveur.Handler.send_unexpected, serveur.Handler.send_error

    def __init__(self):
        self.sent = []

    def send_text_error(self, status, message):
        """Garde la réponse."""
        self.sent.append((int(status), message))


def test_an_unexpected_error_is_answered_and_traced(tmp_path):
    """La page reçoit un message sans trace ni type d'erreur ; la trace est au journal.
    Exigence : NXV_GEN_REQ_015."""
    journal.open_journal(tmp_path)

    @serveur.guarded
    def route(_):
        raise ZeroDivisionError("division by zero")
    request = Request()
    route(request)
    (status, message), = request.sent
    assert status == 500 and "erreur interne du programme" in message and "page Journal" in message
    assert "ZeroDivisionError" not in message and "Traceback" not in message
    entry = journal.read_entries()["entries"][0]
    assert entry["level"] == "ERREUR" and "/api/verification" in entry["message"]
    assert "ZeroDivisionError" in entry["message"]


def test_a_closed_page_is_not_answered():
    """Une page fermée pendant la réponse n'a rien à recevoir.
    Exigence : NXV_GEN_REQ_015."""
    @serveur.guarded
    def route(_):
        raise ConnectionResetError
    request = Request()
    with pytest.raises(ConnectionResetError):
        route(request)
    assert request.sent == []


def test_every_route_is_guarded():
    """Chaque méthode du serveur répond à une erreur imprévue.
    Exigence : NXV_GEN_REQ_015."""
    for name in ("do_GET", "do_POST", "do_PUT", "do_DELETE"):
        assert hasattr(getattr(serveur.Handler, name), "__wrapped__"), name


@pytest.mark.parametrize("code, words", [(404, "adresse inconnue"), (501, "requête refusée")])
def test_the_refusals_of_the_library_are_in_french(code, words):
    """Une adresse inconnue ou une requête mal formée est refusée en français.
    Exigence : NXV_GEN_REQ_005."""
    request = Request()
    request.send_error(code, "File not found")
    assert request.sent[0][0] == code and words in request.sent[0][1] and "File" not in request.sent[0][1]


def test_dates_are_given_in_the_french_order():
    """Une date est donnée au format JJ/MM/AAAA.
    Exigence : NXV_GEN_REQ_017."""
    assert serveur.french_date("2026-12-20") == "20/12/2026"
