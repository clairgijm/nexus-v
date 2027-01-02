#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de programme/donnees/journal.py : le journal du programme (nexus-v.log) et celui de la base ouverte (base.log),
chaque entrée dans le journal de sa catégorie, découpés en tranches, et fusionnés pour la page Journal.
Exigences : NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_003, NXV_JOURNAL_REQ_004, NXV_JOURNAL_REQ_005.
"""
import logging

import pytest

from donnees import journal


@pytest.fixture
def folders(tmp_path):
    """Le dossier de NEXUS-V et celui d'une base, chacun avec son journal ouvert ; les deux sont fermés ensuite."""
    program, base = tmp_path / "nexus-v", tmp_path / "release-A"
    program.mkdir()
    base.mkdir()
    journal.open_program_journal(program)
    journal.open_journal(base)
    yield program, base
    journal.close_all()


def lines(path):
    """Les lignes d'un journal ; aucune quand il n'existe pas."""
    return path.read_text(encoding="utf-8").splitlines() if path.exists() else []


def test_each_entry_goes_to_the_journal_of_its_category(folders):
    """Les catégories du programme (INSTALLATION, SERVEUR, BASES) vont à nexus-v.log, jamais au journal de la base ;
    les autres vont à base.log, dans le dossier de la base.
    Exigences : NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_005, NXV_JOURNAL_REQ_006."""
    program, base = folders
    journal.info("SERVEUR", "démarrage : programme 1.7.0, port 8001")
    journal.info("BASES", "base ajoutée : release-A")
    journal.info("IMPORT", "Exigences T1.docx importé")
    journal.refus("IMPORT", "STDHL S1.xlsx rejeté : colonne manquante")
    program_lines, base_lines = lines(program / journal.PROGRAM_LOG_NAME), lines(base / journal.LOG_NAME)
    assert [line.split(" | ")[2].strip() for line in program_lines] == ["SERVEUR", "BASES"]
    assert [line.split(" | ")[1:3] for line in base_lines] == [["INFO  ", "IMPORT  "], ["REFUS ", "IMPORT  "]]
    assert not any(category in line for line in base_lines for category in journal.PROGRAM_CATEGORIES)


def test_without_an_open_base_everything_goes_to_the_program_journal(folders):
    """Une base fermée n'a plus rien dans son journal : une erreur survenue sans base ouverte va au journal du
    programme, sous la catégorie SERVEUR, avec sa trace ; avec une base ouverte, elle va au journal de la base, sous la
    catégorie BASE.
    Exigences : NXV_GEN_REQ_015, NXV_JOURNAL_REQ_001, NXV_JOURNAL_REQ_006."""
    program, base = folders
    try:
        raise ZeroDivisionError("division by zero")
    except ZeroDivisionError:
        journal.unexpected("erreur inattendue : GET /api/files")
    journal.close_journal()
    try:
        raise KeyError("x")
    except KeyError:
        journal.unexpected("erreur inattendue : GET /api/base")
    journal.info("TABLE", "écrite sans base ouverte")
    base_text = (base / journal.LOG_NAME).read_text(encoding="utf-8")
    program_text = (program / journal.PROGRAM_LOG_NAME).read_text(encoding="utf-8")
    assert "| ERREUR | BASE     | erreur inattendue : GET /api/files" in base_text and "ZeroDivisionError" in base_text
    assert "/api/base" not in base_text and "TABLE" not in base_text
    assert "| ERREUR | SERVEUR  | erreur inattendue : GET /api/base" in program_text and "KeyError" in program_text
    assert "| TABLE    | écrite sans base ouverte" in program_text


def test_the_journal_page_merges_both_journals(folders, monkeypatch):
    """La page Journal reçoit les entrées des deux journaux, fusionnées, de la plus récente à la plus ancienne, chacune
    avec son journal : « NEXUS-V » ou le nom de la base ; un message de plusieurs lignes reste une seule entrée. À la
    même seconde, l'entrée du programme est la plus ancienne.
    Exigence : NXV_JOURNAL_REQ_003."""
    program, base = folders
    (program / journal.PROGRAM_LOG_NAME).write_text(
        "2026-12-24 10:00:00 | INFO   | SERVEUR  | démarrage : programme 1.7.0\n"
        "2026-12-24 11:00:00 | INFO   | SERVEUR  | arrêt : programme 1.7.0\n", encoding="utf-8")
    (base / journal.LOG_NAME).write_text(
        "2026-12-24 10:00:00 | INFO   | BASE     | ouverture : programme 1.7.0\n"
        "2026-12-24 10:30:00 | INFO   | CONFIG   | configuration modifiée\n    release : A → B\n", encoding="utf-8")
    answer = journal.read_entries()
    assert answer["files"] == [str(program / journal.PROGRAM_LOG_NAME), str(base / journal.LOG_NAME)]
    assert [(e["journal"], e["date"][11:16], e["category"]) for e in answer["entries"]] == [
        ("NEXUS-V", "11:00", "SERVEUR"), ("release-A", "10:30", "CONFIG"), ("release-A", "10:00", "BASE"),
        ("NEXUS-V", "10:00", "SERVEUR")]
    assert answer["entries"][1]["message"] == "configuration modifiée\nrelease : A → B"
    assert not answer["truncated"]
    limited = journal.read_entries(limit=3)
    assert len(limited["entries"]) == 3 and limited["truncated"]
    journal.close_journal()
    assert [e["journal"] for e in journal.read_entries()["entries"]] == ["NEXUS-V", "NEXUS-V"]


@pytest.mark.parametrize("category, file_name", [("SERVEUR", journal.PROGRAM_LOG_NAME), ("TABLE", journal.LOG_NAME)])
def test_each_journal_is_cut_into_slices(tmp_path, monkeypatch, category, file_name):
    """Chaque journal est découpé en tranches de MAX_BYTES ; les BACKUPS précédentes sont gardées, la plus ancienne
    est supprimée à la création d'une nouvelle.
    Exigence : NXV_JOURNAL_REQ_004."""
    monkeypatch.setattr(journal, "MAX_BYTES", 200)
    journal.open_program_journal(tmp_path)
    journal.open_journal(tmp_path)
    try:
        for k in range(40):
            journal.info(category, f"entrée {k:02d} " + "x" * 100)
    finally:
        journal.close_all()
    slices = sorted(p.name for p in tmp_path.iterdir() if p.name.startswith(file_name))
    assert slices == [file_name] + [f"{file_name}.{k}" for k in range(1, journal.BACKUPS + 1)]
    assert all(p.stat().st_size <= 200 for p in tmp_path.iterdir() if p.name.startswith(file_name))
    assert "entrée 39" in (tmp_path / file_name).read_text(encoding="utf-8")
    assert not logging.getLogger("nexus-v.journal").handlers


def test_the_journal_of_a_new_base_creates_its_folder(tmp_path):
    """Le journal d'une base neuve est ouvert avant la base : son dossier est créé s'il n'existe pas encore.
    Exigence : NXV_JOURNAL_REQ_001."""
    folder = tmp_path / "bases" / "release-B"
    journal.open_journal(folder)
    try:
        journal.info("BASE", "ouverture")
    finally:
        journal.close_all()
    assert "| BASE     | ouverture" in (folder / journal.LOG_NAME).read_text(encoding="utf-8")
