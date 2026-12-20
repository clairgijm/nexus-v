"""Ressources communes à tous les tests unitaires. Exigence : NXV_CONC_REQ_033."""
import pytest

from chain import Chain


@pytest.fixture
def chain(tmp_path):
    """Une chaîne de traçabilité vide sur une base neuve, dans un dossier temporaire propre à chaque test."""
    made = Chain(tmp_path)
    yield made
    made.close()
