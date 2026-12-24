#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Les couleurs de NEXUS-V : les deux jeux (normal, pour daltoniens), une couleur par état, la palette des
référentiels, et tout ce qui s'en déduit (fonds clairs, textes, thème sombre, cellules Excel).

Les couleurs de chaque jeu sont des réglages (config.json, partie « couleurs », voir configuration.py) ; leurs valeurs
par défaut sont ici. La page, les rapports et les exports n'ont pas d'autre couleur d'état : la page lit les variables
CSS de css() (adresse couleurs.css du serveur), les rapports les contiennent, les exports prennent excel().

Variables CSS de chaque état, pour le jeu choisi : --st-<état> (la couleur : parts, barres, chevrons), -on (le texte
posé dessus), -bg (fond clair d'une ligne ou d'un bandeau), -text (texte posé sur le fond clair ou sur la page), -badge
et -badge-text (fond et texte d'une étiquette : le fond clair et son texte dans le jeu normal, la couleur elle-même dans le
jeu pour daltoniens, où des fonds clairs seraient trop proches les uns des autres).

Bibliothèque standard seulement, compatible Python 3.9.

Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_CONF_REQ_021, NXV_CONF_REQ_023.
"""
import colorsys
import itertools
import math
import re
from typing import Dict, List

# Les deux jeux : {nom du jeu dans config.json: libellé}.
# Exigence : NXV_CONF_REQ_021.
COLOR_SETS = {"normal": "Jeu normal", "daltonian": "Jeu pour daltoniens"}
# État : (libellé, couleur du jeu normal, couleur du jeu pour daltoniens).
# Exigence : NXV_CONF_REQ_020.
STATES = {
    "passed": ("Réussi, couvert, terminé", "#1D7A46", "#0F3962"),
    "partially_passed": ("Partiellement réussi", "#9FD36B", "#A3E2FD"),
    "failed": ("Échec, absent, bloquant", "#E8211A", "#B35E14"),
    "incomplete": ("Incomplet", "#E0A800", "#FFEE00"),
    "partial": ("PARTIEL, dérogation", "#C2410C", "#E59C69"),
    "todo": ("À faire, NOT RUN", "#8A93A3", "#A0A3A6"),
    "to_check": ("À vérifier", "#8A5A00", "#523915"),
    "info": ("Information", "#1F5FBF", "#0F08F9"),
    "ignored": ("Ignoré", "#6B2FB3", "#AD7ECF"),
    "qualified": ("Exigence qualifiée", "#8FD4A4", "#1F7B69"),
    "out_of_scope": ("Exigence hors scope", "#2F3540", "#101318"),
}
DEFAULT_STATES = {name: {state: colors[k] for state, colors in STATES.items()}
                  for k, name in enumerate(COLOR_SETS, 1)}
# Couleurs des tomes, plateformes, IADT et MOC, dans l'ordre où elles sont prises.
# Exigence : NXV_CONF_REQ_023.
DEFAULT_PALETTES = {
    "normal": ["#2A78D6", "#EDA100", "#9C5A2C", "#B5179E", "#1F3A93", "#00A3D9", "#7B5EA7", "#5D4037", "#EB6834",
               "#E87BA4", "#FFBBAA", "#888833", "#005555", "#DD55FF", "#AA2244"],
    "daltonian": ["#197F4C", "#CCCCCC", "#996699", "#E5B219", "#333333", "#1919B2", "#7FB2E5", "#663300", "#9966FF",
                  "#FF0066", "#DD6688", "#3355AA", "#00DD99", "#BB8800", "#449988"],
}
# Écart CIEDE2000 au-dessous duquel deux couleurs d'état du jeu pour daltoniens sont signalées.
# Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_022.
MINIMUM_GAP = 15

HEX = re.compile(r"#[0-9a-fA-F]{6}")
WHITE, BLACK, INK = "#ffffff", "#000000", "#1c2330"   # INK : le texte de la page (--text)


def is_color(value) -> bool:
    """True pour une couleur « #rrggbb »."""
    return bool(HEX.fullmatch(str(value)))


# ---------------------------------------------------------------------------------------------------------------------
# Écart entre deux couleurs
# ---------------------------------------------------------------------------------------------------------------------

# Vision simulée : matrice appliquée aux composantes linéaires (Machado, Oliveira et Fernandes 2009, sévérité 1).
VIEWS = {
    "vue normale": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "protanopie": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
    "deutéranopie": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.011820, .042940, .968881)),
    "tritanopie": ((1.255528, -.076749, -.178779), (-.078411, .930809, .147602), (.004733, .691367, .303900)),
}


def _linear(color) -> List[float]:
    """Les composantes linéaires (0 à 1) d'une couleur « #rrggbb »."""
    values = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]


def _lab(color, matrix):
    """Coordonnées CIELAB (D65) d'une couleur vue à travers une matrice de VIEWS."""
    rgb = _linear(color)
    r, g, b = (min(1., max(0., sum(m * v for m, v in zip(row, rgb)))) for row in matrix)

    def f(t):
        return t ** (1 / 3) if t > .008856 else 7.787 * t + 16 / 116

    x = f((.4124 * r + .3576 * g + .1805 * b) / .95047)
    y = f(.2126 * r + .7152 * g + .0722 * b)
    z = f((.0193 * r + .1192 * g + .9505 * b) / 1.08883)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def ciede2000(first, second) -> float:
    """Écart CIEDE2000 entre deux couleurs CIELAB (L, a, b).
    Exigence : NXV_GEN_REQ_025."""
    (l1, a1, b1), (l2, a2, b2) = first, second
    c7 = ((math.hypot(a1, b1) + math.hypot(a2, b2)) / 2) ** 7
    g = .5 * (1 - math.sqrt(c7 / (c7 + 25 ** 7)))
    a1, a2 = a1 * (1 + g), a2 * (1 + g)
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    h1, h2 = math.degrees(math.atan2(b1, a1)) % 360, math.degrees(math.atan2(b2, a2)) % 360
    # Écart et moyenne des teintes, par le plus court chemin sur le cercle ; sans objet pour un gris.
    dh, h = 0., h1 + h2
    if c1 * c2:
        dh = (h2 - h1 + 180) % 360 - 180
        h = (h1 + h2) / 2 if abs(h1 - h2) <= 180 else (h1 + h2 + 360) / 2 if h1 + h2 < 360 else (h1 + h2 - 360) / 2
    lightness, c = (l1 + l2) / 2, (c1 + c2) / 2
    big_h = 2 * math.sqrt(c1 * c2) * math.sin(math.radians(dh / 2))
    t = (1 - .17 * math.cos(math.radians(h - 30)) + .24 * math.cos(math.radians(2 * h))
         + .32 * math.cos(math.radians(3 * h + 6)) - .2 * math.cos(math.radians(4 * h - 63)))
    sl = 1 + .015 * (lightness - 50) ** 2 / math.sqrt(20 + (lightness - 50) ** 2)
    sc, sh = 1 + .045 * c, 1 + .015 * c * t
    rotation = (-2 * math.sqrt(c ** 7 / (c ** 7 + 25 ** 7))
                * math.sin(math.radians(60 * math.exp(-((h - 275) / 25) ** 2))))
    dl, dc, dh2 = (l2 - l1) / sl, (c2 - c1) / sc, big_h / sh
    return math.sqrt(max(0., dl ** 2 + dc ** 2 + dh2 ** 2 + rotation * dc * dh2))


def color_gap(first, second):
    """(plus petit écart CIEDE2000 de deux couleurs « #rrggbb », vue où il est atteint), sur les vues de VIEWS.
    Exigence : NXV_GEN_REQ_025."""
    return min(((ciede2000(_lab(first, m), _lab(second, m)), view) for view, m in VIEWS.items()),
               key=lambda found: found[0])


def close_states(colors) -> List[dict]:
    """Les états dont les couleurs sont trop proches (écart sous MINIMUM_GAP), du plus petit écart au plus grand :
    [{first, second (libellés), gap, view}]. `colors` : {état: couleur}.
    Exigence : NXV_CONF_REQ_022."""
    found = []
    for a, b in itertools.combinations([s for s in STATES if is_color(colors.get(s))], 2):
        gap, view = color_gap(colors[a], colors[b])
        if gap < MINIMUM_GAP:
            found.append({"first": STATES[a][0], "second": STATES[b][0], "gap": round(gap, 1), "view": view})
    return sorted(found, key=lambda f: f["gap"])


# ---------------------------------------------------------------------------------------------------------------------
# Variantes d'une couleur
# ---------------------------------------------------------------------------------------------------------------------

def toned(color, lightness, saturation=1.) -> str:
    """La couleur de même teinte et de luminosité `lightness` (0 à 1), sa saturation étant multipliée par
    `saturation` : un gris reste gris."""
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    hue, _, strength = colorsys.rgb_to_hls(r, g, b)
    return "#" + "".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(hue, lightness, strength * saturation))


def contrast(first, second) -> float:
    """Contraste de deux couleurs (WCAG), de 1 à 21."""
    a, b = sorted(sum(w * v for w, v in zip((.2126, .7152, .0722), _linear(c))) for c in (first, second))
    return (b + .05) / (a + .05)


def readable(color, ground) -> str:
    """Un texte de la couleur : rapprochée du noir (fond clair) ou du blanc (fond sombre) juste assez pour avoir un
    contraste de 4,5 sur le fond `ground`.
    Exigence : NXV_CONF_REQ_020."""
    target = 0 if contrast(ground, BLACK) > contrast(ground, WHITE) else 255
    for k in range(100):
        values = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        text = "#" + "".join(f"{round(v + (target - v) * k / 100):02x}" for v in values)
        if contrast(text, ground) >= 4.5:
            return text
    return WHITE if target else BLACK


def on_color(color) -> str:
    """Le texte le plus lisible sur une couleur : blanc ou sombre."""
    return max((WHITE, INK), key=lambda text: contrast(text, color))


def variants(color, dark=False, solid=False) -> Dict[str, str]:
    """Variantes d'une couleur d'état, {suffixe de la variable CSS: couleur}, pour le thème clair ou sombre. La couleur
    elle-même est la même dans les deux thèmes : éclaircir les plus foncées les rapprocherait les unes des autres.
    `solid` : les étiquettes ont la couleur elle-même (jeu pour daltoniens), et non le fond clair.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020."""
    plain = color.lower()
    ground = toned(plain, .18, .6) if dark else toned(plain, .92)
    # Le blanc est gardé sur les couleurs moyennes ; le texte sombre ne sert que sur les plus claires.
    return {"": plain, "-on": WHITE if contrast(WHITE, plain) >= 2 else INK,
            "-bg": ground, "-text": readable(plain, ground), "-badge": plain if solid else ground,
            "-badge-text": on_color(plain) if solid else readable(plain, ground)}


# ---------------------------------------------------------------------------------------------------------------------
# Couleurs du jeu choisi
# ---------------------------------------------------------------------------------------------------------------------

def color_set(config) -> str:
    """Le jeu choisi dans la configuration (normal sans configuration).
    Exigence : NXV_CONF_REQ_021."""
    return config.get("color_set") if config is not None else "normal"


def state_colors(config) -> Dict[str, str]:
    """{état: couleur} du jeu choisi.
    Exigences : NXV_CONF_REQ_020, NXV_CONF_REQ_021."""
    return config.get(f"state_colors_{color_set(config)}") if config is not None else DEFAULT_STATES["normal"]


def solid_badges(config) -> bool:
    """True quand les étiquettes et les cellules d'état ont la couleur de l'état elle-même : dans le jeu pour daltoniens.
    Exigence : NXV_GEN_REQ_025."""
    return color_set(config) == "daltonian"


def excel(config, state, row=False):
    """(fond, texte) d'une cellule Excel de l'état, sans « # », d'après le jeu choisi. `row` : toute la ligne est
    colorée, toujours en clair.
    Exigences : NXV_EXPORT_REQ_003, NXV_GEN_REQ_025, NXV_CONF_REQ_020."""
    color = state_colors(config)[state]
    if solid_badges(config) and not row:
        return color[1:].upper(), on_color(color)[1:].upper()
    ground = toned(color, .85)
    return ground[1:].upper(), readable(color, ground)[1:].upper()


def first_free(palette, taken) -> str:
    """La première couleur libre de la palette ; toutes prises, la palette recommence à la première. `taken` : les
    couleurs déjà données dans le référentiel, répétitions comprises.
    Exigences : NXV_CONF_REQ_009, NXV_CONF_REQ_023."""
    used = [str(c).lower() for c in taken]
    return min(palette, key=lambda c: used.count(c.lower()))


def by_rank(palette, names) -> Dict[str, str]:
    """{valeur: couleur de son rang dans la palette}, qui recommence à la première après la dixième.
    Exigence : NXV_CONF_REQ_023."""
    return {name: palette[i % len(palette)] for i, name in enumerate(names)}


def css_variables(config, dark=False) -> str:
    """Déclarations CSS des variables des états du jeu choisi, pour le thème clair ou sombre.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020."""
    return "\n".join("  " + " ".join(f"--st-{state.replace('_', '-')}{suffix}: {value};"
                                     for suffix, value in variants(color, dark, solid_badges(config)).items())
                     for state, color in state_colors(config).items())


def css(config) -> str:
    """La feuille de style couleurs.css de la page : les variables du jeu choisi, en thème clair et en thème sombre. Dans
    le jeu pour daltoniens, un liseré blanc sépare aussi les parts en thème clair : deux valeurs voisines ont la même
    couleur quand leurs rangs sont distants de dix.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_CONF_REQ_021."""
    light, dark = css_variables(config), css_variables(config, True)
    if solid_badges(config):
        light += "\n  --outline: #ffffff;"
    return (f":root {{\n{light}\n}}\n\n@media (prefers-color-scheme: dark) {{\n:root:not([data-theme=\"light\"]) {{\n"
            f"{dark}\n}}\n}}\n\n:root[data-theme=\"dark\"] {{\n{dark}\n}}\n")


def report_css(config) -> str:
    """Les couleurs d'un rapport ou d'une page de règles, qui n'ont que le thème clair : les variables du jeu choisi et
    le style d'un problème d'après sa sévérité. À part « À régler », de la couleur d'Incomplet, chaque sévérité a
    l'état de son nom ; le verdict d'un fichier sans problème est de la couleur de Réussi.
    Exigences : NXV_GEN_REQ_025, NXV_CONF_REQ_020, NXV_VERIF_REQ_010, NXV_VERIF_REQ_013."""
    classes = {"bloquant": "failed", "regler": "incomplete", "verifier": "to-check", "ignore": "ignored",
               "info": "info", "verdict.info": "passed"}
    return (f":root {{\n{css_variables(config)}\n}}\n"
            + "\n".join(f".{name} {{ background: var(--st-{state}-badge); color: var(--st-{state}-badge-text); }}"
                        for name, state in classes.items())
            + "\n.derogation { background: var(--st-partial); color: var(--st-partial-on); }"
              "\ntr.waived td, td.waived, .waived-note { background: var(--st-partial-bg); }")
