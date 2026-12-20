"""Couverture des exigences par les tests unitaires : un classeur Excel écrit à la fin de la suite complète.

Les exigences et leur méthode de vérification sont lues dans documentation/exigences-NEXUS-V.docx ; les exigences d'un
test sont celles que cite sa docstring. Le classeur dit quelles exigences ont un test et avec quel résultat. Un test qui
cite une exigence n'en vérifie pas forcément tout le texte.

Exigence : NXV_CONC_REQ_033.
"""
import html
import re
import zipfile
from collections import Counter
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
SPECIFICATION = ROOT / "documentation" / "exigences-NEXUS-V.docx"
WORKBOOK = ROOT / "tests" / "couverture-des-exigences.xlsx"

REQUIREMENT = re.compile(r"NXV_[A-Z]+_REQ_\d+")
TITLE = re.compile(r"(NXV_[A-Z]+_REQ_\d+) — ([^:]*)")
METHOD = re.compile(r"Vérification\s*:\s*(.*)")

# Résultats d'un test et statuts d'une exigence, du plus grave au moins grave.
FAILED, GAP, PASSED, SKIPPED = "Échec", "Écart prévu", "Réussi", "Non exécuté"
OUTCOMES = (FAILED, GAP, PASSED, SKIPPED)
UNTESTED = "Sans test"
STATUSES = (*OUTCOMES, UNTESTED)
COLOURS = {FAILED: "F8CBAD", GAP: "FFE5C7", PASSED: "C6E9CF", SKIPPED: "E3E6EB", UNTESTED: "E3E6EB"}


def read_requirements(path):
    """Les exigences de la spécification : {ID: (titre, méthode de vérification)}, dans l'ordre du document."""
    with zipfile.ZipFile(path) as archive:
        content = archive.read("word/document.xml").decode("utf-8")
    # L'ancien emplacement d'un paragraphe déplacé en mode révision n'est pas lu.
    content = re.sub(r"<w:moveFrom .*?</w:moveFrom>", "", content, flags=re.S)
    found, current = {}, None
    for paragraph in re.findall(r"<w:p[ >].*?</w:p>", content, re.S):
        text = html.unescape("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)", paragraph))).strip()
        if title := TITLE.match(text):
            current = title[1]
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
