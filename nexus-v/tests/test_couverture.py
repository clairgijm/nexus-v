"""Tests unitaires de couverture.py : le classeur de couverture des exigences écrit à la fin de la suite de tests.

Exigence : NXV_CONC_REQ_033.
"""
import re
from types import SimpleNamespace

import openpyxl

from couverture import FAILED, GAP, PASSED, SKIPPED, SPECIFICATION, UNTESTED, Coverage, cited, read_requirements, status
from documents import word

TESTED, FAILING, PLANNED, ALONE, SHOWN = (f"NXV_ESSAI_REQ_{k:03}" for k in range(1, 6))
UNKNOWN = "NXV_ESSAI_REQ_999"


def item(name, doc):
    """Un test relevé par pytest."""
    def function():
        """Le corps du test ne sert pas ici."""
    function.__doc__ = doc
    return SimpleNamespace(nodeid=name, function=function)


def report(name, outcome, when="call", **more):
    """Le compte rendu d'une étape d'un test."""
    return SimpleNamespace(nodeid=name, when=when, failed=outcome == "failed", passed=outcome == "passed",
                           skipped=outcome == "skipped", **more)


def test_the_requirements_are_read_in_the_specification(tmp_path):
    """Chaque exigence est lue avec son titre et sa méthode ; un renvoi dans un texte n'est pas une exigence.
    Exigence : NXV_CONC_REQ_033."""
    path = tmp_path / "exigences.docx"
    path.write_bytes(word(f"{TESTED} — Un titre : Le programme doit suivre {ALONE}.", "Vérification : Test.",
                          f"{ALONE} et {SHOWN}", f"{SHOWN} — Autre titre : Texte.", "Vérification\xa0: Démonstration"))
    assert read_requirements(path) == {TESTED: ("Un titre", "Test"), SHOWN: ("Autre titre", "Démonstration")}


def test_the_real_specification_can_be_read():
    """La spécification du projet donne ses exigences, chacune avec sa méthode de vérification.
    Exigence : NXV_CONC_REQ_033."""
    found = read_requirements(SPECIFICATION)
    assert len(found) > 300 and "NXV_CONC_REQ_033" in found
    assert [number for number, (title, method) in found.items() if not title or not method] == []


def test_the_worst_result_gives_the_status():
    """Le statut d'une exigence est le résultat le plus grave de ses tests.
    Exigence : NXV_CONC_REQ_033."""
    assert status([PASSED, GAP, FAILED]) == FAILED and status([PASSED, GAP]) == GAP
    assert status([SKIPPED, PASSED]) == PASSED and status([]) == UNTESTED
    assert cited(None) == [] and cited(item("a", f"{TESTED}, {TESTED}").function) == [TESTED]


def test_the_workbook_gives_the_coverage(tmp_path):
    """Le classeur donne le statut de chaque exigence, ses tests, et ce qui est à vérifier.
    Exigence : NXV_CONC_REQ_033."""
    coverage = Coverage()
    coverage.collect([item("a.py::un[1]", f"Vérifie ceci.\n    Exigences : {TESTED}, {FAILING}."),
                      item("a.py::un[2]", f"Vérifie ceci.\n    Exigences : {TESTED}, {FAILING}."),
                      item("a.py::deux", f"Exigence : {FAILING}."), item("a.py::trois", f"Exigence : {PLANNED}."),
                      item("a.py::quatre", f"Exigence : {UNKNOWN}."), item("a.py::cinq", None)])
    for line in (report("a.py::un[1]", "passed"), report("a.py::un[2]", "passed"),
                 report("a.py::deux", "failed", "setup"), report("a.py::trois", "skipped", wasxfail="lot 1 : à faire"),
                 report("a.py::quatre", "passed"), report("a.py::cinq", "passed"), report("inconnu", "passed")):
        coverage.record(line)
    requirements = {TESTED: ("T1", "Test"), FAILING: ("T2", "Test"), PLANNED: ("T3", "Test"), ALONE: ("T4", "Test"),
                    SHOWN: ("T5", "Démonstration")}
    counts = coverage.write(requirements, tmp_path / "couverture.xlsx")
    assert counts == {PASSED: 1, FAILED: 1, GAP: 1, UNTESTED: 1}
    book = openpyxl.load_workbook(tmp_path / "couverture.xlsx")
    rows = {r[0]: r[1:] for r in book["Exigences"].iter_rows(min_row=2, values_only=True)}
    assert rows[TESTED][:7] == ("T1", "Test", PASSED, 1, 2, 0, 0)
    assert [rows[n][2] for n in (FAILING, PLANNED, ALONE, SHOWN)] == [FAILED, GAP, UNTESTED, UNTESTED]
    assert rows[PLANNED][7] == "lot 1 : à faire"
    assert [r[1] for r in book["À vérifier"].iter_rows(min_row=2, values_only=True)] == \
        [f"{UNKNOWN} : a.py::quatre", "a.py::cinq"]
    totals = [r for r in book["Synthèse"].iter_rows(values_only=True) if r[0] == "Total"]
    assert [r[1:8] for r in totals] == [(5, 1, 1, 1, 0, 2, 0.6), (4, 1, 1, 1, 0, 1, 0.75)]


def test_the_report_gives_every_test_and_its_result(tmp_path):
    """Le rapport d'exécution donne la livraison, les nombres de cas, les écarts prévus et le résultat de chaque test.
    Exigence : NXV_CONC_REQ_028."""
    coverage = Coverage()
    coverage.collect([item("a.py::un[1]", f"Vérifie <ceci>.\n    Exigence : {TESTED}."), item("a.py::un[2]", ""),
                      item("b.py::deux", f"Exigence : {PLANNED}."), item("b.py::trois", None)])
    for line in (report("a.py::un[1]", "passed"), report("a.py::un[2]", "passed"),
                 report("b.py::deux", "skipped", wasxfail="lot 1 : à faire"), report("b.py::trois", "failed")):
        coverage.record(line)
    coverage.write_report(tmp_path / "rapport.html", "1.6, abc1234")
    page = (tmp_path / "rapport.html").read_text(encoding="utf-8")
    assert "Livraison : <b>1.6, abc1234</b>" in page and "Vérifie &lt;ceci&gt;." in page and TESTED in page
    assert re.findall(r'<td class="n">(\d+)</td>', page)[:5] == ["1", "1", "2", "0", "4"]
    assert re.findall(r"<tr><td>(\w+)</td>.*>([^<]+)</td></tr>", page) == \
        [("un", PASSED), ("deux", GAP), ("trois", FAILED)]
    assert "<td>b.py::deux</td><td>lot 1 : à faire</td>" in page
    assert page.count("<table>") == page.count("</table>") == 4
