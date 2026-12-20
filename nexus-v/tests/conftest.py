"""Ressources communes à tous les tests unitaires, et classeur de couverture des exigences écrit à la fin de la suite
complète (couverture.py). Exigence : NXV_CONC_REQ_033."""
import pytest

from chain import Chain
from couverture import (FAILED, GAP, PASSED, ROOT, SKIPPED, SPECIFICATION, UNTESTED, WORKBOOK, Coverage,
                        read_requirements)

COVERAGE = Coverage()


@pytest.fixture
def chain(tmp_path):
    """Une chaîne de traçabilité vide sur une base neuve, dans un dossier temporaire propre à chaque test."""
    made = Chain(tmp_path)
    yield made
    made.close()


def pytest_collection_finish(session):
    """Relève les exigences citées par les tests à lancer."""
    COVERAGE.collect(session.items)


def pytest_runtest_logreport(report):
    """Note le résultat de chaque test."""
    COVERAGE.record(report)


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    """Écrit le classeur de couverture. Une suite partielle (fichier choisi, sélection, arrêt) le laisse tel quel : il
    annoncerait sans test des exigences qui en ont un."""
    partial = (config.args_source != pytest.Config.ArgsSource.TESTPATHS or terminalreporter.stats.get("deselected")
               or config.getoption("collectonly")
               or exitstatus not in (pytest.ExitCode.OK, pytest.ExitCode.TESTS_FAILED)
               or any(SKIPPED in test["cases"].values() for test in COVERAGE.tests.values()))
    terminalreporter.section("couverture des exigences")
    if partial:
        terminalreporter.write_line("Suite partielle : classeur de couverture non écrit.")
        return
    try:
        counts = COVERAGE.write(read_requirements(SPECIFICATION))
    except OSError as error:     # classeur ouvert dans Excel, spécification absente
        terminalreporter.write_line(f"Classeur de couverture non écrit (ouvert dans Excel ?) : {error}", yellow=True)
        return
    terminalreporter.write_line(
        f"Exigences à vérifier par Test : {sum(counts.values())}, dont {counts[PASSED]} aux tests réussis, "
        f"{counts[GAP]} avec un écart prévu, {counts[FAILED]} en échec et {counts[UNTESTED]} sans test.")
    terminalreporter.write_line(f"Classeur : {WORKBOOK.relative_to(ROOT).as_posix()}")
