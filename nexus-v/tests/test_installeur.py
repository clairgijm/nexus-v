#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de l'installeur (installer/installeur.py), sans fenêtre : nouvelle installation avec sa première base hors
du dossier de NEXUS-V, mise à jour limitée au programme (les bases ne sont pas touchées), sauvegarde du programme et
retour arrière automatique en cas d'échec, retour à une sauvegarde, essai sans rien modifier, refus d'un dossier
d'avant la 1.7, journal du programme. L'installeur lit une livraison préparée dans un dossier (comme lancé hors
archive) ; aucun port n'est sondé.
Exigences : NXV_INSTALL_REQ_004, NXV_INSTALL_REQ_011, NXV_INSTALL_REQ_015, NXV_INSTALL_REQ_016,
NXV_INSTALL_REQ_018, NXV_INSTALL_REQ_020, NXV_INSTALL_REQ_022, NXV_INSTALL_REQ_032.
"""
import importlib
import json
import shutil
import zipfile
from pathlib import Path

import pytest

from donnees import bases
from donnees.nexus_db import CONFIG_NAME, DATABASE_NAME, PROGRAM_VERSION, SCHEMA_VERSION

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def delivery(tmp_path_factory):
    """Une livraison dans un dossier, comme l'archive de l'installeur : le programme, nexus-v.py, la documentation,
    les fichiers d'exemple et livraison.json."""
    folder = tmp_path_factory.mktemp("livraison")
    shutil.copytree(ROOT / "programme", folder / "nexus-v" / "programme",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    shutil.copy2(ROOT / "nexus-v.py", folder / "nexus-v" / "nexus-v.py")
    (folder / "nexus-v" / "programme" / "commit.txt").write_text("abc1234 (branche main)\n", encoding="utf-8")
    (folder / "documentation").mkdir()
    (folder / "documentation" / "manuel.txt").write_text("manuel", encoding="utf-8")
    (folder / "base-test").mkdir()
    (folder / "base-test" / "exemple.txt").write_text("exemple", encoding="utf-8")
    (folder / "livraison.json").write_text(json.dumps({"version": SCHEMA_VERSION, "programme": PROGRAM_VERSION,
                                                       "commit": "abc1234 (branche main)", "date": "24/12/2026"}),
                                           encoding="utf-8")
    return folder


@pytest.fixture
def inst(delivery, monkeypatch):
    """Le module de l'installeur, qui lit la livraison préparée ; aucun NEXUS-V n'est vu en marche."""
    monkeypatch.syspath_prepend(str(ROOT / "installer"))
    module = importlib.import_module("installeur")
    monkeypatch.setattr(module, "ARCHIVE", delivery)
    monkeypatch.setattr(module, "running_servers", lambda: [])
    return module


def run(inst, target, **options):
    """Lance l'installeur sur `target` ; renvoie son compte rendu et les messages."""
    events = []
    done = inst.Installer(target, lambda *a: events.append(a), **options).run()
    return done, events


def install(inst, target, base, release="A", **options):
    """Une nouvelle installation, avec sa première base dans `base`."""
    events = []
    done = inst.Installer(target, lambda *a: events.append(a), base_folder=base, release=release,
                          **options).run()
    return done, events


def tree(folder):
    """{chemin relatif: contenu} des fichiers d'un dossier, sans les fichiers compilés."""
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts}


def blocking(found):
    """Les libellés des contrôles bloquants."""
    return [label for label, state, _ in found if state == "bloquant"]


def test_a_new_installation_creates_its_first_base_outside_nexus_v(inst, tmp_path):
    """La nouvelle installation pose le programme, puis crée la première base, vide, avec sa release, dans le dossier
    choisi hors de NEXUS-V, et l'inscrit dans bases.json comme dernière ouverte ; aucune base dans NEXUS-V.
    Exigences : NXV_INSTALL_REQ_016, NXV_INSTALL_REQ_032."""
    target, base = tmp_path / "nexus-v", tmp_path / "base-projet-A"
    done, _ = install(inst, target, base)
    assert (target / "nexus-v.py").is_file() and (target / "programme" / "serveur.py").is_file()
    assert done["base"] == str(base.resolve()) and not done["update"] and done["backup"] is None
    assert (base / DATABASE_NAME).is_file() and (base / CONFIG_NAME).is_file()
    assert json.loads((base / CONFIG_NAME).read_text(encoding="utf-8"))["general"]["release"] == "A"
    known = json.loads((target / "bases.json").read_text(encoding="utf-8"))
    assert known["bases"] == [str(base.resolve())] and known["derniere"] == str(base.resolve())
    assert not (target / "fichiers-references").exists()
    assert (target / "documentation" / "manuel.txt").is_file() and not (target / "base-test").exists()


def test_the_first_base_is_proposed_next_to_nexus_v(inst, tmp_path):
    """Le dossier proposé est base-<projet>-<release> à côté du dossier de NEXUS-V, sans les parties vides, le même
    nom que celui du menu des bases.
    Exigences : NXV_CONF_REQ_024, NXV_INSTALL_REQ_016."""
    target = tmp_path / "nexus-v"
    assert inst.default_base_folder(target, "Projet X", "A") == tmp_path.resolve() / "base-Projet X-A"
    assert inst.default_base_folder(target, "", "A") == tmp_path.resolve() / "base-A"
    assert inst.default_base_folder(target, "a/b", "1:2").name == "base-a-b-1-2"
    for project, release in (("Projet X", "A"), ("", "A"), ("a/b", "1:2"), ("", "")):
        assert inst.default_base_folder(target, project, release).name == bases.default_name(project, release)


@pytest.mark.parametrize("where", ["dedans", "pas vide", "sans release"])
def test_a_wrong_first_base_stops_the_installation(inst, tmp_path, where):
    """Une première base dans le dossier de NEXUS-V, dans un dossier qui n'est pas vide, ou sans release, bloque les
    contrôles, et l'installeur refuse sans rien écrire.
    Exigences : NXV_CONF_REQ_016, NXV_INSTALL_REQ_005, NXV_INSTALL_REQ_016."""
    target = tmp_path / "nexus-v"
    base = target / "base" if where == "dedans" else tmp_path / "base"
    if where == "pas vide":
        base.mkdir()
        (base / "autre.txt").write_text("x", encoding="utf-8")
    release = "" if where == "sans release" else "A"
    found = inst.checks(target, base_folder=base, release=release)
    assert blocking(found) == (["Release"] if where == "sans release" else ["Dossier de la base"])
    with pytest.raises(RuntimeError, match="rien n'a été changé"):
        install(inst, target, base, release=release)
    assert not (target / "programme").exists() and not (target / "bases.json").exists()


def test_an_update_replaces_only_the_program(inst, tmp_path):
    """La mise à jour sauvegarde le programme (programme, nexus-v.py, bases.json), le remplace, et ne touche à aucune
    base : ni à son dossier, ni à la liste des bases.
    Exigences : NXV_INSTALL_REQ_011, NXV_INSTALL_REQ_032."""
    target, base = tmp_path / "nexus-v", tmp_path / "base-A"
    install(inst, target, base)
    (target / "programme" / "metier" / "regles.py").write_bytes("# modifié sur le poste\n".encode("utf-8"))
    before_base, before_list = tree(base), (target / "bases.json").read_bytes()
    done, _ = run(inst, target)
    assert done["update"] and done["base"] is None
    assert tree(base) == before_base and (target / "bases.json").read_bytes() == before_list
    rules = Path("programme") / "metier" / "regles.py"
    assert (target / rules).read_bytes() == (ROOT / rules).read_bytes()
    with zipfile.ZipFile(done["backup"]) as z:
        names = z.namelist()
        assert z.read("programme/metier/regles.py") == "# modifié sur le poste\n".encode("utf-8")
    assert {"nexus-v.py", "bases.json", "sauvegarde.json"} <= set(names)
    assert not [n for n in names if n.endswith(".db") or n.startswith("base/")]
    assert done["backup"].parent == target / "sauvegardes"


def test_a_failed_update_puts_the_program_back(inst, tmp_path, monkeypatch):
    """Un échec pendant l'installation du programme remet la sauvegarde : le programme est tel qu'avant.
    Exigence : NXV_INSTALL_REQ_015."""
    target = tmp_path / "nexus-v"
    install(inst, target, tmp_path / "base-A")
    before = tree(target / "programme")

    def broken(folder):
        (folder / "programme").mkdir(parents=True, exist_ok=True)
        (folder / "programme" / "a-moitie.py").write_text("", encoding="utf-8")
        raise OSError("disque plein")
    monkeypatch.setattr(inst, "extract_payload", broken)
    with pytest.raises(RuntimeError, match="disque plein.*la sauvegarde a été remise"):
        run(inst, target)
    assert tree(target / "programme") == before
    assert not list(target.glob("programme.ancien-*"))


def test_a_trial_changes_nothing(inst, tmp_path):
    """L'essai fait les contrôles et la sauvegarde dans un dossier temporaire : rien n'est écrit, ni dans NEXUS-V, ni
    pour la première base.
    Exigence : NXV_INSTALL_REQ_020."""
    target, base = tmp_path / "nexus-v", tmp_path / "base-A"
    events = []
    done = inst.Installer(target, lambda *a: events.append(a), base_folder=base, release="A").run(dry=True)
    assert done["dry"] and not target.exists() and not base.exists()
    install(inst, target, base)
    before = tree(target)
    done = inst.Installer(target, lambda *a: events.append(a)).run(dry=True)
    assert done["dry"] and tree(target) == before


def test_a_folder_from_before_1_7_is_refused(inst, tmp_path):
    """Un dossier dont la base est encore dans NEXUS-V (fichiers-references/base, avant la 1.7) ne se met pas à
    jour : les contrôles le bloquent et l'installeur refuse sans rien changer.
    Exigence : NXV_INSTALL_REQ_032."""
    target = tmp_path / "nexus-v"
    (target / "fichiers-references" / "base").mkdir(parents=True)
    (target / "nexus-v.py").write_text("", encoding="utf-8")
    assert blocking(inst.checks(target)) == ["Versions"]
    with pytest.raises(RuntimeError, match="avant la 1.7.*rien n'a été changé"):
        run(inst, target)
    assert not (target / "programme").exists()


def test_a_running_nexus_v_blocks_the_installation(inst, tmp_path, monkeypatch):
    """Un NEXUS-V en marche depuis ce dossier bloque les contrôles ; un autre NEXUS-V ne bloque pas.
    Exigence : NXV_INSTALL_REQ_004."""
    target, other = tmp_path / "nexus-v", tmp_path / "autre"
    install(inst, target, tmp_path / "base-A")
    monkeypatch.setattr(inst, "running_servers", lambda: [(8042, str(other))])
    assert "NEXUS-V arrêté" not in blocking(inst.checks(target))
    monkeypatch.setattr(inst, "running_servers", lambda: [(8042, str(other)), (8043, str(target))])
    found = {label: detail for label, _, detail in inst.checks(target)}
    assert "NEXUS-V arrêté" in blocking(inst.checks(target)) and "8043" in found["NEXUS-V arrêté"]


def test_going_back_restores_the_program_and_saves_the_current_one(inst, tmp_path):
    """Revenir à une sauvegarde remet son programme, après avoir sauvegardé le programme actuel ; noté au journal.
    Exigences : NXV_INSTALL_REQ_018, NXV_INSTALL_REQ_022."""
    target = tmp_path / "nexus-v"
    install(inst, target, tmp_path / "base-A")
    (target / "programme" / "metier" / "regles.py").write_text("# ancien\n", encoding="utf-8")
    done, _ = run(inst, target)
    current = inst.go_back(target, done["backup"], lambda *a: None)
    assert (target / "programme" / "metier" / "regles.py").read_text(encoding="utf-8") == "# ancien\n"
    with zipfile.ZipFile(current) as z:
        assert z.read("programme/metier/regles.py") == (ROOT / "programme" / "metier" / "regles.py").read_bytes()
    assert [f for f, _ in inst.backups(target)][0] in (current, done["backup"])
    assert f"retour à la sauvegarde {done['backup'].name}" in (target / "nexus-v.log").read_text(encoding="utf-8")


def test_each_installation_is_written_in_the_program_journal(inst, tmp_path):
    """L'installation et la mise à jour sont notées dans le journal du programme (nexus-v.log du dossier de NEXUS-V),
    catégorie INSTALLATION : versions, fichiers touchés, première base, sauvegarde.
    Exigence : NXV_INSTALL_REQ_018."""
    target, base = tmp_path / "nexus-v", tmp_path / "base-A"
    install(inst, target, base)
    done, _ = run(inst, target)
    text = (target / "nexus-v.log").read_text(encoding="utf-8")
    heads = [line for line in text.splitlines() if not line.startswith(" ")]
    assert len(heads) == 2 and all(" | INFO   | INSTALLATION | " in line for line in heads)
    assert f"installation par l'installeur : programme {PROGRAM_VERSION}" in heads[0]
    assert f"mise à jour par l'installeur : programme {PROGRAM_VERSION}" in heads[1]
    assert f"première base créée : {base.resolve()} (release A)" in text
    assert f"sauvegardes/{done['backup'].name} : créé" in text
