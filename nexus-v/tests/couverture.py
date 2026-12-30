#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Couverture des exigences par les tests unitaires : un classeur Excel écrit à la fin de la suite complète, et le
rapport d'exécution de la suite (HTML), joint à chaque livraison avec ce classeur.

Les exigences et leur méthode de vérification sont lues dans documentation/exigences-NEXUS-V.docx ; les exigences d'un
test sont celles que cite sa docstring. Le classeur dit quelles exigences ont un test et avec quel résultat. Un test qui
cite une exigence n'en vérifie pas forcément tout le texte.

Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_033, NXV_CONC_REQ_036, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
"""
import html
import platform
import re
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

import openpyxl
import pytest
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from metier.couleurs import DEFAULT_STATES
from couverture_code import code_section, covered_chart, evolution_section

ROOT = Path(__file__).resolve().parent.parent
SPECIFICATION = ROOT / "documentation" / "exigences-NEXUS-V.docx"
WORKBOOK = ROOT / "tests" / "couverture-des-exigences.xlsx"

COUNTS_NAME = "couverture.json"     # les nombres de la synthèse, pour la fenêtre À propos de la livraison (--preuves)
REPORT_NAME = "rapport-des-tests-unitaires.html"     # le rapport d'exécution, écrit avec l'option --preuves

REQUIREMENT = re.compile(r"NXV_[A-Z]+_REQ_\d+")
# Une exigence clé ou spéciale est précédée de son symbole (🔑, ⚠) : les signes avant l'ID sont sautés.
TITLE = re.compile(r"[^\w]*(NXV_[A-Z]+_REQ_\d+) — ([^:]*)")
METHOD = re.compile(r"Vérification\s*:\s*(.*)")
# Une exigence obsolète garde son ID, son titre est rayé et suivi de cette mention : elle n'est plus à vérifier.
OBSOLETE = "Exigence obsolète"

# Résultats d'un test et statuts d'une exigence, du plus grave au moins grave.
FAILED, GAP, PASSED, SKIPPED = "Échec", "Écart prévu", "Réussi", "Non exécuté"
OUTCOMES = (FAILED, GAP, PASSED, SKIPPED)
UNTESTED = "Sans test"
STATUSES = (*OUTCOMES, UNTESTED)
COLOURS = {FAILED: "F8CBAD", GAP: "FFE5C7", PASSED: "C6E9CF", SKIPPED: "E3E6EB", UNTESTED: "E3E6EB"}

# La barre de couverture du rapport, comme celles de NEXUS : (statut d'une exigence, libellé de la part, couleur d'état
# de NEXUS, jeu normal). Un écart prévu laisse l'exigence partiellement couverte. Exigence : NXV_CONC_REQ_036.
BAR = ((PASSED, "Couverte", "passed"), (GAP, "Partiellement couverte (écart prévu)", "partially_passed"),
       (FAILED, "En échec", "failed"), (UNTESTED, "Non couverte (sans test)", "todo"))

# Le statut d'une exigence dans le rapport, d'après le résultat le plus grave de ses tests : une exigence est couverte,
# pas « réussie ». Exigence : NXV_CONC_REQ_036.
REQUIREMENT_STATES = {PASSED: "Couverte", GAP: "Partiellement couverte", FAILED: "En échec", SKIPPED: "Non exécutée",
                      UNTESTED: "Non couverte"}

# Largeurs des colonnes de chaque sorte de tableau, en % : les mêmes d'un tableau à l'autre, pour qu'elles s'alignent.
# Exigence : NXV_CONC_REQ_036.
WIDTHS = {"results": (20, 20, 20, 20, 20), "planned": (45, 55), "requirements": (18, 42, 12, 12, 4, 4, 4, 4),
          "tests": (25, 46, 18, 4, 7)}

PAGE = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><title>{title}</title><style>
body {{ font: 14px "Segoe UI", Arial, sans-serif; margin: 24px; color: #1d2b36; }}
h1 {{ font-size: 22px; }} h2 {{ font-size: 16px; margin-top: 28px; }}
table {{ border-collapse: collapse; width: 100%; table-layout: fixed; }}
th, td {{ border: 1px solid #c9d3da; padding: 4px 8px; text-align: left; vertical-align: top;
          overflow-wrap: anywhere; }}
th {{ background: #d9e8f2; }} td.n, th.n {{ text-align: right; }} td.c, th.c {{ text-align: center; }}
.bar {{ display: flex; height: 28px; border-radius: 6px; overflow: hidden; margin: 8px 0; }}
.bar span {{ display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 600;
             font-size: 12px; white-space: nowrap; overflow: hidden; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 6px 20px; margin: 0; padding: 0; list-style: none; }}
.legend i {{ display: inline-block; width: 12px; height: 12px; border-radius: 3px; margin-right: 6px;
             vertical-align: -1px; }}
h3 {{ font-size: 14px; margin: 18px 0 6px; }}
.toc {{ background: #f3f6f8; border: 1px solid #c9d3da; border-radius: 6px; padding: 10px 16px; margin: 16px 0; }}
.toc ol {{ margin: 6px 0 0; padding-left: 22px; }} .toc li {{ margin: 2px 0; }}
.toc ul {{ columns: 3; margin: 4px 0; padding-left: 18px; font-size: 13px; }}
.toc a {{ color: #0569a3; text-decoration: none; }} .toc a:hover {{ text-decoration: underline; }}
h2[id] {{ scroll-margin-top: 12px; }}
tr.total td {{ font-weight: 600; background: #eef4f8; }}
.meter {{ position: relative; height: 14px; background: #e6ebef; border-radius: 4px; }}
.meter span {{ position: absolute; left: 0; top: 0; bottom: 0; background: #1d7a46; border-radius: 4px; }}
.meter i.goal {{ position: absolute; top: -3px; bottom: -3px; width: 2px; background: #1d2b36; }}
.chart {{ width: 100%; max-width: 760px; font-size: 11px; fill: #1d2b36; }}
.legend svg {{ vertical-align: middle; }}
</style></head><body>
<h1>{title}</h1>
{body}
</body></html>
"""


def read_requirements(path):
    """Les exigences de la spécification : {ID: (titre, méthode de vérification)}, dans l'ordre du document ; une
    exigence obsolète (OBSOLETE après son titre) n'en fait pas partie, comme dans le cahier de test."""
    with zipfile.ZipFile(path) as archive:
        content = archive.read("word/document.xml").decode("utf-8")
    # L'ancien emplacement d'un paragraphe déplacé en mode révision n'est pas lu.
    content = re.sub(r"<w:moveFrom .*?</w:moveFrom>", "", content, flags=re.S)
    found, current = {}, None
    for paragraph in re.findall(r"<w:p[ >].*?</w:p>", content, re.S):
        text = html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)", paragraph))).strip()
        if title := TITLE.match(text):
            current = None if OBSOLETE in title[2] else title[1]
            if current:
                found[current] = (title[2].strip(), "")
        elif current and (method := METHOD.match(text)):
            found[current] = (found[current][0], method[1].strip(" ."))
            current = None
    return found


def cited(function):
    """Les exigences citées par la docstring d'un test, une fois chacune."""
    return list(dict.fromkeys(REQUIREMENT.findall(getattr(function, "__doc__", None) or "")))


def status(outcomes):
    """Le statut d'une exigence : le résultat le plus grave de ses tests."""
    return next((o for o in OUTCOMES if o in outcomes), UNTESTED)


class Coverage:
    """Les tests lancés, leurs exigences et leurs résultats ; un test paramétré compte une fois, avec tous ses cas."""

    def __init__(self):
        self.tests = {}      # {test: {"requirements", "summary", "cases": {cas: résultat}, "reasons"}}

    def collect(self, items):
        """Relève les exigences de chaque test avant son lancement."""
        for item in items:
            doc = (item.function.__doc__ or "").strip()
            test = self.tests.setdefault(item.nodeid.split("[")[0], {
                "requirements": cited(item.function), "cases": {}, "reasons": [],
                "summary": re.sub(r"\s+", " ", re.split(r"\s*Exigences? :", doc)[0])})
            test["cases"][item.nodeid] = SKIPPED

    def record(self, report):
        """Note le résultat d'un cas ; une erreur de préparation ou de nettoyage est un échec."""
        test = self.tests.get(report.nodeid.split("[")[0])
        if test is None:
            return
        if report.failed:
            test["cases"][report.nodeid] = FAILED
        elif report.when == "call" and report.passed:
            test["cases"][report.nodeid] = PASSED
        elif report.skipped and hasattr(report, "wasxfail"):
            test["cases"][report.nodeid] = GAP
            if report.wasxfail not in test["reasons"]:
                test["reasons"].append(report.wasxfail)

    def by_requirement(self):
        """Les tests de chaque exigence citée : {ID: [test]}."""
        found = {}
        for name, test in self.tests.items():
            for number in test["requirements"]:
                found.setdefault(number, []).append(name)
        return found

    def rows(self, requirements):
        """Une ligne par exigence : (ID, titre, méthode, statut, {résultat: nombre de cas}, tests, écarts)."""
        tests_of = self.by_requirement()
        for number, (title, method) in requirements.items():
            names = tests_of.get(number, [])
            outcomes = Counter(o for n in names for o in self.tests[n]["cases"].values())
            reasons = list(dict.fromkeys(r for n in names for r in self.tests[n]["reasons"]))
            yield number, title, method, status(outcomes), outcomes, names, reasons

    def write(self, requirements, path=WORKBOOK):
        """Écrit le classeur ; renvoie le nombre d'exigences de chaque statut parmi celles à vérifier par Test."""
        rows = list(self.rows(requirements))
        book = openpyxl.Workbook()
        self._summary(book.active, rows)
        sheet = self._sheet(book, "Exigences", (
            ("ID", 24), ("Titre", 44), ("Méthode", 18), ("Statut", 14), ("Tests", 8), ("Cas réussis", 12),
            ("Écarts prévus", 14), ("Échecs", 9), ("Écarts", 60), ("Tests qui la citent", 90)))
        for number, title, method, state, outcomes, names, reasons in rows:
            sheet.append([number, title, method, state, len(names), outcomes[PASSED], outcomes[GAP], outcomes[FAILED],
                          "\n".join(reasons), "\n".join(names)])
            self._colour(sheet.cell(sheet.max_row, 4))
        sheet = self._sheet(book, "Tests", (("Test", 90), ("Ce qu'il vérifie", 90), ("Exigences", 50), ("Cas", 8),
                                            ("Résultat", 14)))
        for name, test in self.tests.items():
            sheet.append([name, test["summary"], ", ".join(test["requirements"]), len(test["cases"]),
                          status(test["cases"].values())])
            self._colour(sheet.cell(sheet.max_row, 5))
        sheet = self._sheet(book, "À vérifier", (("Constat", 46), ("Élément", 90)))
        for number, names in sorted(self.by_requirement().items()):
            if number not in requirements:
                sheet.append(["ID cité par un test, absent de la spécification", f"{number} : {', '.join(names)}"])
        for name, test in self.tests.items():
            if not test["requirements"]:
                sheet.append(["Test sans exigence", name])
        for number, (_, method) in requirements.items():
            if not method:
                sheet.append(["Exigence sans méthode de vérification", number])
        for sheet in book:
            for line in sheet.iter_rows(min_row=2):
                for cell in line:
                    cell.alignment = Alignment(vertical="top", wrap_text=True)
        book.save(path)
        return Counter(row[3] for row in rows if "Test" in row[2])

    def write_report(self, path, delivery="", requirements=None, code=None, deliveries=()):
        """Écrit le rapport d'exécution de la suite, une page HTML autonome : la livraison, la date, les versions, un
        sommaire cliquable, la couverture du code (`code` : le résumé de couverture_code.summarize, ou None si elle
        n'a pas été mesurée), l'évolution des couvertures (`deliveries` : les livraisons de l'historique suivies de
        cette suite), la couverture des exigences à vérifier par Test (la courbe des exigences couvertes, puis une
        barre comme celles de NEXUS), les nombres de cas par résultat, les écarts prévus, la couverture exigence par
        exigence, puis chaque test avec son résultat. `requirements` : celles de la spécification
        (read_requirements) ; sans elles, pas de couverture des exigences. Chaque sorte de tableau a ses largeurs de
        colonnes (WIDTHS), les mêmes d'un tableau à l'autre.
        Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_036, NXV_CONC_REQ_041, NXV_LIVR_REQ_010, NXV_LIVR_REQ_015,
        NXV_LIVR_REQ_016."""
        text = html.escape
        cases = Counter(o for test in self.tests.values() for o in test["cases"].values())
        head = [f"<p>{text(label)} : <b>{text(value)}</b></p>" for label, value in (
            ("Livraison", delivery), ("Suite complète lancée le", f"{datetime.now():%d/%m/%Y à %H:%M}"),
            ("Versions", f"Python {platform.python_version()}, pytest {pytest.__version__}, "
                         f"{platform.system()} {platform.release()}")) if value]
        sections, files = [("code", "Couverture du code")], []   # le sommaire : (ancre, titre)
        lines = code_section(code)
        if deliveries:
            sections.append(("evolution", "Évolution des couvertures"))
            lines += evolution_section(list(deliveries))
        rows = list(self.rows(requirements)) if requirements else []
        if rows:
            sections.append(("exigences", "Couverture des exigences"))
            lines += self._coverage_bar([r for r in rows if "Test" in r[2]],
                                        covered_chart(list(deliveries)) if deliveries else [])
        numbers = [*(cases[o] for o in OUTCOMES), sum(cases.values())]
        sections.append(("cas", "Résultat des cas"))
        lines += ['<h2 id="cas">Résultat des cas</h2>',
                  self._table("results", [(o, "n") for o in (*OUTCOMES, "Total")]),
                  "<tr>" + "".join(f'<td class="n">{n}</td>' for n in numbers) + "</tr></table>"]
        planned = [(name, reason) for name, test in self.tests.items() for reason in test["reasons"]]
        if planned:
            sections.append(("ecarts", "Écarts prévus"))
            lines += ['<h2 id="ecarts">Écarts prévus</h2><p>Le programme ne suit pas encore la spécification : chaque '
                      "écart est prévu dans un lot.</p>", self._table("planned", [("Test", ""), ("Écart", "")])]
            lines += [f"<tr><td>{text(name)}</td><td>{text(reason)}</td></tr>" for name, reason in planned]
            lines.append("</table>")
        if rows:
            sections.append(("par-exigence", "Couverture exigence par exigence"))
            lines += ['<h2 id="par-exigence">Couverture exigence par exigence</h2><p>Le statut d\'une exigence est le '
                      "résultat le plus grave de ses tests. Un test qui cite une exigence n'en vérifie pas forcément "
                      "tout le texte.</p>",
                      self._table("requirements", [("ID", ""), ("Titre", ""), ("Méthode", ""), ("Statut", ""),
                                                   ("Tests", "c"), ("Réussis", "c"), ("Écarts", "c"),
                                                   ("Échecs", "c")])]
            for number, title, method, state, outcomes, names, _ in rows:
                lines.append(f"<tr><td>{number}</td><td>{text(title)}</td><td>{text(method)}</td>"
                             f'<td style="background: #{COLOURS[state]}">{REQUIREMENT_STATES[state]}</td>'
                             + "".join(f'<td class="c">{n}</td>' for n in
                                       (len(names), outcomes[PASSED], outcomes[GAP], outcomes[FAILED])) + "</tr>")
            lines.append("</table>")
        current = None
        for name, test in self.tests.items():
            file, _, short = name.partition("::")
            if file != current:
                anchor = f"fichier-{len(files) + 1}"
                files.append((anchor, file))
                lines += [("</table>" if current else "") + f'<h2 id="{anchor}">{text(file)}</h2>',
                          self._table("tests", [("Test", ""), ("Ce qu'il vérifie", ""), ("Exigences", ""),
                                                ("Cas", "c"), ("Résultat", "c")])]
                current = file
            state = status(test["cases"].values())
            lines.append(f"<tr><td>{text(short)}</td><td>{text(test['summary'])}</td>"
                         f"<td>{', '.join(test['requirements'])}</td><td class=\"c\">{len(test['cases'])}</td>"
                         f'<td class="c" style="background: #{COLOURS[state]}">{state}</td></tr>')
        lines.append("</table>" if current else "")
        page = PAGE.format(title="NEXUS-V — Rapport d'exécution des tests unitaires",
                           body="\n".join([*head, self._contents(sections, files), *lines]))
        Path(path).write_bytes(page.encode("utf-8"))

    @staticmethod
    def _contents(sections, files):
        """Le sommaire du rapport, cliquable : ses parties, puis le détail des tests, un lien par fichier de test.
        Exigence : NXV_CONC_REQ_036."""
        link = lambda anchor, title: f'<li><a href="#{anchor}">{html.escape(title)}</a></li>'
        tests = ("<li>Détail des tests<ul>" + "".join(link(a, t.removeprefix("tests/")) for a, t in files)
                 + "</ul></li>") if files else ""
        return ('<nav class="toc"><b>Sommaire</b><ol>' + "".join(link(a, t) for a, t in sections) + tests
                + "</ol></nav>")

    @staticmethod
    def _table(kind, headers):
        """Le début d'un tableau de la sorte `kind` : ses largeurs de colonnes (WIDTHS), son en-tête [(texte, classe)].
        Exigence : NXV_CONC_REQ_036."""
        cols = "".join(f'<col style="width: {w}%">' for w in WIDTHS[kind])
        head = "".join(f'<th class="{css}">{html.escape(label)}</th>' if css else f"<th>{html.escape(label)}</th>"
                       for label, css in headers)
        return f'<table class="{kind}"><colgroup>{cols}</colgroup><tr>{head}</tr>'

    @staticmethod
    def _coverage_bar(rows, curve=()):
        """La couverture des exigences à vérifier par Test : la courbe des exigences couvertes livraison après
        livraison (`curve`, déjà en HTML), puis une barre comme celles de NEXUS : une part par statut (BAR), avec son
        pourcentage, et la légende avec les nombres ; une part vide n'est pas montrée.
        Exigences : NXV_CONC_REQ_036, NXV_LIVR_REQ_016."""
        counts, total = Counter(r[3] for r in rows), len(rows)
        if not total:
            return []
        colours = DEFAULT_STATES["normal"]
        parts = [(label, colours[state], counts[key], 100 * counts[key] / total)
                 for key, label, state in BAR if counts[key]]
        percent = lambda p: f"{p:.1f}".replace(".", ",") + " %"
        # Une part trop étroite garde son pourcentage dans son infobulle et dans la légende.
        segments = "".join(f'<span style="width: {p:.3f}%; background: {colour}" title="{html.escape(label)} : '
                           f'{n} ({percent(p)})">{percent(p) if p >= 6 else ""}</span>'
                           for label, colour, n, p in parts)
        legend = "".join(f'<li><i style="background: {colour}"></i>{html.escape(label)} : <b>{n}</b> '
                         f'({percent(p)})</li>' for label, colour, n, p in parts)
        return [f'<h2 id="exigences">Couverture des exigences</h2><p>{total} exigences à vérifier par Test.</p>',
                *curve, f'<div class="bar">{segments}</div>', f'<ul class="legend">{legend}</ul>']

    @staticmethod
    def _summary(sheet, rows):
        """La synthèse : le nombre d'exigences de chaque statut, par méthode de vérification puis par domaine."""
        sheet.title = "Synthèse"
        sheet.append(["Couverture des exigences par les tests unitaires"])
        sheet["A1"].font = Font(bold=True, size=14)
        sheet.append([f"Suite complète lancée le {datetime.now():%d/%m/%Y à %H:%M}. Un test qui cite une exigence n'en "
                      "vérifie pas forcément tout le texte."])
        groups = (("Méthode de vérification", rows, lambda r: r[2] or "(non donnée)"),
                  ("Domaine (exigences à vérifier par Test)", [r for r in rows if "Test" in r[2]],
                   lambda r: r[0].split("_")[1]))
        for label, chosen, key in groups:
            sheet.append([])
            sheet.append([label, "Exigences", *STATUSES, "Avec un test"])
            for cell in sheet[sheet.max_row]:
                cell.font, cell.fill = Font(bold=True), PatternFill("solid", fgColor="D9E8F2")
            lines = {}
            for row in chosen:
                lines.setdefault(key(row), Counter())[row[3]] += 1
            lines = {**dict(sorted(lines.items())), "Total": Counter(row[3] for row in chosen)}
            for name, counts in lines.items():
                total = sum(counts.values())
                sheet.append([name, total, *(counts[s] for s in STATUSES),
                              (total - counts[UNTESTED]) / total if total else 0])
                sheet.cell(sheet.max_row, 3 + len(STATUSES)).number_format = "0 %"
            for cell in sheet[sheet.max_row]:
                cell.font = Font(bold=True)
        sheet.column_dimensions["A"].width = 42
        for k in range(2, 4 + len(STATUSES)):
            sheet.column_dimensions[get_column_letter(k)].width = 14

    @staticmethod
    def _sheet(book, title, columns):
        """Une feuille avec son en-tête figé et filtrable : colonnes (nom, largeur)."""
        sheet = book.create_sheet(title)
        sheet.append([name for name, _ in columns])
        for k, (_, width) in enumerate(columns, 1):
            sheet.cell(1, k).font = Font(bold=True)
            sheet.cell(1, k).fill = PatternFill("solid", fgColor="D9E8F2")
            sheet.column_dimensions[get_column_letter(k)].width = width
        sheet.freeze_panes = "B2"
        sheet.auto_filter.ref = f"A1:{get_column_letter(len(columns))}1"
        return sheet

    @staticmethod
    def _colour(cell):
        """Le fond d'un statut."""
        cell.fill = PatternFill("solid", fgColor=COLOURS[cell.value])
