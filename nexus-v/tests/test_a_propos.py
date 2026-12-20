"""Tests des informations de la fenêtre À propos (serveur.py) : version du programme et couverture de test de la
livraison. Le serveur n'est pas lancé. Exigences : NXV_GEN_REQ_022, NXV_GEN_REQ_024."""
import json

import pytest

import serveur
from nexus_db import PROGRAM_VERSION, SCHEMA_VERSION


@pytest.fixture
def delivery(tmp_path, monkeypatch):
    """Le livraison.json du programme installé, dans un dossier temporaire ; absent au départ."""
    path = tmp_path / "livraison.json"
    monkeypatch.setattr(serveur, "DELIVERY_FILE", path)
    return path


def test_the_coverage_of_the_installed_delivery(delivery):
    """Le nombre d'exigences à vérifier par Test, puis le nombre et le pourcentage de chaque statut.
    Exigence : NXV_GEN_REQ_024."""
    delivery.write_text(json.dumps({"couverture": {"Réussi": 5, "Écart prévu": 1, "Sans test": 2}}), encoding="utf-8")
    assert serveur.test_coverage() == {"total": 8, "statuses": [
        {"label": "Réussi", "count": 5, "percent": 62.5}, {"label": "Écart prévu", "count": 1, "percent": 12.5},
        {"label": "Sans test", "count": 2, "percent": 25.0}]}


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
    Exigences : NXV_GEN_REQ_022, NXV_LIVR_REQ_005."""
    monkeypatch.setattr(serveur, "sql", chain.sql, raising=False)
    info = serveur.about_info()
    assert (info["program_version"], info["base_version"]) == (PROGRAM_VERSION, SCHEMA_VERSION)
    assert info["test_coverage"] is None
