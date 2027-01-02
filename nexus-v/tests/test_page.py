#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de la page web, lue sans navigateur : ordre, titres et pastilles du menu, modules JavaScript et sens de leurs
dépendances. Ce qui dépend d'une action de l'utilisateur est vérifié par démonstration.
Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_020, NXV_CONC_REQ_047."""
import re
from pathlib import Path

INTERFACE = Path(__file__).resolve().parent.parent / "programme" / "interface"
PAGE = (INTERFACE / "Verification_coherence.html").read_text(encoding="utf-8")
MODULES = {path.stem: path.read_text(encoding="utf-8") for path in sorted((INTERFACE / "js").glob("*.js"))}
SCRIPT = "\n".join(MODULES.values())
# Modules communs à toutes les pages ; les autres, sauf main.js, sont ceux d'une page.
COMMON = {"etat", "serveur", "chargement", "tableaux", "fenetres", "tracabilite"}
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


def test_the_import_boxes_open_the_system_chooser_without_drag_and_drop():
    """Les boîtes d'import n'ont plus de sélecteur du navigateur ni de glisser-déposer, qui ne donnent pas le chemin du
    fichier : un clic passe par la fenêtre de choix des fichiers du système (api/files/choose).
    Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_071."""
    script = SCRIPT
    boxes = re.findall(r'<div class="drop.*?</div>', PAGE, re.S)
    assert boxes and not any('type="file"' in box for box in boxes)
    assert not re.search(r'addEventListener\("(?:dragover|dragleave|drop)"', script)
    assert "Déposer" not in script   # aucune boîte n'invite à déposer un fichier
    assert "api/files/choose" in script


def test_the_update_window_has_real_checkboxes():
    """La fenêtre Mettre à jour choisit les fichiers à réimporter avec de vraies cases à cocher, comme la page Gestion
    des fichiers, et non avec les interrupteurs des options.
    Exigence : NXV_IMPORT_REQ_080."""
    style = (INTERFACE / "nexus-v.css").read_text(encoding="utf-8")
    rule = re.search(r"[^{}]*#sources-body input\[type=checkbox\][^{]*\{([^}]*)\}", style)
    assert rule and "appearance: auto" in rule[1]


# --------------------------------------------------------------------------------------------- modules JavaScript

def imported(text):
    """Les modules qu'un module importe, dans l'ordre de ses import."""
    return re.findall(r'^import (?:\{[^}]*\} from )?"\./(\w+)\.js";', text, re.M)


def test_the_page_loads_only_the_main_module():
    """La page ne charge qu'un seul script, js/main.js, de type module ; l'ancien script unique n'existe plus.
    Exigences : NXV_CONC_REQ_047, NXV_CONC_REQ_058."""
    assert re.findall(r"<script\b[^>]*>", PAGE) == ['<script type="module" src="js/main.js">']
    assert not (INTERFACE / "nexus-v.js").exists()


def test_every_module_is_imported_from_main():
    """Chaque fichier du dossier js/ est importé, directement ou non, par main.js.
    Exigences : NXV_CONC_REQ_047, NXV_CONC_REQ_058."""
    reached, todo = set(), ["main"]
    while todo:
        module = todo.pop()
        if module not in reached:
            reached.add(module)
            todo += imported(MODULES[module])
    assert reached == set(MODULES) and COMMON < set(MODULES)


def test_the_dependencies_go_one_way():
    """Aucun module commun n'importe un module de page, et aucun module de page n'en importe un autre : hors main.js,
    un module n'importe que des modules communs ; aucun n'importe main.js.
    Exigences : NXV_CONC_REQ_047, NXV_CONC_REQ_060."""
    for module, text in MODULES.items():
        assert "main" not in imported(text), module
        if module != "main":
            assert set(imported(text)) <= COMMON, module


def test_no_module_writes_a_global_variable():
    """Aucun module n'écrit dans window (ni globalThis, ni self) : un module n'utilise que ce qu'il importe.
    Exigences : NXV_CONC_REQ_047, NXV_CONC_REQ_059, NXV_CONC_REQ_042."""
    for module, text in MODULES.items():
        assert not re.search(r"\b(?:window|globalThis|self)\s*(?:\.\s*[\w$]+|\[[^\]]+\])\s*=(?!=)", text), module
        assert not re.search(r"^\s*var\s", text, re.M), module
