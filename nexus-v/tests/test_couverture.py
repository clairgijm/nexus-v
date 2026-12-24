#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de couverture.py et couverture_code.py : le classeur de couverture des exigences écrit à la fin de
la suite de tests, et le rapport d'exécution avec la couverture du code et l'évolution des couvertures.

Exigences : NXV_CONC_REQ_033, NXV_CONC_REQ_036, NXV_CONC_REQ_041, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
"""
import re
from types import SimpleNamespace

import openpyxl

from couverture import FAILED, GAP, PASSED, SKIPPED, SPECIFICATION, UNTESTED, Coverage, cited, read_requirements, status
from couverture_code import (LAYERS, OTHER, ROOT, current_version, layer_of, read_history, requirement_counts,
                             summarize, with_current)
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


def test_an_obsolete_requirement_is_not_to_be_verified(tmp_path):
    """Une exigence obsolète, dont le titre est suivi de « Exigence obsolète, remplacée par … », n'est pas lue : elle
    n'est plus à vérifier, ni comptée.
    Exigence : NXV_CONC_REQ_033."""
    path = tmp_path / "exigences.docx"
    path.write_bytes(word(f"{ALONE} — Ancien titre — Exigence obsolète, remplacée par {TESTED}. : Ancien texte.",
                          "Vérification : Test.", f"{TESTED} — Un titre : Texte.", "Vérification : Test."))
    assert read_requirements(path) == {TESTED: ("Un titre", "Test")}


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
    assert page.count("<table ") == page.count("</table>") == 4


def test_the_report_shows_the_coverage_of_the_requirements(tmp_path):
    """Avec les exigences, le rapport montre la couverture de celles à vérifier par Test, en une barre aux couleurs de
    NEXUS avec le pourcentage de chaque part, puis la couverture exigence par exigence ; les colonnes de tous les
    tableaux des tests ont les mêmes largeurs.
    Exigence : NXV_CONC_REQ_036."""
    coverage = Coverage()
    coverage.collect([item("a.py::un", f"Exigence : {TESTED}."), item("a.py::deux", f"Exigence : {PLANNED}."),
                      item("b.py::trois", f"Exigence : {TESTED}.")])
    for line in (report("a.py::un", "passed"), report("a.py::deux", "skipped", wasxfail="lot 1 : à faire"),
                 report("b.py::trois", "passed")):
        coverage.record(line)
    requirements = {TESTED: ("Testée", "Test"), PLANNED: ("En écart", "Test"), ALONE: ("Sans test", "Test"),
                    SHOWN: ("Montrée", "Démonstration")}
    coverage.write_report(tmp_path / "rapport.html", "1.6.2, abc1234", requirements)
    page = (tmp_path / "rapport.html").read_text(encoding="utf-8")
    assert "3 exigences à vérifier par Test." in page
    legend = re.findall(r'<li><i style="background: (#\w+)"></i>([^:]+) : <b>(\d+)</b> \(([\d,]+ %)\)</li>', page)
    assert legend == [("#1D7A46", "Couverte", "1", "33,3 %"),
                      ("#9FD36B", "Partiellement couverte (écart prévu)", "1", "33,3 %"),
                      ("#8A93A3", "Non couverte (sans test)", "1", "33,3 %")]
    table = page.split('<table class="requirements">')[1].split("</table>")[0]
    assert re.findall(r"<tr><td>(NXV_\w+)</td>.*?>([^<>]+)</td><td class=\"c\">(\d+)</td>", table) == [
        (TESTED, "Couverte", "2"), (PLANNED, "Partiellement couverte", "1"), (ALONE, "Non couverte", "0"),
        (SHOWN, "Non couverte", "0")]
    widths = re.findall(r'<table class="tests"><colgroup>(.*?)</colgroup>', page)
    assert len(widths) == 2 and widths[0] == widths[1]


def coverage_report(files):
    """Un rapport JSON de coverage : {chemin: (lignes, exécutées, branches, exécutées)}."""
    return {"files": {path: {"summary": {"num_statements": a, "covered_lines": b, "num_branches": c,
                                         "covered_branches": d}} for path, (a, b, c, d) in files.items()}}


def test_the_code_coverage_is_given_by_layer():
    """La couverture du code est donnée en tout et par couche, en lignes et en branches exécutées, avec l'objectif des
    couches des règles métier et de l'accès aux données ; un fichier sans couche est rangé à part.
    Exigences : NXV_CONC_REQ_041, NXV_LIVR_REQ_015."""
    code = summarize(coverage_report({"programme\\metier\\regles.py": (100, 90, 20, 15),
                                      "programme/metier/verification.py": (100, 70, 0, 0),
                                      "programme/donnees/nexus_db.py": (50, 50, 10, 10), "nexus-v.py": (50, 0, 10, 0),
                                      "programme/nouveau.py": (10, 5, 0, 0)}), "2026-12-24", "coverage 7.10.7")
    assert (code["files"], code["statements"], code["lines"], code["branches"]) == (5, 310, 69.4, 62.5)
    assert [(r["label"], r["objective"], r["files"], r["statements"], r["lines"], r["branches"])
            for r in code["layers"]] == [("Règles métier", 80, 2, 200, 80.0, 75.0),
                                         ("Accès aux données", 80, 1, 50, 100.0, 100.0),
                                         ("Serveur et lancement", None, 1, 50, 0.0, 0.0),
                                         (OTHER[1], None, 1, 10, 50.0, None)]
    assert (code["measured"], code["tool"]) == ("2026-12-24", "coverage 7.10.7")


def test_every_file_of_the_program_has_a_layer():
    """Chaque fichier Python du programme est rangé dans une couche, une seule, d'après son dossier ou son nom ; chaque
    chemin des couches existe.
    Exigences : NXV_CONC_REQ_012, NXV_CONC_REQ_041."""
    paths = [p for *_, found in LAYERS for p in found]
    assert all((ROOT / p).exists() for p in paths)
    files = [p.relative_to(ROOT).as_posix() for p in (ROOT / "programme").rglob("*.py")
             if "__pycache__" not in p.parts and "_avast_" not in p.parts] + ["nexus-v.py"]
    for path in files:
        assert layer_of(path) != OTHER, path
        assert sum(path == p or path.startswith(p + "/") for p in paths) == 1, path


def test_the_current_suite_follows_the_history(tmp_path):
    """La suite en cours suit les livraisons de l'historique ; elle remplace une livraison de la même version. Un
    historique absent ou illisible n'a aucune livraison.
    Exigence : NXV_LIVR_REQ_016."""
    path = tmp_path / "couvertures-par-livraison.json"
    assert read_history(path) == []
    path.write_text("pas du json", encoding="utf-8")
    assert read_history(path) == []
    path.write_text('{"deliveries": [{"version": "1.6.2"}, {"version": "1.6.3"}]}', encoding="utf-8")
    assert [d["version"] for d in with_current(read_history(path), {"version": "1.6.3", "n": 2})] == ["1.6.2", "1.6.3"]
    assert with_current(read_history(path), {"version": "1.6.3", "n": 2})[-1]["n"] == 2
    assert [current_version(d) for d in ("1.6.3, abc1234 (branche main)", "1.6.3, essai non livrable du 24/12/2026",
                                         "")] == ["1.6.3", "1.6.3 (essai)", "cette suite"]
    assert requirement_counts({PASSED: 5, GAP: 1, UNTESTED: 4}, FAILED, GAP, PASSED, UNTESTED) == {
        "to_verify": 10, "covered": 5, "partially_covered": 1, "failed": 0, "not_covered": 4}


def test_the_real_history_starts_with_the_1_6_2():
    """L'historique gardé dans la gestion de configuration commence à la 1.6.2, avec ses deux couvertures.
    Exigence : NXV_LIVR_REQ_016."""
    first = read_history()[0]
    assert first["version"] == "1.6.2"
    assert first["requirements"]["to_verify"] == 272 and first["code"]["lines"] is not None


def test_the_report_starts_with_its_contents_and_the_code_coverage(tmp_path):
    """Le rapport commence par un sommaire cliquable, puis la couverture du code, en tout et par couche avec
    l'objectif, et l'évolution des couvertures, livraison après livraison : un graphique et un tableau ; une
    couverture absente est « non mesurée ». La courbe des exigences couvertes précède la barre des exigences.
    Exigences : NXV_CONC_REQ_036, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016."""
    coverage = Coverage()
    coverage.collect([item("tests/a.py::un", f"Exigence : {TESTED}."),
                      item("tests/b.py::deux", f"Exigence : {TESTED}.")])
    for line in (report("tests/a.py::un", "passed"), report("tests/b.py::deux", "passed")):
        coverage.record(line)
    code = summarize(coverage_report({"programme/metier/regles.py": (100, 90, 20, 15), "nexus-v.py": (50, 0, 10, 0)}),
                     "2026-12-24", "coverage 7.10.7")
    counts = {"to_verify": 2, "covered": 1, "partially_covered": 0, "failed": 0, "not_covered": 1}
    deliveries = [{"version": "1.6.2", "requirements": counts, "code": None},
                  {"version": "1.6.3", "requirements": {**counts, "covered": 2, "not_covered": 0}, "code": code}]
    coverage.write_report(tmp_path / "rapport.html", "1.6.3, abc1234", {TESTED: ("Testée", "Test")}, code, deliveries)
    page = (tmp_path / "rapport.html").read_text(encoding="utf-8")
    links = re.findall(r'<a href="#([\w-]+)">([^<]+)</a>', page)
    assert links == [("code", "Couverture du code"), ("evolution", "Évolution des couvertures"),
                     ("exigences", "Couverture des exigences"), ("cas", "Résultat des cas"),
                     ("par-exigence", "Couverture exigence par exigence"), ("fichier-1", "a.py"),
                     ("fichier-2", "b.py")]
    assert all(f'id="{anchor}"' in page for anchor, _ in links)
    order = [page.index(t) for t in ('<nav class="toc">', 'id="code"', 'id="evolution"', 'id="exigences"',
                                     "Exigences couvertes, livraison après livraison", '<div class="bar">')]
    assert order == sorted(order)
    assert "<b>60,0\u00a0%</b> des lignes et <b>50,0\u00a0%</b> des branches" in page
    assert re.findall(r'<tr><td>(Règles métier|Serveur et lancement)</td>.*?<i class="goal"', page) == ["Règles métier"]
    table = page.split('<table class="evolution">')[1].split("</table>")[0]
    assert re.findall(r"<tr><td>([\d.]+)</td>", table) == ["1.6.2", "1.6.3"]
    assert table.count("non mesurée") == 2 and "2 (100,0\u00a0%)" in table
    assert page.count('<svg class="chart"') == 2 and "1.6.2 — Exigences couvertes : 50,0\u00a0%" in page


def test_the_report_without_measure_says_so(tmp_path):
    """Sans mesure de la couverture du code, le rapport le dit ; sans historique, il n'a pas d'évolution.
    Exigence : NXV_LIVR_REQ_015."""
    Coverage().write_report(tmp_path / "rapport.html", "1.6.3")
    page = (tmp_path / "rapport.html").read_text(encoding="utf-8")
    assert "Couverture du code non mesurée pour cette suite." in page and 'id="evolution"' not in page
