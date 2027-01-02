#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de l'outil de construction (installer/construire_installeur.py) : arrêt quand un test unitaire échoue, et
contenu de la livraison. Ni git, ni la vraie suite de tests, ni les fenêtres de la note ne sont lancés.
Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_033, NXV_CONC_REQ_035, NXV_LIVR_REQ_002, NXV_LIVR_REQ_011,
NXV_LIVR_REQ_012, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016."""
import importlib
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from couverture import COUNTS_NAME, REPORT_NAME, WORKBOOK
from couverture_code import SURVEY_NAME
from donnees.nexus_db import PROGRAM_VERSION, SCHEMA_VERSION

INSTALLER = Path(__file__).resolve().parent.parent / "installer"
FAILING = "FAILED tests/metier/test_a.py::test_un - assert 1 == 2\n1 failed, 3 passed in 0.10s\n"
# Le relevé des couvertures écrit par la suite : exigences, et code par couche.
SURVEY = {"requirements": {"to_verify": 4, "covered": 3, "partially_covered": 0, "failed": 0, "not_covered": 1},
          "code": {"measured": "2026-12-24", "tool": "coverage 7.10.7, pytest-cov 7.0.0", "files": 2,
                   "statements": 100, "lines": 81.2, "branches": 76.6,
                   "layers": [{"layer": "business_rules", "label": "Règles métier", "objective": 80, "files": 1,
                               "statements": 60, "lines": 95.0, "branches": 90.0},
                              {"layer": "server_and_launch", "label": "Serveur et lancement", "objective": None,
                               "files": 1, "statements": 40, "lines": 60.5, "branches": 56.4}]}}


@pytest.fixture
def builder(tmp_path, monkeypatch):
    """Le constructeur, dont tout ce qu'il écrit va dans un dossier temporaire."""
    monkeypatch.syspath_prepend(str(INSTALLER))
    module = importlib.import_module("construire_installeur")
    python = tmp_path / "python.exe"
    python.touch()
    monkeypatch.setattr(module, "TEST_PYTHONS", (tmp_path / "absent.exe", python))
    monkeypatch.setattr(module, "OUT", tmp_path / "livraison")
    monkeypatch.setattr(module, "REPORTS", tmp_path / "rapports-de-tests")
    monkeypatch.setattr(module, "JOURNALS", tmp_path / "journaux-de-construction")
    monkeypatch.setattr(module, "HISTORY", tmp_path / "couvertures-par-livraison.json")
    for name, folder in (("DOCS", "documentation"), ("TESTS", "base-test")):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "exemple.txt").write_text("contenu", encoding="utf-8")
        monkeypatch.setattr(module, name, tmp_path / folder)
    return module


@pytest.fixture
def suite(builder, monkeypatch):
    """Remplace le lancement de la suite : suite(code, sortie, erreurs, preuves) règle son résultat et renvoie les
    appels."""
    def prepare(code, stdout="", stderr="", proofs=(*builder.PROOFS, builder.COUNTS, builder.SURVEY)):
        calls = []

        class Process:
            """La suite lancée : ses deux sorties, lues ligne par ligne, et son code de retour."""
            def __init__(self, command, **options):
                calls.append((command, options))
                folder = next(Path(a.partition("=")[2]) for a in command if a.startswith("--preuves="))
                for name in proofs:
                    text = ('{"Couverte": 3, "Non couverte": 1}' if name == builder.COUNTS
                            else json.dumps(SURVEY) if name == builder.SURVEY else f"preuve {name}")
                    (folder / name).write_text(text, encoding="utf-8")
                self.stdout, self.stderr = io.StringIO(stdout), io.StringIO(stderr)

            def __enter__(self):
                return self

            def __exit__(self, *error):
                return False

            @staticmethod
            def wait():
                return code
        monkeypatch.setattr(builder.subprocess, "Popen", Process)
        return calls
    return prepare


@pytest.fixture
def steps(builder, monkeypatch):
    """Les étapes de main qui précèdent l'écriture, remplacées ; renvoie l'ordre de leurs appels."""
    done = []
    monkeypatch.setattr(builder, "check_creation_file", lambda: done.append("configuration"))
    monkeypatch.setattr(builder, "check_committed", lambda: done.append("commits"))
    monkeypatch.setattr(builder, "git", lambda *args: pytest.fail("git ne doit pas être lancé"))
    return done


def test_a_successful_suite_lets_the_construction_go_on(builder, suite, monkeypatch):
    """Suite réussie : elle est lancée en entier, par le Python de .venv-tests, et la construction continue.
    Exigences : NXV_CONC_REQ_033, NXV_CONC_REQ_034, NXV_CONC_REQ_054."""
    monkeypatch.setenv("PYTEST_ADDOPTS", "-k rien")
    calls = suite(0, "....\n504 passed, 31 xfailed in 19.11s\n")
    assert list(builder.check_unit_tests("1.6, abc1234", trial=False)) == [*builder.PROOFS, builder.COUNTS,
                                                                           builder.SURVEY]
    (command, options), = calls
    assert command[:5] == [str(builder.TEST_PYTHONS[1]), "-m", "pytest", "-v", "--color=no"]
    assert command[5].startswith("--preuves=") and command[6:] == ["--livraison=1.6, abc1234"]
    assert options["cwd"] == builder.ROOT and "PYTEST_ADDOPTS" not in options["env"]
    assert options["env"]["PYTHONUNBUFFERED"] == "1"


VERBOSE = """collecting ... collected 20 items

tests/test_a.py::test_un PASSED                                          [  5%]
tests/test_a.py::test_deux[cas 1] FAILED                                 [ 10%]
""" + "".join(f"tests/test_b.py::test_{i} PASSED{' ' * 20}[{5 * i + 10:3d}%]\n" for i in range(1, 18)) + """\
tests/test_c.py::test_fin XFAIL (lot 7)                                  [100%]
FAILED tests/test_a.py::test_deux[cas 1] - assert 1 == 2
1 failed, 18 passed, 1 xfailed in 12.00s
"""


def test_the_progress_of_the_suite_is_shown(builder):
    """Pendant la suite : le nombre de tests à exécuter, chaque échec dès qu'il survient, et un relevé tous les 10 %
    avec les tests exécutés sur le total, les échecs et le temps écoulé ; la ligne de résumé ne compte pas.
    Exigence : NXV_LIVR_REQ_009."""
    seconds = iter(range(0, 1000, 3))
    progress = builder.Progress(clock=lambda: next(seconds))
    shown = [text for line in VERBOSE.splitlines() for _, text in progress.feed(line)]
    assert shown[:3] == ["  20 tests à exécuter", "  échec (FAILED) : tests/test_a.py::test_deux[cas 1]",
                         "  10 % : 2 tests sur 20, 1 en échec, 3 s"]
    assert len(shown) == 12 and shown[-1].startswith("  100 % : 20 tests sur 20, 1 en échec, ")
    assert builder.duration(65) == "1 min 05 s" and builder.duration(8.7) == "8 s"


def test_the_progress_is_shown_during_the_construction(builder, suite, monkeypatch):
    """La construction affiche l'avancement de la suite qu'elle lance.
    Exigence : NXV_LIVR_REQ_009."""
    suite(1, VERBOSE)
    shown = []
    monkeypatch.setattr(builder.log, "log", lambda level, text: shown.append(text))
    problem, _ = builder.run_unit_tests("1.6")
    assert shown[0] == "  20 tests à exécuter" and shown[-1].startswith("  100 % : 20 tests sur 20, 1 en échec")
    assert "tests/test_a.py::test_deux[cas 1] - assert 1 == 2" in problem


# Échec, interruption, erreur interne, mauvais appel, aucun test trouvé (codes de pytest).
@pytest.mark.parametrize("code", [1, 2, 3, 4, 5])
def test_an_unsuccessful_suite_stops_the_construction(builder, suite, code):
    """Tout autre résultat que la réussite arrête la construction.
    Exigences : NXV_CONC_REQ_033, NXV_LIVR_REQ_002, NXV_CONC_REQ_054."""
    suite(code, FAILING)
    with pytest.raises(SystemExit) as stopped:
        builder.check_unit_tests("1.6", trial=False)
    assert stopped.value.code == 1


@pytest.mark.parametrize("missing", [0, 1, 2, 3])
def test_a_delivery_without_its_proofs_is_stopped(builder, suite, missing):
    """Suite réussie, mais classeur de couverture, rapport d'exécution, nombres ou relevé des couvertures non écrits :
    la construction s'arrête.
    Exigences : NXV_CONC_REQ_028, NXV_GEN_REQ_024, NXV_LIVR_REQ_016."""
    names = [*builder.PROOFS, builder.COUNTS, builder.SURVEY]
    lost = names.pop(missing)
    suite(0, "504 passed", proofs=names)
    assert lost in builder.run_unit_tests("1.6")[0]
    with pytest.raises(SystemExit):
        builder.check_unit_tests("1.6", trial=False)


def test_the_proofs_are_those_the_suite_writes(builder):
    """Les noms des preuves sont les mêmes dans l'outil de construction et dans la suite.
    Exigence : NXV_CONC_REQ_028."""
    assert (*builder.PROOFS, builder.COUNTS, builder.SURVEY) == (WORKBOOK.name, REPORT_NAME, COUNTS_NAME,
                                                                SURVEY_NAME)


def test_the_program_version_is_the_base_version_and_a_revision(builder, monkeypatch, tmp_path):
    """La version du programme est celle de la base suivie d'un indice : 1.6.0, puis 1.6.1 ; sans indice, arrêt.
    Exigences : NXV_LIVR_REQ_001, NXV_LIVR_REQ_005."""
    assert builder.program_version(builder.schema_version()) == PROGRAM_VERSION
    assert re.fullmatch(re.escape(SCHEMA_VERSION) + r"\.\d+", PROGRAM_VERSION)
    monkeypatch.setattr(builder, "PROGRAM", tmp_path)
    (tmp_path / "donnees").mkdir()
    (tmp_path / "donnees" / "nexus_db.py").write_text("REVISION = 1\n", encoding="utf-8")
    assert builder.program_version("1.6") == "1.6.1"
    (tmp_path / "donnees" / "nexus_db.py").write_text("", encoding="utf-8")
    with pytest.raises(SystemExit):
        builder.program_version("1.6")


def test_the_release_note_gives_both_versions(builder):
    """La note de livraison donne la version du programme et celle de la base.
    Exigences : NXV_LIVR_REQ_005, NXV_LIVR_REQ_006."""
    info = {"version": "1.6.1", "base": "1.6", "head": "abc1234", "date": "20/12/2026", "previous": "1.6.0",
            "since": "0123456"}
    text = builder.note_livraison.compose(info, {}, [], False)
    assert text.startswith("NEXUS-V 1.6.1 — note de livraison\n")
    assert "\nVersion du programme : 1.6.1\nVersion de la base : 1.6\n" in text


def test_the_failed_tests_are_named(builder, suite):
    """Le message nomme chaque test en échec et donne le résultat de la suite. Exigence : NXV_CONC_REQ_033."""
    suite(1, "du texte avant\n" + FAILING)
    problem, _ = builder.run_unit_tests("1.6")
    assert "tests/metier/test_a.py::test_un" in problem and "1 failed, 3 passed" in problem
    assert "du texte avant" not in problem


def test_a_suite_that_does_not_start_gives_its_error(builder, suite):
    """Sans test en échec à nommer, le message donne l'erreur de Python. Exigence : NXV_CONC_REQ_033."""
    suite(1, "", "No module named pytest\n")
    assert "No module named pytest" in builder.run_unit_tests("1.6")[0]


def test_without_the_tests_environment_the_construction_stops(builder, suite, monkeypatch, tmp_path):
    """.venv-tests absent : la construction s'arrête en disant où trouver son installation.
    Exigences : NXV_CONC_REQ_033, NXV_CONC_REQ_034."""
    calls = suite(0)
    monkeypatch.setattr(builder, "TEST_PYTHONS", (tmp_path / "absent.exe",))
    assert "requirements.txt" in builder.run_unit_tests("1.6")[0]
    with pytest.raises(SystemExit):
        builder.check_unit_tests("1.6", trial=False)
    assert not calls


def test_a_delivery_is_stopped_before_anything_is_written(builder, suite, steps, monkeypatch):
    """Livraison : les commits sont contrôlés, puis les tests ; un échec arrête avant commit.txt et la note.
    Exigences : NXV_CONC_REQ_033, NXV_LIVR_REQ_002, NXV_CONC_REQ_054."""
    monkeypatch.setattr(builder, "commit_text", lambda: "abc1234 (branche main) — écrit le 20/12/2026 15:00")
    before = (builder.PROGRAM / "commit.txt").read_bytes() if (builder.PROGRAM / "commit.txt").exists() else None
    for name in ("release_note", "record_delivery", "record_prints", "record_coverages"):
        monkeypatch.setattr(builder, name, lambda *_, _name=name, **__: pytest.fail(f"{_name} appelé"))
    monkeypatch.setattr(sys, "argv", ["construire_installeur.py", "--oui"])
    suite(1, FAILING)
    with pytest.raises(SystemExit) as stopped:
        builder.main()
    assert stopped.value.code == 1
    assert steps == ["configuration", "commits"]
    assert not builder.OUT.exists()
    assert before == ((builder.PROGRAM / "commit.txt").read_bytes() if before is not None else None)
    journal, = builder.JOURNALS.iterdir()   # une construction arrêtée garde son journal, avec la cause
    assert journal.name == f"construction-{PROGRAM_VERSION}.log"
    text = journal.read_text(encoding="utf-8")
    assert f"Version du programme : {PROGRAM_VERSION}" in text and "tous les tests unitaires" not in text
    assert "FAILED tests/metier/test_a.py::test_un" in text
    assert text.rstrip().endswith(f"Construction arrêtée ; journal : {journal}")


def test_the_journal_lines_have_their_date_and_no_color(builder, monkeypatch, tmp_path):
    """Chaque ligne du journal est celle de la console, sans couleurs, précédée de la date et de l'heure ; les lignes
    écrites avant que le fichier soit connu y sont reprises.
    Exigence : NXV_LIVR_REQ_011."""
    monkeypatch.setattr(builder.JOURNAL, "lines", [])
    monkeypatch.setattr(builder.JOURNAL, "path", None)
    builder.log.info("avant")
    builder.JOURNAL.open(tmp_path / "j" / "construction.log")
    builder.log.warning("première\nseconde")
    monkeypatch.setattr(builder.JOURNAL, "path", None)
    lines = (tmp_path / "j" / "construction.log").read_text(encoding="utf-8").splitlines()
    stamp = r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d"
    assert re.fullmatch(stamp + r" \| INFO    \| avant", lines[0])
    assert re.fullmatch(stamp + r" \| WARNING \| première", lines[1])
    assert lines[2] == " " * 22 + " " * 7 + " | seconde"
    assert "\033" not in "".join(lines)


def test_the_journals_are_kept_by_version_and_left_out_of_the_commit_check(builder):
    """Le journal d'une livraison va dans le dossier des journaux, sous sa version ; celui d'un essai, avec son
    suffixe, dans le dossier de livraison, jamais commité. Le contrôle des commits ne les attend pas.
    Exigences : NXV_LIVR_REQ_011, NXV_LIVR_REQ_012."""
    assert builder.journal_path("1.6.2", trial=False) == builder.JOURNALS / "construction-1.6.2.log"
    assert builder.journal_path("1.6.2", trial=True) == builder.OUT / "construction-1.6.2-NON-LIVRABLE.log"
    assert ":(exclude)installer/journaux-de-construction" in builder.NOT_CHECKED


def test_a_stop_before_the_version_is_known_keeps_its_journal(builder, monkeypatch):
    """Une construction arrêtée avant de connaître la version garde aussi son journal.
    Exigences : NXV_LIVR_REQ_011, NXV_LIVR_REQ_029."""
    monkeypatch.setattr(sys, "argv", ["construire_installeur.py", "--oui"])
    monkeypatch.setattr(builder, "schema_version", lambda: builder.fail("SCHEMA_VERSION introuvable"))
    with pytest.raises(SystemExit):
        builder.main()
    journal, = builder.JOURNALS.iterdir()
    assert journal.name == "construction-version-inconnue.log"
    assert "SCHEMA_VERSION introuvable" in journal.read_text(encoding="utf-8")


def test_the_report_of_each_delivered_version_is_kept(builder):
    """Le rapport des tests d'une livraison est gardé sous le numéro de sa version ; ceux des autres versions restent,
    une nouvelle livraison de la même version remplace le sien.
    Exigence : NXV_LIVR_REQ_010."""
    builder.record_report("1.6.1", b"rapport 1.6.1")
    builder.record_report("1.6.2", b"premier rapport 1.6.2")
    builder.record_report("1.6.2", b"second rapport 1.6.2")
    assert {p.name: p.read_bytes() for p in builder.REPORTS.iterdir()} == {
        "rapport-des-tests-unitaires-1.6.1.html": b"rapport 1.6.1",
        "rapport-des-tests-unitaires-1.6.2.html": b"second rapport 1.6.2"}
    assert builder.REPORT in builder.PROOFS


def test_the_kept_reports_are_left_out_of_the_commit_check(builder):
    """Les rapports gardés sont écrits par le constructeur : le contrôle des commits ne les attend pas.
    Exigences : NXV_LIVR_REQ_002, NXV_LIVR_REQ_010."""
    assert ":(exclude)installer/rapports-de-tests" in builder.NOT_CHECKED


def test_the_tests_must_be_committed(builder, monkeypatch):
    """Les tests unitaires et leurs réglages font partie des fichiers à commiter avant une livraison.
    Exigences : NXV_LIVR_REQ_002, NXV_CONC_REQ_028."""
    asked = []
    monkeypatch.setattr(builder, "git", lambda *args: asked.extend(args) or " M tests/chain.py\n")
    with pytest.raises(SystemExit):
        builder.check_committed()
    assert {"tests", "pytest.ini", "programme", "installer"} <= set(asked)


def test_a_trial_goes_on_and_contains_no_unit_test(builder, suite, steps, monkeypatch):
    """Essai (--sans-git) : un échec est seulement signalé ; l'installeur contient les preuves, aucun test unitaire.
    Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_035, NXV_LIVR_REQ_002."""
    monkeypatch.setattr(sys, "argv", ["construire_installeur.py", "--sans-git", "--sans-note"])
    suite(1, FAILING)
    builder.main()
    target, journal = sorted(builder.OUT.iterdir(), key=lambda p: p.suffix != ".pyz")
    assert target.name == f"installeur-nexus-v-{PROGRAM_VERSION}-NON-LIVRABLE.pyz"
    assert journal.name == f"construction-{PROGRAM_VERSION}-NON-LIVRABLE.log"   # NXV_LIVR_REQ_011
    with zipfile.ZipFile(target) as archive:
        names = archive.namelist()
        delivery = json.loads(archive.read("livraison.json"))
        for name in builder.PROOFS:
            assert archive.read(f"documentation/tests/{name}").decode("utf-8") == f"preuve {name}"
            assert f"documentation/tests/{name}" in delivery["empreintes"]
        # Le journal livré s'arrête à l'assemblage ; le journal complet va jusqu'à la fin (NXV_LIVR_REQ_012).
        delivered = archive.read(f"documentation/tests/{builder.DELIVERED_JOURNAL}").decode("utf-8").replace("\r\n", "\n")
        assert f"documentation/tests/{builder.DELIVERED_JOURNAL}" in delivery["empreintes"]
    full = journal.read_text(encoding="utf-8")
    assert full.startswith(delivered) and "Journal joint à la livraison, arrêté ici" in delivered.splitlines()[-1]
    assert "Écriture de l'archive" not in delivered and "Écriture de l'archive" in full and "Terminé" in full
    assert delivery["docs"] == 2 + len(builder.PROOFS)
    assert (delivery["version"], delivery["programme"]) == (SCHEMA_VERSION, PROGRAM_VERSION)
    assert delivery["couverture"] == {"Couverte": 3, "Non couverte": 1}
    assert {"__main__.py", "nexus-v/nexus-v.py", "nexus-v/programme/metier/verification.py"} <= set(names)
    assert not [n for n in names if n.startswith(("tests/", "nexus-v/tests"))
                or any(word in n for word in ("pytest", ".venv", "conftest", "test_"))]
    assert not builder.REPORTS.exists()   # un essai n'est pas livré : son rapport n'est pas gardé (NXV_LIVR_REQ_010)
    assert not builder.JOURNALS.exists()   # ni son journal (NXV_LIVR_REQ_012)
    assert not builder.HISTORY.exists()   # ni ses couvertures (NXV_LIVR_REQ_016)
    assert "Couverture du code : 81,2 % des lignes, 76,6 % des branches" in full   # NXV_LIVR_REQ_015
    assert not [n for n in names if builder.SURVEY in n]   # le relevé n'est pas livré


def test_the_code_coverage_is_written_in_the_journal(builder, monkeypatch):
    """La construction écrit dans son journal les taux de la couverture du code, en tout et par couche, avec
    l'objectif ; une couverture non mesurée est signalée.
    Exigence : NXV_LIVR_REQ_031."""
    monkeypatch.setattr(builder.JOURNAL, "lines", [])
    monkeypatch.setattr(builder.JOURNAL, "path", None)
    builder.log_code_coverage(SURVEY)
    builder.log_code_coverage({"requirements": SURVEY["requirements"], "code": None})
    assert [line.split(" | ", 2)[2] for line in builder.JOURNAL.lines] == [
        "Couverture du code : 81,2 % des lignes, 76,6 % des branches",
        "  Règles métier : 95,0 % des lignes, 90,0 % des branches, objectif 80 %",
        "  Serveur et lancement : 60,5 % des lignes, 56,4 % des branches",
        "Couverture du code non mesurée (pytest-cov absent de .venv-tests ?)"]


def test_the_coverages_of_each_delivery_are_kept(builder):
    """Les couvertures d'une livraison sont ajoutées à l'historique après celles des précédentes ; une nouvelle
    livraison de la même version remplace la sienne ; une couverture du code absente est notée null.
    Exigence : NXV_LIVR_REQ_016."""
    builder.HISTORY.write_text(json.dumps({"_comment": ["gardé"], "deliveries": [
        {"version": "1.6.2", "commit": "aaa1111", "code": None}]}), encoding="utf-8")
    builder.record_coverages("1.6.3", "bbb2222 (branche main)", SURVEY)
    builder.record_coverages("1.6.4", "ccc3333 (branche main)", {"requirements": SURVEY["requirements"]})
    builder.record_coverages("1.6.3", "ddd4444 (branche main)", SURVEY)
    data = json.loads(builder.HISTORY.read_text(encoding="utf-8"))
    assert data["_comment"] == ["gardé"]
    assert [(d["version"], d["commit"]) for d in data["deliveries"]] == [
        ("1.6.2", "aaa1111"), ("1.6.4", "ccc3333"), ("1.6.3", "ddd4444")]
    assert data["deliveries"][1]["code"] is None
    assert data["deliveries"][2]["requirements"] == SURVEY["requirements"]
    assert data["deliveries"][2]["code"] == SURVEY["code"]
    assert re.fullmatch(r"\d{4}-\d\d-\d\d \d\d:\d\d", data["deliveries"][2]["tests_date"])


def test_the_history_of_the_coverages_is_left_out_of_the_commit_check(builder):
    """L'historique des couvertures est écrit par le constructeur : le contrôle des commits ne l'attend pas.
    Exigences : NXV_LIVR_REQ_002, NXV_LIVR_REQ_016."""
    assert ":(exclude)installer/couvertures-par-livraison.json" in builder.NOT_CHECKED
