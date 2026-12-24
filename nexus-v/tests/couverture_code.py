#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Couverture du code par les tests unitaires, et son évolution livraison après livraison, pour le rapport
d'exécution de la suite (couverture.py).

La couverture est mesurée par coverage, avec pytest-cov (pytest.ini, tests/couverture-du-code.ini) : en lignes
(instructions) et en branches exécutées. Elle est résumée par couche (LAYERS). L'historique des couvertures est
gardé dans installer/couvertures-par-livraison.json : l'outil de construction y ajoute chaque livraison (pas les
essais), et le rapport le montre avec la suite en cours.

Exigences : NXV_CONC_REQ_041, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
"""
import html
import json
import tempfile
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_FOLDER = ROOT / "tests" / "coverage"     # le rapport détaillé, fichier par fichier : local, jamais commité
HISTORY = ROOT / "installer" / "couvertures-par-livraison.json"
# Le relevé des couvertures de la suite, écrit pour l'outil de construction (--preuves) : une livraison de l'historique,
# sans sa version ni son commit. Exigences : NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
SURVEY_NAME = "releve-des-couvertures.json"
OBJECTIVE = 80     # couverture des lignes visée pour chaque fichier des couches qui ont un objectif, en %

# Les couches du code mesuré : (clé, libellé, objectif en % ou None, chemins). Un chemin est un dossier du programme
# (ses fichiers, sous-dossiers compris) ou un fichier, relatif au dossier de NEXUS-V. Un fichier qui n'y est pas est
# rangé dans OTHER ; un test demande que chaque fichier du programme ait sa couche. Exigences : NXV_CONC_REQ_012,
# NXV_CONC_REQ_041.
LAYERS = (
    ("business_rules", "Règles métier", OBJECTIVE, ("programme/metier",)),
    ("data_access", "Accès aux données", OBJECTIVE, ("programme/donnees",)),
    ("server_and_launch", "Serveur et lancement", None,
     ("programme/serveur.py", "programme/verif_coherence.py", "nexus-v.py")),
)
OTHER = ("other", "Sans couche", None)

# Les couleurs des courbes : celles de NEXUS (exigences couvertes : « Réussi, couvert, terminé »), le bleu de la marque.
GREEN, BLUE, INK = "#1D7A46", "#0569A3", "#1d2b36"


def percent(part, total):
    """Un pourcentage arrondi au dixième ; None quand il n'y a rien à compter."""
    return round(100 * part / total, 1) if total else None


def shown(value):
    """Un pourcentage à la française (« 81,2 % »), ou « non mesurée »."""
    return "non mesurée" if value is None else f"{value:.1f}".replace(".", ",") + "\u00a0%"


def number(value):
    """Un nombre avec ses milliers séparés à la française (« 5 936 »)."""
    return f"{value:,}".replace(",", "\u202f")


def layer_of(path):
    """La couche d'un fichier mesuré, d'après son chemin relatif au dossier de NEXUS-V (« programme/metier/regles.py »,
    séparateurs « / » ou « \\ ») : (clé, libellé, objectif)."""
    path = str(path).replace("\\", "/")
    return next(((key, label, goal) for key, label, goal, paths in LAYERS
                 if any(path == p or path.startswith(p + "/") for p in paths)), OTHER)


def summarize(report, date, tool):
    """Le résumé de la couverture du code, d'après le rapport JSON de coverage (`report`) : nombre de fichiers et de
    lignes, pourcentages de lignes et de branches exécutées, en tout et par couche (une couche sans fichier n'est pas
    donnée). `date` : celle de la mesure, `tool` : les outils et leurs versions.
    Exigences : NXV_CONC_REQ_041, NXV_LIVR_REQ_015."""
    layers = {}
    for path, data in report["files"].items():
        key, label, goal = layer_of(path)
        found = layers.setdefault(key, {"layer": key, "label": label, "objective": goal, "files": 0,
                                        "statements": 0, "covered": 0, "branches_total": 0, "branches_covered": 0})
        summary = data["summary"]
        found["files"] += 1
        found["statements"] += summary["num_statements"]
        found["covered"] += summary["covered_lines"]
        found["branches_total"] += summary.get("num_branches", 0)
        found["branches_covered"] += summary.get("covered_branches", 0)
    order = [key for key, *_ in LAYERS] + [OTHER[0]]
    rows = [layers[key] for key in order if key in layers]
    total = {k: sum(row[k] for row in rows) for k in ("files", "statements", "covered", "branches_total",
                                                       "branches_covered")}

    def rates(row):
        return {"lines": percent(row["covered"], row["statements"]),
                "branches": percent(row["branches_covered"], row["branches_total"])}

    return {"measured": date, "tool": tool, "files": total["files"], "statements": total["statements"],
            **rates(total),
            "layers": [{**{k: row[k] for k in ("layer", "label", "objective", "files", "statements")}, **rates(row)}
                       for row in rows]}


def measure(cov, date):
    """Le résumé de la couverture mesurée par `cov` (un coverage.Coverage arrêté, celui de pytest-cov) ; écrit aussi
    le rapport HTML détaillé dans HTML_FOLDER.
    Exigence : NXV_CONC_REQ_041."""
    with tempfile.TemporaryDirectory(prefix="nexus-v-couverture-") as folder:
        path = Path(folder) / "coverage.json"
        cov.json_report(outfile=str(path))
        report = json.loads(path.read_text(encoding="utf-8"))
    cov.html_report(directory=str(HTML_FOLDER), title="NEXUS-V — couverture du code par les tests unitaires")
    tool = ", ".join(f"{name} {metadata.version(name)}" for name in ("coverage", "pytest-cov"))
    return summarize(report, date, tool)


def requirement_counts(counts, failed, partial, passed, untested):
    """Les nombres d'exigences à vérifier par Test pour l'historique, d'après ceux du classeur de couverture
    (`counts` : {statut: nombre}) ; les autres arguments nomment les statuts.
    Exigence : NXV_LIVR_REQ_016."""
    return {"to_verify": sum(counts.values()), "covered": counts.get(passed, 0),
            "partially_covered": counts.get(partial, 0), "failed": counts.get(failed, 0),
            "not_covered": counts.get(untested, 0)}


def current_version(delivery):
    """Le nom de la suite en cours dans l'évolution, d'après la livraison nommée par l'outil de construction
    (« 1.6.3, abc1234 (branche main) ») : sa version, suivie de « (essai) » pour un essai non livrable, qui ne remplace
    pas la livraison de même version ; « cette suite » sans livraison.
    Exigence : NXV_LIVR_REQ_016."""
    version, _, rest = delivery.partition(",")
    if not version.strip():
        return "cette suite"
    return version.strip() + (" (essai)" if "essai" in rest else "")


def read_history(path=HISTORY):
    """Les livraisons de l'historique, dans leur ordre ; aucune quand le fichier manque ou ne se lit pas.
    Exigence : NXV_LIVR_REQ_016."""
    try:
        return list(json.loads(Path(path).read_text(encoding="utf-8")).get("deliveries", []))
    except (OSError, ValueError, AttributeError):
        return []


def with_current(history, current):
    """L'historique suivi de la suite en cours (`current`, une livraison de l'historique) ; une livraison de la même
    version que la suite en cours est remplacée par elle.
    Exigence : NXV_LIVR_REQ_016."""
    return [d for d in history if d.get("version") != current.get("version")] + [current]


def covered_share(delivery):
    """Le pourcentage d'exigences à vérifier par Test couvertes, entièrement ou partiellement, d'une livraison."""
    counts = delivery.get("requirements") or {}
    return percent(counts.get("covered", 0) + counts.get("partially_covered", 0), counts.get("to_verify", 0))


def code_rate(delivery, key):
    """Le pourcentage de lignes (`key` = "lines") ou de branches exécutées d'une livraison, ou None."""
    return (delivery.get("code") or {}).get(key)


def chart(deliveries, series, goal=None):
    """Un graphique d'évolution en SVG, de 0 à 100 %, une abscisse par livraison : series [(libellé, couleur, valeur
    de chaque livraison ou None, tirets ?)], `goal` : un objectif en pointillés. Une valeur absente laisse un trou
    dans la courbe. Une légende suit le graphique.
    Exigence : NXV_LIVR_REQ_016."""
    width, height, left, right, top, bottom = 760, 200, 50, 30, 12, 30
    count = len(deliveries)
    xs = [left + (width - left - right) * (i / (count - 1) if count > 1 else .5) for i in range(count)]

    def y(value):
        return top + (100 - value) * (height - top - bottom) / 100

    out = [f'<svg class="chart" viewBox="0 0 {width} {height}" role="img">']
    for step in range(0, 101, 20):
        out.append(f'<line x1="{left}" x2="{width - right}" y1="{y(step)}" y2="{y(step)}" stroke="#E6EBEF"/>'
                   f'<text x="{left - 8}" y="{y(step) + 4}" text-anchor="end">{step} %</text>')
    if goal is not None:
        out.append(f'<line x1="{left}" x2="{width - right}" y1="{y(goal)}" y2="{y(goal)}" stroke="{INK}" '
                   f'stroke-dasharray="4 3"/>')
    dash = ' stroke-dasharray="6 4"'
    for label, colour, values, dashed in series:
        run = []
        for x, value in [*zip(xs, values), (None, None)]:   # une valeur absente coupe la courbe
            if value is None:
                if len(run) > 1:
                    out.append(f'<polyline points="{" ".join(run)}" fill="none" stroke="{colour}" '
                               f'stroke-width="2.5"{dash if dashed else ""}/>')
                run = []
            else:
                run.append(f"{x:.1f},{y(value):.1f}")
        out += [f'<circle cx="{x:.1f}" cy="{y(value):.1f}" r="4" fill="{colour}"><title>'
                f'{html.escape(str(d.get("version")))} — {html.escape(label)} : {shown(value)}</title></circle>'
                for x, value, d in zip(xs, values, deliveries) if value is not None]
    out += [f'<text x="{x:.1f}" y="{height - 10}" text-anchor="middle">{html.escape(str(d.get("version")))}</text>'
            for x, d in zip(xs, deliveries)]
    out.append("</svg>")

    def key(colour, style):
        return (f'<svg width="26" height="10"><line x1="0" x2="26" y1="5" y2="5" stroke="{colour}" '
                f'stroke-width="2.5"{style}/></svg> ')

    items = [key(colour, dash if dashed else "") + html.escape(label) for label, colour, _, dashed in series]
    if goal is not None:
        items.append(key(INK, ' stroke-width="1" stroke-dasharray="4 3"') + f"Objectif du code : {goal}\u00a0%")
    out.append('<ul class="legend">' + "".join(f"<li>{item}</li>" for item in items) + "</ul>")
    return "".join(out)


def code_section(code):
    """La partie « Couverture du code » du rapport : les taux de lignes et de branches exécutées, en tout et par
    couche, avec l'objectif ; un rappel que le détail par fichier reste sur le poste de développement.
    Exigences : NXV_CONC_REQ_041, NXV_LIVR_REQ_015."""
    out = ['<h2 id="code">Couverture du code</h2>']
    if not code:
        return out + ["<p>Couverture du code non mesurée pour cette suite.</p>"]
    out.append(f"<p>Code Python du programme, mesuré pendant les tests unitaires : <b>{shown(code['lines'])}</b> des "
               f"lignes et <b>{shown(code['branches'])}</b> des branches exécutées. Objectif : "
               f"{OBJECTIVE}\u00a0% des lignes de chaque fichier des règles métier et de l'accès aux données.</p>")
    out.append('<table class="code"><colgroup><col style="width: 25%"><col style="width: 10%">'
               '<col style="width: 10%"><col style="width: 12%"><col style="width: 12%"><col style="width: 31%">'
               '</colgroup><tr><th>Couche</th><th class="n">Fichiers</th><th class="n">Lignes</th>'
               '<th class="n">Lignes exécutées</th><th class="n">Branches exécutées</th>'
               '<th>Lignes (trait : objectif)</th></tr>')
    for row in code["layers"]:
        rate = row["lines"] or 0
        mark = (f'<i class="goal" style="left: {row["objective"]}%"></i>' if row["objective"] is not None else "")
        out.append(f'<tr><td>{html.escape(row["label"])}</td><td class="n">{row["files"]}</td>'
                   f'<td class="n">{number(row["statements"])}</td>'
                   f'<td class="n">{shown(row["lines"])}</td><td class="n">{shown(row["branches"])}</td>'
                   f'<td><div class="meter"><span style="width: {rate}%"></span>{mark}</div></td></tr>')
    out.append(f'<tr class="total"><td>Tout le programme</td><td class="n">{code["files"]}</td>'
               f'<td class="n">{number(code["statements"])}</td>'
               f'<td class="n">{shown(code["lines"])}</td><td class="n">{shown(code["branches"])}</td><td></td></tr>'
               "</table>")
    out.append("<p>Les lignes comptées sont les lignes exécutables (instructions). Une couche sans objectif, comme le "
               "serveur et le lancement, n'est pas exécutée sans navigateur. Le détail fichier par fichier est dans "
               "tests/coverage, sur le poste de développement.</p>")
    return out


def evolution_section(deliveries):
    """La partie « Évolution des couvertures » : un graphique (exigences couvertes, lignes et branches de code,
    objectif) et un tableau, une ligne par livraison, depuis la première de l'historique.
    Exigence : NXV_LIVR_REQ_016."""
    out = ['<h2 id="evolution">Évolution des couvertures</h2><p>Livraison après livraison, depuis la '
           f'{html.escape(str(deliveries[0].get("version")))}. Les exigences couvertes le sont entièrement ou '
           "partiellement.</p>",
           chart(deliveries, [("Exigences couvertes", GREEN, [covered_share(d) for d in deliveries], False),
                              ("Lignes de code", BLUE, [code_rate(d, "lines") for d in deliveries], False),
                              ("Branches de code", BLUE, [code_rate(d, "branches") for d in deliveries], True)],
                 goal=OBJECTIVE),
           '<h3>Chiffres par livraison</h3><table class="evolution"><colgroup>' + "".join(f'<col style="width: {w}%">'
                                                           for w in (10, 12, 15, 14, 10, 12, 13, 14))
           + '</colgroup><tr><th>Version</th><th class="n">Exigences à vérifier</th><th class="n">Couvertes</th>'
           '<th class="n">Partiellement couvertes</th><th class="n">En échec</th><th class="n">Non couvertes</th>'
           '<th class="n">Lignes de code</th><th class="n">Branches de code</th></tr>']
    for d in deliveries:
        counts = d.get("requirements") or {}
        total = counts.get("to_verify", 0)
        covered = counts.get("covered", 0)
        out.append(f'<tr><td>{html.escape(str(d.get("version")))}</td><td class="n">{total}</td>'
                   f'<td class="n">{covered} ({shown(percent(covered, total))})</td>'
                   + "".join(f'<td class="n">{counts.get(k, 0)}</td>' for k in ("partially_covered", "failed",
                                                                               "not_covered"))
                   + f'<td class="n">{shown(code_rate(d, "lines"))}</td>'
                   f'<td class="n">{shown(code_rate(d, "branches"))}</td></tr>')
    out.append("</table>")
    return out


def covered_chart(deliveries):
    """La courbe des exigences couvertes, entièrement ou partiellement, livraison après livraison ; placée avant la
    barre de la couverture des exigences.
    Exigence : NXV_LIVR_REQ_016."""
    return ["<h3>Exigences couvertes, livraison après livraison</h3>",
            chart(deliveries, [("Exigences couvertes, entièrement ou partiellement", GREEN,
                                [covered_share(d) for d in deliveries], False)])]
