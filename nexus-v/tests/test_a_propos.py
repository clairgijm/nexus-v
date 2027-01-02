#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests des informations de la fenêtre À propos (serveur.py) : version du programme et couverture de test de la
livraison, et son rapport des tests. Le serveur n'est pas lancé.
Exigences : NXV_GEN_REQ_022, NXV_GEN_REQ_024, NXV_GEN_REQ_026."""
import importlib
import json
from pathlib import Path

import pytest

import serveur
from donnees.nexus_db import PROGRAM_VERSION, SCHEMA_VERSION


@pytest.fixture
def delivery(tmp_path, monkeypatch):
    """Le livraison.json du programme installé, dans un dossier temporaire ; absent au départ."""
    path = tmp_path / "livraison.json"
    monkeypatch.setattr(serveur, "DELIVERY_FILE", path)
    return path


def test_the_coverage_of_the_installed_delivery(delivery):
    """Le nombre d'exigences à vérifier par Test, puis le nombre et le pourcentage de chaque statut.
    Exigence : NXV_GEN_REQ_024."""
    delivery.write_text(json.dumps({"couverture": {"Couverte": 5, "Partiellement couverte": 1, "Non couverte": 2}}), encoding="utf-8")
    assert serveur.test_coverage() == {"total": 8, "statuses": [
        {"label": "Couverte", "count": 5, "percent": 62.5},
        {"label": "Partiellement couverte", "count": 1, "percent": 12.5},
        {"label": "Non couverte", "count": 2, "percent": 25.0}]}


@pytest.mark.parametrize("content", [None, "", "[]", "{}", '{"couverture": null}', '{"couverture": {}}',
                                     '{"couverture": {"Réussi": "x"}}'])
def test_without_a_delivery_the_coverage_is_not_available(delivery, content):
    """Copie de développement, livraison d'avant la 1.6.0 ou fichier illisible : la couverture n'est pas disponible.
    Exigence : NXV_GEN_REQ_024."""
    if content is not None:
        delivery.write_text(content, encoding="utf-8")
    assert serveur.test_coverage() is None


def test_the_window_gives_both_versions(chain, delivery, monkeypatch):
    """La version du programme et celle de la base sont données ensemble.
    Exigences : NXV_GEN_REQ_022, NXV_LIVR_REQ_005, NXV_LIVR_REQ_027."""
    monkeypatch.setattr(serveur, "sql", chain.sql, raising=False)
    info = serveur.about_info()
    assert (info["program_version"], info["base_version"]) == (PROGRAM_VERSION, SCHEMA_VERSION)
    assert info["test_coverage"] is None


@pytest.mark.parametrize("delivered, report, shown", [(True, True, True), (True, False, False), (False, True, False)],
                         ids=["livraison avec rapport", "rapport absent", "programme hors livraison"])
def test_the_test_report_of_the_delivery(chain, delivery, tmp_path, monkeypatch, delivered, report, shown):
    """Le rapport des tests de la livraison installée est proposé seulement quand il est là et que le programme vient
    d'une livraison ; c'est le fichier de documentation/tests, du nom que la suite lui donne.
    Exigence : NXV_GEN_REQ_026."""
    from couverture import REPORT_NAME
    monkeypatch.setattr(serveur, "sql", chain.sql, raising=False)
    path = tmp_path / "documentation" / "tests" / REPORT_NAME
    monkeypatch.setattr(serveur, "TEST_REPORT", path)
    assert serveur.TEST_REPORT.name == REPORT_NAME
    if delivered:
        delivery.write_text("{}", encoding="utf-8")
    if report:
        path.parent.mkdir(parents=True)
        path.write_text("<html></html>", encoding="utf-8")
    assert (serveur.test_report() == path if shown else serveur.test_report() is None)
    assert serveur.about_info()["test_report"] is shown


def test_the_delivered_report_is_the_one_the_window_opens(monkeypatch):
    """Le serveur cherche le rapport là où la construction le livre : documentation/tests, sous le nom de la suite.
    Exigence : NXV_GEN_REQ_026."""
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parent.parent / "installer"))
    construire_installeur = importlib.import_module("construire_installeur")
    from couverture import REPORT_NAME
    assert REPORT_NAME in construire_installeur.PROOFS
    assert serveur.TEST_REPORT.relative_to(serveur.DOCS_DIR).as_posix() == f"tests/{REPORT_NAME}"
