#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de programme/donnees/bases.py et du changement de base par le serveur : la liste des bases connues (bases.json,
dans le dossier de NEXUS-V), l'ajout, la création et le retrait d'une base, la base rouverte au démarrage, et le
changement de base, refusé pendant un import ou une vérification ; l'identifiant de chaque base et la version du
format de bases.json. Le serveur n'est pas lancé : ses fonctions sont appelées directement.
Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_035, NXV_CONF_REQ_025, NXV_CONF_REQ_028, NXV_CONF_REQ_031,
NXV_CONF_REQ_032.
"""
import json
import shutil
import threading
from types import SimpleNamespace

import pytest

from donnees import journal
from donnees import ouverture
import serveur
from donnees.bases import LIST_NAME, UNREADABLE_NAME, BaseList, base_id, default_name
from donnees.configuration import Configuration
from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, STORAGE_FOLDER, NexusDatabase


def make_base(folder, release="A"):
    """Une base de la version du programme dans `folder`, avec sa release."""
    sql = NexusDatabase(folder / DATABASE_NAME)
    Configuration(folder / CONFIG_NAME, database=sql).update({"release": release})
    sql.close()
    return folder


@pytest.fixture
def app(tmp_path):
    """Le dossier de NEXUS-V (vide) et un dossier voisin pour les bases."""
    (tmp_path / "nexus-v").mkdir()
    (tmp_path / "bases").mkdir()
    return tmp_path / "nexus-v", tmp_path / "bases"


@pytest.fixture
def server(app, monkeypatch):
    """Le serveur sans base ouverte, avec sa liste des bases et son journal dans le dossier de NEXUS-V ; la base
    ouverte pendant le test et les journaux sont fermés ensuite."""
    app_dir, _ = app
    monkeypatch.setattr(serveur, "APP_DIR", app_dir)
    monkeypatch.setattr(serveur, "known_bases", BaseList(app_dir))
    monkeypatch.setattr(serveur, "migration", None)
    monkeypatch.setattr(serveur, "ACTIVITY", serveur.BaseActivity())
    journal.open_program_journal(app_dir)
    serveur.open_base(None)
    yield app
    if serveur.pending is None:
        serveur.sql.close()
    serveur.pending = None
    journal.close_all()


def program_journal(app_dir):
    """Le texte du journal du programme."""
    return (app_dir / journal.PROGRAM_LOG_NAME).read_text(encoding="utf-8")


def test_the_list_is_kept_in_bases_json(app):
    """La liste des bases et la dernière ouverte sont gardées dans bases.json, dans le dossier de NEXUS-V ; une base
    déjà dans la liste n'y est pas ajoutée deux fois, et une base retirée garde ses fichiers.
    Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_053, NXV_CONF_REQ_034, NXV_CONF_REQ_025."""
    app_dir, bases = app
    known = BaseList(app_dir)
    assert known.entries() == [] and known.last is None and not known.error
    a = known.add(make_base(bases / "release-A"))
    b = known.add(make_base(bases / "release-B"))
    assert known.add(bases / "release-A") == a
    known.set_last(b)
    data = json.loads((app_dir / LIST_NAME).read_text(encoding="utf-8"))
    assert data == {"format": 2, "bases": [{"dossier": a, "id": base_id(a)}, {"dossier": b, "id": base_id(b)}],
                    "derniere": b}
    again = BaseList(app_dir)
    assert [(e["name"], e["found"]) for e in again.entries()] == [("release-A", True), ("release-B", True)]
    assert again.last == b
    again.remove(b)
    assert BaseList(app_dir).folders == [a] and BaseList(app_dir).last is None
    assert (bases / "release-B" / DATABASE_NAME).is_file()


def test_each_base_has_its_own_identifier_kept_in_the_list(app):
    """Chaque base créée a son propre identifiant, gardé dans la liste avec son dossier.
    Exigences : NXV_CONF_REQ_031, NXV_CONF_REQ_056."""
    app_dir, bases = app
    known = BaseList(app_dir)
    a = known.create(bases / "release-A", "A")
    b = known.create(bases / "release-B", "B")
    ids = [e["id"] for e in BaseList(app_dir).entries()]
    assert ids == [base_id(a), base_id(b)] and all(ids) and ids[0] != ids[1]


def test_a_copy_of_a_base_of_the_list_is_refused(app):
    """L'ajout de la copie d'une base de la liste est refusé avec un message : son identifiant est déjà dans la liste ;
    la liste ne change pas.
    Exigence : NXV_CONF_REQ_031."""
    app_dir, bases = app
    known = BaseList(app_dir)
    a = known.add(make_base(bases / "release-A"))
    shutil.copytree(a, bases / "copie-A")
    before = (app_dir / LIST_NAME).read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="même identifiant qu'une base déjà dans la liste"):
        known.add(bases / "copie-A")
    assert known.folders == [a] and (app_dir / LIST_NAME).read_text(encoding="utf-8") == before


def test_a_list_in_format_1_is_read_then_rewritten_in_format_2(app):
    """Une liste en version de format 1 (1.7.x) est lue sans perdre de base, avec l'identifiant de chaque base pris dans
    son config.json, puis réécrite en version de format 2 au premier changement.
    Exigences : NXV_CONF_REQ_031, NXV_CONF_REQ_032."""
    app_dir, bases = app
    a, b = str(make_base(bases / "release-A")), str(make_base(bases / "release-B"))
    (app_dir / LIST_NAME).write_text(json.dumps({"format": 1, "bases": [a, b], "derniere": b}), encoding="utf-8")
    known = BaseList(app_dir)
    assert not known.error and known.folders == [a, b] and known.last == b
    assert [e["id"] for e in known.entries()] == [base_id(a), base_id(b)]
    c = known.add(make_base(bases / "release-C"))
    data = json.loads((app_dir / LIST_NAME).read_text(encoding="utf-8"))
    assert data == {"format": 2, "bases": [{"dossier": f, "id": base_id(f)} for f in (a, b, c)], "derniere": b}


def test_a_list_of_a_newer_format_is_kept_aside(app):
    """Une liste d'une version de format plus récente donne une liste vide avec la cause ; elle est gardée sous
    bases-illisible.json avant d'être remplacée.
    Exigence : NXV_CONF_REQ_032."""
    app_dir, bases = app
    newer = json.dumps({"format": 3, "bases": [{"dossier": "D:\\x", "cle": "y"}], "derniere": None})
    (app_dir / LIST_NAME).write_text(newer, encoding="utf-8")
    known = BaseList(app_dir)
    assert known.folders == [] and "version de format 3, plus récente" in known.error
    a = known.add(make_base(bases / "release-A"))
    assert (app_dir / UNREADABLE_NAME).read_text(encoding="utf-8") == newer
    assert json.loads((app_dir / LIST_NAME).read_text(encoding="utf-8"))["bases"] == [{"dossier": a, "id": base_id(a)}]


def test_a_missing_base_is_reported_not_found(app):
    """Une base dont le dossier n'existe plus reste dans la liste, signalée introuvable.
    Exigence : NXV_CONF_REQ_036."""
    app_dir, bases = app
    known = BaseList(app_dir)
    folder = make_base(bases / "release-A")
    known.add(folder)
    for child in folder.iterdir():
        child.unlink()
    folder.rmdir()
    assert [(e["name"], e["found"]) for e in BaseList(app_dir).entries()] == [("release-A", False)]


def test_an_unreadable_list_is_kept_aside(app):
    """Un bases.json illisible donne une liste vide, avec la cause ; il est gardé sous bases-illisible.json avant
    d'être remplacé.
    Exigence : NXV_CONF_REQ_025."""
    app_dir, bases = app
    (app_dir / LIST_NAME).write_text("{pas du json", encoding="utf-8")
    known = BaseList(app_dir)
    assert known.folders == [] and "illisible" in known.error
    known.add(make_base(bases / "release-A"))
    assert (app_dir / UNREADABLE_NAME).read_text(encoding="utf-8") == "{pas du json"
    assert not BaseList(app_dir).error


def test_a_base_is_created_with_its_release(app):
    """Une base se crée dans un dossier vide ou nouveau, avec la release qu'elle va gérer, le reste de la configuration
    à ses valeurs par défaut ; sans release, avec une release invalide, ou dans un dossier qui n'est pas vide, rien
    n'est créé.
    Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_035."""
    app_dir, bases = app
    known = BaseList(app_dir)
    with pytest.raises(ValueError, match="release"):
        known.create(bases / "sans-release", "")
    assert not (bases / "sans-release").exists()
    with pytest.raises(ValueError, match="release invalide"):
        known.create(bases / "mauvaise", "A;B")
    assert not (bases / "mauvaise").exists()
    (bases / "plein").mkdir()
    (bases / "plein" / "note.txt").write_text("x", encoding="utf-8")
    with pytest.raises(ValueError, match="pas vide"):
        known.create(bases / "plein", "A")
    assert [p.name for p in (bases / "plein").iterdir()] == ["note.txt"]
    (bases / "vide").mkdir()
    folder = known.create(bases / "vide", "B")
    assert known.folders == [folder]
    sql = NexusDatabase(bases / "vide" / DATABASE_NAME)
    config = Configuration(bases / "vide" / CONFIG_NAME, database=sql)
    assert config.get("release") == "B" and config.get("server_port") == 8000
    sql.close()


def test_a_base_must_be_outside_the_program_folder(app):
    """Une base ne peut être ni ajoutée ni créée dans le dossier de NEXUS-V ; un dossier sans base n'est pas ajouté.
    Exigences : NXV_CONF_REQ_016, NXV_CONF_REQ_034, NXV_CONF_REQ_053."""
    app_dir, bases = app
    known = BaseList(app_dir)
    with pytest.raises(ValueError, match="hors du dossier de NEXUS-V"):
        known.create(app_dir / "base", "A")
    with pytest.raises(ValueError, match="hors du dossier de NEXUS-V"):
        known.add(make_base(app_dir / "dedans"))
    (bases / "autre").mkdir()
    with pytest.raises(ValueError, match="ne contient pas de base"):
        known.add(bases / "autre")
    with pytest.raises(ValueError, match="introuvable"):
        known.add(bases / "absent")
    assert known.folders == [] and not (app_dir / LIST_NAME).exists()


def test_the_server_opens_the_last_base_or_none(server):
    """Au démarrage, le serveur rouvre la dernière base ouverte ; sans base connue, ou quand elle est introuvable, la
    base reste fermée et seules les adresses de la base et de la liste des bases sont servies.
    Exigences : NXV_CONF_REQ_036, NXV_CONF_REQ_025."""
    app_dir, bases = server
    assert serveur.pending["action"] == ouverture.NONE and serveur.base_info()["state"]["name"] == ""
    assert serveur.is_base_route("/api/bases") and serveur.is_base_route("/api/bases/open")
    assert not serveur.is_base_route("/api/files")
    serveur.open_base(bases / "absente")
    assert serveur.pending["action"] == ouverture.MISSING and "introuvable" in serveur.pending["reason"]
    assert not (bases / "absente").exists()
    serveur.open_base(make_base(bases / "release-A"))
    assert serveur.pending is None and serveur.base_info()["state"]["name"] == "release-A"
    # Les fichiers importés vont dans le dossier fichiers-references de la base (« . » par défaut).
    assert serveur.files_dir == (bases / "release-A" / STORAGE_FOLDER).resolve()
    assert serveur.ClosedBaseSettings(None).get("server_port") == 8000


def test_a_new_base_of_the_command_line_needs_its_release(server):
    """Avec --base, une base neuve n'est créée qu'avec sa release (--release) ; sans elle, rien n'est créé. Une base
    existante s'ouvre sans --release.
    Exigences : NXV_CONF_REQ_034, NXV_CONF_REQ_028."""
    _, bases = server
    with pytest.raises(ValueError, match="--release"):
        serveur.open_base(bases / "essai", create=True)
    assert not (bases / "essai").exists() and serveur.pending["action"] == ouverture.NONE
    serveur.open_base(bases / "essai", create=True, release="B")
    assert serveur.pending is None and serveur.configuration.get("release") == "B"
    serveur.sql.close()
    serveur.open_base(make_base(bases / "release-A"), create=True)
    assert serveur.pending is None and serveur.configuration.get("release") == "A"


def test_a_base_without_release_refuses_imports_and_checks(monkeypatch):
    """Une base sans release refuse tout import et toute vérification avant import, avec un message qui demande de
    régler la release dans la configuration ; les autres adresses sont servies.
    Exigence : NXV_CONF_REQ_061."""
    def refused(path, release):
        sent = []
        monkeypatch.setattr(serveur, "configuration", SimpleNamespace(get=lambda name, default=None: release))
        handler = SimpleNamespace(send_text_error=lambda status, text: sent.append((status, text)))
        return serveur.Handler.release_missing(handler, path), sent
    for path in ("/api/requirements/analyse", "/api/requirements/import", "/api/plans/load", "/api/justifs/load",
                 "/api/check/plans", "/api/check/requirements"):
        answer, sent = refused(path, "")
        assert answer and sent == [(400, serveur.NO_RELEASE)], path
        assert refused(path, "A") == (False, [])
    assert "Configuration > Général" in serveur.NO_RELEASE
    assert refused("/api/config", "") == (False, []) and refused("/api/files", "") == (False, [])


def test_the_menu_adds_creates_opens_and_removes_bases(server):
    """Le menu des bases ajoute une base existante, en crée une, ouvre une base de la liste et en retire une, sans
    supprimer ses fichiers ; la base ouverte ne peut pas être retirée, une base introuvable ne s'ouvre pas. Chaque
    changement est écrit au journal du programme, et chaque base note sa fermeture et son ouverture.
    Exigences : NXV_CONF_REQ_035, NXV_CONF_REQ_025, NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_005."""
    app_dir, bases = server
    a = make_base(bases / "release-A")
    answer = serveur.base_request("add", {"folder": str(a)})
    assert answer["current"] == str(a.resolve()) and answer["base"]["state"]["name"] == "release-A"
    answer = serveur.base_request("create", {"folder": str(bases / "release-B"), "release": "B"})
    assert answer["current"] == str((bases / "release-B").resolve())
    assert serveur.configuration.get("release") == "B"
    assert [e["name"] for e in answer["bases"]] == ["release-A", "release-B"]
    assert serveur.known_bases.last == answer["current"]
    with pytest.raises(ValueError, match="base ouverte"):
        serveur.base_request("remove", {"folder": answer["current"]})
    serveur.base_request("open", {"folder": str(a)})
    assert serveur.pending is None and serveur.base_dir == a.resolve()
    answer = serveur.base_request("remove", {"folder": str(bases / "release-B")})
    assert [e["name"] for e in answer["bases"]] == ["release-A"] and (bases / "release-B" / DATABASE_NAME).is_file()
    with pytest.raises(ValueError, match="de la liste"):
        serveur.base_request("open", {"folder": str(bases / "release-B")})
    program = program_journal(app_dir)
    assert f"| BASES    | base ajoutée à la liste : {a.resolve()}" in program
    assert f"| BASES    | base créée : {(bases / 'release-B').resolve()} (release B)" in program
    assert f"| BASES    | changement de base : {(bases / 'release-B').resolve()} → {a.resolve()} (ouverte)" in program
    assert f"| BASES    | base retirée de la liste, ses fichiers gardés : {(bases / 'release-B').resolve()}" in program
    base_b = (bases / "release-B" / journal.LOG_NAME).read_text(encoding="utf-8")
    assert "| BASE     | ouverture : programme" in base_b and base_b.rstrip().endswith("| BASE     | fermeture")
    assert "BASES" not in base_b and "SERVEUR" not in base_b


def test_a_new_base_is_proposed_as_base_project_release(server):
    """Sans dossier choisi, la nouvelle base est créée dans base-<projet>-<release>, à côté de la base ouverte ; les
    parties vides sont omises et les caractères interdits dans un nom de dossier remplacés. /api/base donne aussi le
    dossier du programme, par lequel l'installeur reconnaît un NEXUS-V en marche.
    Exigences : NXV_CONF_REQ_034, NXV_CONF_REQ_027, NXV_INSTALL_REQ_004."""
    app_dir, bases = server
    assert default_name("Projet X", "A") == "base-Projet X-A" and default_name("", " B ") == "base-B"
    assert default_name("a/b", "1:2") == "base-a-b-1-2" and default_name(None, "") == "base"
    assert serveur.base_info()["app_dir"] == str(app_dir)
    serveur.base_request("add", {"folder": str(make_base(bases / "release-A"))})
    answer = serveur.base_request("create", {"folder": "", "release": "B", "project": "Suivi"})
    assert answer["current"] == str((bases / "base-Suivi-B").resolve())
    assert serveur.configuration.get("release") == "B"


def test_a_missing_base_of_the_list_does_not_close_the_open_one(server):
    """Une base de la liste devenue introuvable est signalée, et la base ouverte le reste.
    Exigence : NXV_CONF_REQ_036."""
    app_dir, bases = server
    serveur.base_request("add", {"folder": str(make_base(bases / "release-A"))})
    gone = make_base(bases / "release-B")
    serveur.known_bases.add(gone)
    (gone / DATABASE_NAME).unlink()
    with pytest.raises(ValueError, match="introuvable"):
        serveur.base_request("open", {"folder": str(gone)})
    assert serveur.pending is None and serveur.base_dir == (bases / "release-A").resolve()


def test_the_change_is_refused_during_an_import_or_a_verification(server):
    """Le changement de base est refusé pendant un import ou une vérification, avant toute création ; il attend la fin
    d'une autre requête, et une requête arrivée pendant le changement attend qu'il soit fini.
    Exigence : NXV_CONF_REQ_035."""
    app_dir, bases = server
    serveur.base_request("add", {"folder": str(make_base(bases / "release-A"))})
    assert serveur.BaseActivity.kind("POST", "/api/stdhl/import") == "import"
    assert serveur.BaseActivity.kind("GET", "/api/verification") == "vérification"
    assert serveur.BaseActivity.kind("POST", "/api/check/stdhl") == "vérification"
    assert serveur.BaseActivity.kind("GET", "/api/files") == ""
    for kind, cause in (("import", "un import en cours"), ("vérification", "une vérification en cours")):
        with serveur.ACTIVITY.use(kind):
            with pytest.raises(ValueError, match=cause):
                serveur.base_request("create", {"folder": str(bases / "release-B"), "release": "B"})
    assert not (bases / "release-B").exists() and serveur.base_dir == (bases / "release-A").resolve()
    # Une lecture en cours : le changement attend sa fin.
    reading, finished = threading.Event(), []

    def read():
        with serveur.ACTIVITY.use(""):
            reading.set()
            finished.append(serveur.base_dir)
    with serveur.ACTIVITY.use(""):
        worker = threading.Thread(target=lambda: serveur.base_request(
            "create", {"folder": str(bases / "release-B"), "release": "B"}))
        worker.start()
        worker.join(0.3)
        assert worker.is_alive()   # le changement attend la lecture en cours
    worker.join(10)
    assert serveur.base_dir == (bases / "release-B").resolve()
    read()
    assert reading.is_set() and finished == [(bases / "release-B").resolve()]


def test_a_base_to_migrate_is_kept_as_the_last_one(server, migration_1_6):
    """Une base à migrer, choisie dans la liste, reste fermée jusqu'à l'accord de l'utilisateur ; elle est retenue
    comme dernière base, pour être proposée de nouveau au démarrage.
    Exigences : NXV_CONF_REQ_025, NXV_CONF_REQ_026."""
    import sqlite3
    from contextlib import closing
    app_dir, bases = server
    old = make_base(bases / "ancienne")
    with closing(sqlite3.connect(old / DATABASE_NAME)) as db, db:
        db.execute("UPDATE meta SET value = '1.6' WHERE key = 'schema_version'")
    answer = serveur.base_request("add", {"folder": str(old)})
    assert answer["base"]["state"]["action"] == ouverture.MIGRATE and answer["current"] == ""
    assert serveur.known_bases.last == str(old.resolve())
    assert "(à migrer)" in program_journal(app_dir)
