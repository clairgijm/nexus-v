"""Ressources communes à tous les tests unitaires, et classeur de couverture des exigences écrit à la fin de la suite
complète (couverture.py). Avec --preuves=<dossier>, donné par l'outil de construction, le classeur et le rapport
d'exécution sont écrits dans ce dossier. Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_033."""
import json
from pathlib import Path

import pytest

from chain import Chain
from couverture import (COUNTS_NAME, FAILED, GAP, PASSED, REPORT_NAME, ROOT, SKIPPED, SPECIFICATION, UNTESTED,
                        WORKBOOK, Coverage, read_requirements)

COVERAGE = Coverage()


def pytest_addoption(parser):
    """Les options de l'outil de construction, à écrire avec « = »."""
    parser.addoption("--preuves", metavar="DOSSIER", help="dossier du classeur de couverture et du rapport d'exécution")
    parser.addoption("--livraison", default="", metavar="TEXTE", help="livraison nommée dans le rapport d'exécution")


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
    proofs = config.getoption("preuves")
    workbook = Path(proofs) / WORKBOOK.name if proofs else WORKBOOK
    try:
        requirements = read_requirements(SPECIFICATION)
        counts = COVERAGE.write(requirements, workbook)
        if proofs:
            COVERAGE.write_report(Path(proofs) / REPORT_NAME, config.getoption("livraison"), requirements)
            # Un échec, que seul un essai non livrable peut avoir, est donné aussi.
            shown = [s for s in (FAILED, PASSED, GAP, UNTESTED) if s != FAILED or counts[FAILED]]
            (Path(proofs) / COUNTS_NAME).write_text(json.dumps({s: counts[s] for s in shown}), encoding="utf-8")
    except OSError as error:     # classeur ouvert dans Excel, spécification absente
        terminalreporter.write_line(f"Classeur de couverture non écrit (ouvert dans Excel ?) : {error}", yellow=True)
        return
    terminalreporter.write_line(
        f"Exigences à vérifier par Test : {sum(counts.values())}, dont {counts[PASSED]} aux tests réussis, "
        f"{counts[GAP]} avec un écart prévu, {counts[FAILED]} en échec et {counts[UNTESTED]} sans test.")
    terminalreporter.write_line(f"Classeur : {workbook if proofs else WORKBOOK.relative_to(ROOT).as_posix()}")
