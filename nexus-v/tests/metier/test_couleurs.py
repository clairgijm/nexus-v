#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de couleurs.py : les deux jeux de couleurs de la spécification, leurs écarts, leurs variantes, et leur
application à la page, aux rapports et aux exports.

Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_CONF_REQ_021, NXV_CONF_REQ_022, NXV_CONF_REQ_023.
"""
import io
import itertools
import os
import re
from pathlib import Path

import openpyxl
import pytest

from metier import couleurs
from chain import SYSTEM
from donnees.configuration import DEFAULT_CONFIG
from metier.couleurs import (DEFAULT_PALETTES, DEFAULT_STATES, MINIMUM_GAP, STATES, ciede2000, close_states, color_gap,
                             contrast)
from metier.regles import requirements_rules_html

R1, R2, R3 = (f"SSS_A_REQ_{n}" for n in (1, 2, 3))
T1 = "SYS_A_B_1"

# Tableau « Couleurs d'état par défaut » de la spécification : jeu normal, jeu pour daltoniens.
STATE_TABLE = {
    "Réussi, couvert, terminé": ("#1D7A46", "#0F3962"),
    "Partiellement réussi": ("#9FD36B", "#A3E2FD"),
    "Échec, absent, bloquant": ("#E8211A", "#B35E14"),
    "Incomplet": ("#E0A800", "#FFEE00"),
    "PARTIEL, dérogation": ("#C2410C", "#E59C69"),
    "À faire, NOT RUN": ("#8A93A3", "#A0A3A6"),
    "À vérifier": ("#8A5A00", "#523915"),
    "Information": ("#1F5FBF", "#0F08F9"),
    "Ignoré": ("#6B2FB3", "#AD7ECF"),
    "Exigence qualifiée": ("#8FD4A4", "#1F7B69"),
    "Exigence hors scope": ("#2F3540", "#101318"),
}
# Tableau « Palettes des référentiels par défaut », dans l'ordre des rangs.
PALETTE_TABLE = {
    "normal": "#2A78D6 #EDA100 #9C5A2C #B5179E #1F3A93 #00A3D9 #7B5EA7 #5D4037 #EB6834 #E87BA4 #FFBBAA #888833 #005555 #DD55FF "
              "#AA2244",
    "daltonian": "#197F4C #CCCCCC #996699 #E5B219 #333333 #1919B2 #7FB2E5 #663300 #9966FF #FF0066 #DD6688 #3355AA #00DD99 #BB8800 "
                 "#449988",
}


def test_the_default_colours_are_those_of_the_specification():
    """Les valeurs par défaut sont celles des deux tableaux de la spécification, et le jeu normal est utilisé.
    Exigences : NXV_CONF_REQ_020, NXV_CONF_REQ_021, NXV_CONF_REQ_023."""
    assert {label: (normal, daltonian) for label, normal, daltonian in STATES.values()} == STATE_TABLE
    assert {name: " ".join(colors) for name, colors in DEFAULT_PALETTES.items()} == PALETTE_TABLE
    assert DEFAULT_CONFIG["color_set"] == "normal"


@pytest.mark.parametrize("first, second, expected", [
    ((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425),
    ((50, -1.3802, -84.2814), (50, 0, -82.7485), 1.0000),
    ((50, 2.5, 0), (73, 25, -18), 27.1492),
    ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
    ((2.0776, 0.0795, -1.1350), (0.9033, -0.0636, -0.5514), 0.9082),
    ((50, 0, 0), (50, -1, 2), 2.3669),
])
def test_the_gap_formula(first, second, expected):
    """L'écart CIEDE2000 est celui des valeurs de contrôle publiées (Sharma, Wu et Dalal, 2005).
    Exigence : NXV_GEN_REQ_058."""
    assert ciede2000(first, second) == pytest.approx(expected, abs=1e-4)


def test_the_daltonian_states_stay_apart():
    """Deux couleurs d'état du jeu pour daltoniens gardent un écart d'au moins 15 dans les quatre vues.
    Exigence : NXV_GEN_REQ_058."""
    colors = DEFAULT_STATES["daltonian"]
    assert set(couleurs.VIEWS) == {"vue normale", "protanopie", "deutéranopie", "tritanopie"}
    for a, b in itertools.combinations(colors, 2):
        assert color_gap(colors[a], colors[b])[0] >= 15, (a, b)
    assert close_states(colors) == []


def test_close_colours_are_reported():
    """Deux couleurs d'état trop proches sont nommées avec leur écart, la plus proche d'abord.
    Exigence : NXV_CONF_REQ_050."""
    found = close_states({**DEFAULT_STATES["daltonian"], "todo": "#0F3962"})
    assert (found[0]["first"], found[0]["second"], found[0]["gap"]) == \
        ("Réussi, couvert, terminé", "À faire, NOT RUN", 0)
    assert all(f["gap"] < MINIMUM_GAP for f in found)


def test_close_colours_can_be_saved(chain):
    """Des couleurs trop proches n'empêchent pas l'enregistrement.
    Exigence : NXV_CONF_REQ_050."""
    chain.config.update({"state_colors_daltonian": {"passed": "#112233", "failed": "#112233"}})
    saved = chain.config.get("state_colors_daltonian")
    assert saved == {**DEFAULT_STATES["daltonian"], "passed": "#112233", "failed": "#112233"}


def test_the_palettes_have_no_result_colour():
    """Aucune couleur d'une palette n'est une couleur de résultat de son jeu.
    Exigence : NXV_CONF_REQ_023."""
    for name, palette in DEFAULT_PALETTES.items():
        results = [DEFAULT_STATES[name][s] for s in ("passed", "partially_passed", "failed", "todo")]
        assert len(set(palette)) == 15 and not set(palette) & set(results)


@pytest.mark.parametrize("name", list(DEFAULT_STATES))
@pytest.mark.parametrize("dark", [False, True])
def test_a_derived_text_is_readable(name, dark):
    """Le texte déduit d'une couleur se lit sur le fond qui en est déduit, en thème clair et en thème sombre ; la couleur
    elle-même ne change pas d'un thème à l'autre.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_CONF_REQ_048."""
    for state, color in DEFAULT_STATES[name].items():
        made = couleurs.variants(color, dark, name == "daltonian")
        assert made[""] == color.lower()
        assert contrast(made["-text"], made["-bg"]) >= 4.5, state
        assert contrast(made["-badge-text"], made["-badge"]) >= 4.4, state


def test_the_page_takes_the_colours_of_the_chosen_set(chain):
    """Les variables de la page suivent le jeu choisi et ses couleurs modifiées, dans les deux thèmes.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_CONF_REQ_021, NXV_CONF_REQ_022."""
    assert couleurs.css(chain.config).count("--st-passed: #1d7a46;") == 3   # clair, sombre du poste, sombre choisi
    chain.config.update({"color_set": "daltonian", "state_colors_daltonian": {"failed": "#123456"}})
    sheet = couleurs.css(chain.config)
    assert sheet.count("--st-passed: #0f3962;") == sheet.count("--st-failed: #123456;") == 3
    chain.config.update({"color_set": "normal"})
    assert "--st-failed: #e8211a;" in couleurs.css(chain.config)


def test_the_reports_take_the_colours_of_the_chosen_set(chain):
    """Une page de règles et le rapport d'import ont les couleurs du jeu choisi.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_021."""
    assert "--st-failed: #e8211a;" in requirements_rules_html(chain.config)
    chain.config.update({"color_set": "daltonian"})
    page = requirements_rules_html(chain.config)
    assert "--st-failed: #b35e14;" in page and "--st-failed: #e8211a;" not in page
    assert "--st-failed-badge: #b35e14;" in page


def test_the_exports_take_the_colours_of_the_chosen_set(chain):
    """Les cellules de résultat ont la couleur de leur état ; les lignes de l'export par plateforme, un fond clair.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_021, NXV_EXPORT_REQ_003."""
    chain.add_requirements(R1, R2)
    chain.add_requirements(R3, validation="qualified")
    chain.add_results((T1, "cas 1", [R1], "PASSED"), (T1, "cas 2", [R2], "FAILED"))
    chain.config.update({"color_set": "daltonian"})

    def fills(content, title):
        sheet = openpyxl.load_workbook(io.BytesIO(content))[title]
        return {cell.fill.fgColor.rgb[-6:] for row in sheet.iter_rows(min_row=2) for cell in row if cell.fill.fill_type}

    assert fills(chain.verification.report()[1], "Traçabilité") == {"0F3962", "B35E14"}
    by_platform = chain.requirements.export_by_platform(config=chain.config)[1]
    assert fills(by_platform, SYSTEM) == {couleurs.excel(chain.config, "qualified", row=True)[0]}


def test_the_daltonian_colour_is_the_rank(chain):
    """Dans le jeu pour daltoniens, une valeur a la couleur de son rang, qui reprend à la première après la quinzième ; la
    base garde la couleur du jeu normal.
    Exigence : NXV_CONF_REQ_052."""
    names = [f"P{i}" for i in range(16)]
    chain.config.update({"platforms": names})
    kept = chain.config.get("colors")
    assert chain.config.get("chart_colors") == kept
    chain.config.update({"color_set": "daltonian"})
    palette = DEFAULT_PALETTES["daltonian"]
    assert list(chain.config.get("chart_colors")["platforms"].values()) == [*palette, palette[0]]
    assert chain.config.get("colors") == kept == {k: chain.sql.colors(k) for k in kept}


def test_a_chart_takes_the_colour_of_the_chosen_set(chain):
    """Les parts d'un graphique suivent le jeu choisi.
    Exigences : NXV_CONF_REQ_009, NXV_CONF_REQ_021, NXV_CONF_REQ_023."""
    chain.add_requirements(R1)

    def colour():
        found = next(c for c in chain.run()["charts"] if SYSTEM in [p["label"] for p in c["parts"]])
        return found["parts"][0]["color"]

    assert colour() == chain.config.get("colors")["platforms"][SYSTEM]
    chain.config.update({"color_set": "daltonian"})
    assert colour() == chain.config.get("chart_colors")["platforms"][SYSTEM] in DEFAULT_PALETTES["daltonian"]


def test_the_style_has_no_state_colour_of_its_own():
    """Le style de la page ne redéfinit aucune variable d'état, et n'en emploie aucune qui n'existe pas.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_CONF_REQ_048."""
    folder = couleurs.__file__.replace("metier" + os.sep + "couleurs.py", "interface")
    texts = [open(f"{folder}/nexus-v.css", encoding="utf-8").read()]
    texts += [path.read_text(encoding="utf-8") for path in sorted(Path(folder, "js").glob("*.js"))]
    known = set(re.findall(r"(--st-[\w-]+):", couleurs.css_variables(None)))
    assert not re.search(r"--st-[\w-]+:", texts[0])
    assert {v for text in texts for v in re.findall(r"var\((--st-[\w-]+)", text)} <= known


def test_the_first_ten_colours_of_a_palette_stay_apart():
    """Les 10 premières couleurs de chaque palette, prises par les premières valeurs d'un référentiel, gardent entre elles
    l'écart de NXV_GEN_REQ_058 : en vue normale pour le jeu normal, dans les quatre vues pour le jeu pour daltoniens.
    Exigences : NXV_CONF_REQ_051, NXV_GEN_REQ_058."""
    from metier.couleurs import VIEWS, _lab, ciede2000
    for name, views in (("normal", ["vue normale"]), ("daltonian", list(VIEWS))):
        first = DEFAULT_PALETTES[name][:10]
        gaps = [ciede2000(_lab(a, VIEWS[v]), _lab(b, VIEWS[v])) for a, b in itertools.combinations(first, 2)
                for v in views]
        assert min(gaps) >= MINIMUM_GAP, name
