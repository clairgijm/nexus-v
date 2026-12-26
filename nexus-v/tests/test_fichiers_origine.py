#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests du choix des fichiers à importer et de leur fichier d'origine côté serveur (serveur.py) : fenêtre de choix des
fichiers du système, chemins que la page peut lire, chemin envoyé à l'import. Le serveur n'est pas lancé et la fenêtre
est remplacée par une fausse. Ce que montre la page (pastilles, bandeau, fenêtre de mise à jour, page Fichiers) est
vérifié par démonstration.
Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_071, NXV_IMPORT_REQ_074."""
import sys
import types

import pytest

import serveur


@pytest.fixture
def server_files(chain, monkeypatch):
    """Le serveur travaille sur les fichiers de la chaîne, sans chemin choisi."""
    monkeypatch.setattr(serveur, "database", chain.files, raising=False)
    monkeypatch.setattr(serveur, "CHOSEN_SOURCES", set())
    return chain.files


@pytest.fixture
def dialog(monkeypatch):
    """Une fausse fenêtre de choix des fichiers : elle renvoie les chemins de `dialog.answer` et note ce qui lui est
    demandé."""
    seen = types.SimpleNamespace(answer=(), calls=[])

    class Root:
        def withdraw(self): pass
        def attributes(self, *args): pass
        def destroy(self): pass

    def many(**options):
        seen.calls.append(("plusieurs", options))
        return seen.answer

    def one(**options):
        seen.calls.append(("un", options))
        return seen.answer[0] if seen.answer else ""
    filedialog = types.SimpleNamespace(askopenfilenames=many, askopenfilename=one)
    tkinter = types.ModuleType("tkinter")
    tkinter.Tk = Root
    tkinter.filedialog = filedialog
    monkeypatch.setitem(sys.modules, "tkinter", tkinter)
    monkeypatch.setitem(sys.modules, "tkinter.filedialog", filedialog)
    return seen


def test_the_chooser_opens_with_the_type_of_the_box(server_files, dialog, tmp_path):
    """Un clic sur une boîte ouvre la fenêtre de choix des fichiers du système avec le type de fichier de la boîte ;
    les fichiers choisis reviennent avec leur chemin complet, que la page peut ensuite lire.
    Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_071."""
    first, second = tmp_path / "tome1.xlsx", tmp_path / "tome2.xlsx"
    first.write_bytes(b"12345")
    second.write_bytes(b"1")
    dialog.answer = (str(first), str(second))
    assert serveur.choose_files("requirements") == [
        {"name": "tome1.xlsx", "path": str(first), "size": 5}, {"name": "tome2.xlsx", "path": str(second), "size": 1}]
    how, options = dialog.calls[-1]
    assert how == "plusieurs" and "Exigences" in options["title"]
    assert options["filetypes"][0][1] == "*.xlsx *.xlsm"
    assert serveur.readable_source(str(first)) and serveur.readable_source(str(second))


def test_a_single_file_can_be_chosen_and_cancelling_chooses_nothing(server_files, dialog, tmp_path):
    """Pour retrouver un fichier introuvable, la fenêtre n'en choisit qu'un ; annulée, elle ne choisit rien.
    Exigences : NXV_IMPORT_REQ_071, NXV_IMPORT_REQ_074."""
    path = tmp_path / "fiche.robot"
    path.write_bytes(b"x")
    dialog.answer = (str(path),)
    assert [f["path"] for f in serveur.choose_files("robot", multiple=False)] == [str(path)]
    assert dialog.calls[-1][0] == "un" and dialog.calls[-1][1]["filetypes"][0][1] == "*.robot"
    dialog.answer = ()
    assert serveur.choose_files("xml") == []


def test_the_page_reads_only_chosen_or_imported_paths(server_files, tmp_path):
    """La page ne lit que les chemins choisis dans la fenêtre de choix des fichiers ou ceux des fichiers d'origine des
    fichiers importés ; à l'import, tout autre chemin est ignoré (chemin inconnu).
    Exigences : NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_071, NXV_IMPORT_REQ_074."""
    chosen, imported, other = (str(tmp_path / n) for n in ("choisi.docx", "importe.docx", "autre.docx"))
    serveur.CHOSEN_SOURCES.add(chosen)
    with server_files.importing_from(imported):
        server_files.add("plan", "importe.docx", b"x")
    assert serveur.readable_source(chosen) and serveur.readable_source(imported)
    assert not serveur.readable_source(other) and not serveur.readable_source("")
    assert serveur.Handler.source_of({"path": chosen}) == chosen
    assert serveur.Handler.source_of({"path": other}) == ""
    assert serveur.Handler.source_of({}) == ""
