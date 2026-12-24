#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Ressources communes à tous les tests unitaires, et classeur de couverture des exigences écrit à la fin de la suite
complète (couverture.py), avec la couverture du code (couverture_code.py). Avec --preuves=<dossier>, donné par l'outil
de construction, le classeur, le rapport d'exécution et le relevé des couvertures sont écrits dans ce dossier.
Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_033, NXV_CONC_REQ_041, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016."""
import json
from datetime import date
from pathlib import Path

import pytest

from chain import Chain
from couverture import (COUNTS_NAME, FAILED, GAP, PASSED, REPORT_NAME, REQUIREMENT_STATES, ROOT, SKIPPED,
                        SPECIFICATION, UNTESTED, WORKBOOK, Coverage, read_requirements)
from couverture_code import (HTML_FOLDER, SURVEY_NAME, current_version, measure, read_history, requirement_counts,
                             shown, with_current)

HTML_FOLDER.mkdir(exist_ok=True)   # les données de coverage y sont écrites (tests/couverture-du-code.ini)

COVERAGE = Coverage()


def pytest_addoption(parser):
    """Les options de l'outil de construction, à écrire avec « = »."""
    parser.addoption("--preuves", metavar="DOSSIER", help="dossier du classeur de couverture et du rapport d'exécution")
    parser.addoption("--livraison", default="", metavar="TEXTE", help="livraison nommée dans le rapport d'exécution")


@pytest.fixture
def migration_1_6(monkeypatch):
    """Une migration fictive de 1.6 à la version du programme, qui ne change rien à la base : NEXUS-V repart de la 1.7
    et n'en livre aucune, mais le mécanisme des migrations à l'ouverture se teste avec elle."""
    from donnees import migrations
    from donnees.nexus_db import SCHEMA_VERSION
    monkeypatch.setattr(migrations, "MIGRATIONS", {"1.6": lambda db, schema, folder: SCHEMA_VERSION})
    monkeypatch.setattr(migrations, "PLANNED", {"1.6": SCHEMA_VERSION})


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
        code = code_coverage(config)
        if proofs:
            delivery = config.getoption("livraison")
            survey = {"requirements": requirement_counts(counts, FAILED, GAP, PASSED, UNTESTED), "code": code}
            (Path(proofs) / SURVEY_NAME).write_text(json.dumps(survey, ensure_ascii=False), encoding="utf-8")
            current = {"version": current_version(delivery), **survey}
            COVERAGE.write_report(Path(proofs) / REPORT_NAME, delivery, requirements, code,
                                  with_current(read_history(), current))
            # Les exigences de chaque statut, sous le libellé montré par la fenêtre À propos (couverte, et non
            # « réussie ») ; un échec, que seul un essai non livrable peut avoir, est donné aussi.
            # Exigences : NXV_GEN_REQ_024, NXV_CONC_REQ_036.
            given = [s for s in (PASSED, GAP, FAILED, UNTESTED) if s != FAILED or counts[FAILED]]
            (Path(proofs) / COUNTS_NAME).write_text(json.dumps({REQUIREMENT_STATES[s]: counts[s] for s in given}),
                                                    encoding="utf-8")
    except OSError as error:     # classeur ouvert dans Excel, spécification absente
        terminalreporter.write_line(f"Classeur de couverture non écrit (ouvert dans Excel ?) : {error}", yellow=True)
        return
    terminalreporter.write_line(
        f"Exigences à vérifier par Test : {sum(counts.values())}, dont {counts[PASSED]} couvertes, "
        f"{counts[GAP]} partiellement couvertes (écart prévu), {counts[FAILED]} en échec et {counts[UNTESTED]} "
        f"non couvertes (sans test).")
    terminalreporter.write_line(f"Classeur : {workbook if proofs else WORKBOOK.relative_to(ROOT).as_posix()}")
    if code:
        terminalreporter.write_line(f"Couverture du code : {shown(code['lines'])} des lignes et "
                                    f"{shown(code['branches'])} des branches exécutées ; détail : "
                                    f"{(HTML_FOLDER / 'index.html').relative_to(ROOT).as_posix()}")
    else:
        terminalreporter.write_line("Couverture du code non mesurée (pytest-cov absent, ou --no-cov).")


def code_coverage(config):
    """La couverture du code de la suite complète, mesurée par pytest-cov (son greffon « _cov »), résumée par couche,
    avec le rapport HTML détaillé ; None quand elle n'est pas mesurée (pytest-cov absent, ou --no-cov).
    Exigence : NXV_CONC_REQ_041."""
    plugin = config.pluginmanager.getplugin("_cov")
    controller = getattr(plugin, "cov_controller", None)
    if controller is None:
        return None
    return measure(controller.cov, date.today().isoformat())
