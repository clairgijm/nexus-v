#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de la page web, lue sans navigateur : ordre, titres et pastilles du menu. Ce qui dépend d'une action de
l'utilisateur est vérifié par démonstration. Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_020."""
import re
from pathlib import Path

INTERFACE = Path(__file__).resolve().parent.parent / "programme" / "interface"
PAGE = (INTERFACE / "Verification_coherence.html").read_text(encoding="utf-8")
MENU = re.findall(r'<button class="nav-item.*?</button>', PAGE, re.S)
TITLES = ["Accueil", "Statistiques", "Évolution", "Exigences", "STDHL", "Robot", "Résultats", "Faits techniques",
          "Gestion des fichiers", "Tables de la base", "Journal", "Configuration"]


def attribute(tag, name):
    """La valeur d'un attribut de la première balise d'un morceau de HTML."""
    return re.search(rf'\b{name}="([^"]*)"', tag)[1]


def test_the_menu_has_its_pages_in_order():
    """Les douze pages du menu, dans l'ordre et sous le nom de la spécification.
    Exigence : NXV_GEN_REQ_020."""
    assert [attribute(item, "title") for item in MENU] == TITLES
    assert [attribute(item, "aria-label") for item in MENU] == TITLES


def test_only_the_pages_with_files_have_a_badge():
    """Aucune pastille sur les pages qui n'importent pas de fichier. Celle des faits techniques, qui compte les faits,
    attend l'import de leurs fichiers.
    Exigences : NXV_GEN_REQ_007, NXV_GEN_REQ_020."""
    with_badge = {attribute(item, "title") for item in MENU if 'class="count"' in item}
    assert with_badge == {"Exigences", "STDHL", "Robot", "Résultats", "Faits techniques"}


def test_the_page_says_import():
    """Les textes de la page disent « importer », et non « charger », et nomment l'étape Résultats.
    Exigences : NXV_GEN_REQ_005, NXV_PROCESS_REQ_001."""
    visible = re.sub(r"<!--.*?-->", "", PAGE, flags=re.S)
    assert re.findall(r"\b[Cc]harg(?:er|é|ée|és|ées)\b|[Ff]iches\s+d'[Ee]ssai", visible) == []
