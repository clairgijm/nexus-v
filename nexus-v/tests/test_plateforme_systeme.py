#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests du changement de la plateforme de niveau système après des imports, par l'enregistrement de la configuration
côté serveur (serveur.py, PUT /api/config) : possible sans STDHL, refusé dès qu'un STDHL est importé. Le serveur
n'est pas lancé : sa méthode est appelée sur une fausse requête, avec les objets d'une chaîne de traçabilité.
Exigences : NXV_CONF_REQ_006, NXV_CONF_REQ_029."""
import io
import json
from types import SimpleNamespace

import pytest

import serveur
from chain import OTHER_PLATFORMS, SYSTEM
from donnees import journal
from metier.verification import MISSING, OK, OTHER, STAGE_ROBOT, STAGE_STDHL

R1, R2 = "SSS_REQ_1", "SSS_REQ_2"
NEW = OTHER_PLATFORMS[0]


@pytest.fixture
def server(chain, monkeypatch, tmp_path):
    """Le serveur travaille sur la chaîne ; les relectures des fiches Robot et des fichiers de résultats sont notées
    au lieu d'être faites (les fichiers de la chaîne n'ont pas de copie à relire)."""
    for name, value in (("configuration", chain.config), ("database", chain.files), ("stdhl", chain.stdhl),
                        ("robot", chain.robot), ("fiches", chain.fiches), ("files_dir", tmp_path / "fichiers"),
                        ("pending", None)):
        monkeypatch.setattr(serveur, name, value, raising=False)
    reread = []
    for base, label in ((chain.robot, "robot"), (chain.fiches, "résultats"), (chain.stdhl, "stdhl")):
        monkeypatch.setattr(base, "read_missing", lambda *args, _label=label, **kw: reread.append(_label) or [])
    journal.open_journal(tmp_path)
    yield reread
    journal.close_all()


def save(values):
    """Enregistre la configuration comme la page : renvoie ce que le serveur répond, (code, contenu)."""
    body = json.dumps(values).encode()
    sent = []
    request = SimpleNamespace(
        path="/api/config", command="PUT", headers={"Content-Length": str(len(body))}, rfile=io.BytesIO(body),
        base_closed=lambda: False, reread_fiches=serveur.Handler.reread_fiches,
        send_json=lambda data, status=200: sent.append((status, data)),
        send_text_error=lambda status, text: sent.append((status, text)))
    request.read_body = lambda: serveur.Handler.read_body(request)
    serveur.Handler.do_PUT(request)
    return sent[0]


def test_without_stdhl_the_system_platform_can_be_changed_after_imports(chain, server):
    """Sans STDHL, après des imports, la plateforme de niveau système se change par l'enregistrement de la
    configuration : les fiches Robot et les fichiers de résultats sont relus, la traçabilité suit la nouvelle
    plateforme, le changement est écrit au journal, et aucune donnée importée n'est supprimée.
    Exigences : NXV_CONF_REQ_006, NXV_CONF_REQ_029."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2", delegation=NEW)
    chain.add_robot("SYS_COM_9", R2)
    chain.add_results(("SYS_COM_9", "1", [R2], "PASSED"), platform=NEW)
    files = [f["id"] for f in chain.files.list()]
    assert chain.status(R1, STAGE_ROBOT) == MISSING and chain.status(R2, STAGE_ROBOT) == OTHER

    status, _ = save({"system_platform": NEW})
    assert status == 200 and chain.config.get("system_platform") == NEW
    assert server.count("robot") == 1 and server.count("résultats") == 1
    # Les étapes de la plateforme de niveau système portent maintenant sur la nouvelle : R2 y est attendue, R1 n'y
    # est plus.
    assert chain.status(R1, STAGE_ROBOT) == OTHER and chain.status(R2, STAGE_ROBOT) != OTHER
    entry = journal.read_entries()["entries"][0]
    assert "configuration modifiée" in entry["message"] and f"{SYSTEM} → {NEW}" in entry["message"]
    assert [f["id"] for f in chain.files.list()] == files
    assert chain.robot.documents() and chain.fiches.documents()


def test_with_a_stdhl_the_system_platform_is_locked(chain, server):
    """Dès qu'un STDHL est importé, la plateforme de niveau système ne change plus : le changement est refusé avec un
    message qui dit quoi faire, le réglage reste, rien n'est relu ; un autre réglage s'enregistre encore. Le STDHL
    retiré, elle se change à nouveau.
    Exigence : NXV_CONF_REQ_029."""
    chain.add_requirements(R1)
    chain.add_requirements(R2, tome="tome2", delegation=NEW)
    chain.add_stdhl({"SYS_COM_1": [R1]})
    status, message = save({"system_platform": NEW})
    assert status == 400 and "STDHL" in message and "supprimer" in message
    assert chain.config.get("system_platform") == SYSTEM and server == []
    assert chain.status(R1, STAGE_STDHL) == OK
    status, _ = save({"system_platform": SYSTEM, "stdhl_skip_other_platform": False})
    assert status == 200
    chain.files.remove(next(f["id"] for f in chain.files.list() if f["slot"] == "stdhl"), delete_file=False)
    status, _ = save({"system_platform": NEW})
    assert status == 200 and chain.config.get("system_platform") == NEW


def test_an_unchanged_platform_rereads_nothing(chain, server):
    """Un enregistrement qui ne change pas la plateforme de niveau système ne relit ni fiche Robot ni fichier de
    résultats.
    Exigence : NXV_CONF_REQ_029."""
    chain.add_requirements(R1)
    status, _ = save({"system_platform": SYSTEM})
    assert status == 200 and server == []
