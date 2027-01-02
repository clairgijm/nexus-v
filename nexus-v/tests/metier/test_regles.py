#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de regles.py : les pages de règles de chaque type de fichier, établies d'après la configuration.

Exigences : NXV_CONC_REQ_033, NXV_VERIF_REQ_010.
"""
import re

import pytest

from chain import SYSTEM, planned_gap
from metier.regles import (faits_rules_html, fiches_rules_html, justifs_rules_html, plans_rules_html,
                           requirements_rules_html, robot_rules_html, stdhl_rules_html)
from reports import Report, text_of

PAGES = {"requirements": requirements_rules_html, "plans": plans_rules_html, "stdhl": stdhl_rules_html,
         "robot": robot_rules_html, "fiches": fiches_rules_html, "justifs": justifs_rules_html,
         "faits": faits_rules_html}
CHECKS = "Les vérifications"
WAIVABLE = {"stdhl_skip_unknown": ("stdhl", "Exigences inconnues"),
            "stdhl_skip_other_platform": ("stdhl", "Exigences déléguées à une autre plateforme"),
            "stdhl2_skip_gaps": ("stdhl", "exigences associées d'un test absentes"),
            "robot_skip_unknown": ("robot", "Exigences inconnues"),
            "robot_skip_other_platform": ("robot", "Exigences déléguées à une autre plateforme"),
            "robot_skip_gaps": ("robot", "Écart entre exigences déclarées et codées"),
            "skip_non_delegated_req": ("fiches", "Exigences déléguées à une autre plateforme")}


def page(chain, kind):
    """La page de règles d'un type de fichier, lue comme un rapport."""
    return Report({"html": PAGES[kind](chain.config), "summary": None})


def plain(report):
    """Le texte de la page, sur une seule ligne."""
    return re.sub(r"\s+", " ", text_of(report.html.split("</style>")[1]))


@pytest.mark.parametrize("kind", PAGES)
def test_each_check_has_its_severity_and_its_correction(chain, kind):
    """La page donne chaque vérification avec sa sévérité et sa correction, et s'ouvre seule.
    Exigence : NXV_VERIF_REQ_010."""
    report = page(chain, kind)
    checks = report.problems(CHECKS)
    assert len(checks) > 5 and all(severity and text and correction for severity, text, correction in checks)
    assert checks[0][0] == "Bloquant"
    assert not re.search(r'<script|<link|(?:src|href)="', report.html) and report.html.endswith("</html>")


def test_the_severities_are_those_of_the_specification(chain):
    """Seules les six sévérités de la spécification sont utilisées.
    Exigences : NXV_VERIF_REQ_006, NXV_VERIF_REQ_010."""
    used = {severity for kind in PAGES for severity, _, _ in page(chain, kind).problems(CHECKS)}
    assert used <= {"Bloquant", "Dérogation", "À régler", "Ignoré", "À vérifier", "Information"}


@pytest.mark.parametrize("option", WAIVABLE)
def test_a_waivable_rule_follows_its_option(chain, option):
    """La sévérité d'une règle qui accepte une dérogation suit son option, et elle seule ; la ligne est alors en orange.
    Exigences : NXV_VERIF_REQ_010, NXV_VERIF_REQ_013, NXV_CONF_REQ_018."""
    kind, words = WAIVABLE[option]
    for on in (False, True):
        chain.config.update({o: not on for o in WAIVABLE})
        chain.config.update({option: on})
        report = page(chain, kind)
        assert report.severities(CHECKS, words) == ["Dérogation" if on else "Bloquant"]
        waived = [severity for severity, _, _ in report.problems(CHECKS)].count("Dérogation")
        assert report.html.count('<tr class="waived">') == waived


def test_plans_and_requirements_have_no_waiver(chain):
    """Aucune règle des exigences ni des plans n'accepte de dérogation.
    Exigence : NXV_CONF_REQ_018."""
    chain.config.update({option: True for option in WAIVABLE})
    for kind in ("requirements", "plans"):
        assert "Dérogation" not in [severity for severity, _, _ in page(chain, kind).problems(CHECKS)]


def test_the_requirements_page_follows_the_configuration(chain):
    """En-têtes, release, référentiels, règles IADT → MOC et plateformes sont ceux de la configuration.
    Exigences : NXV_VERIF_REQ_010, NXV_IMPORT_REQ_065."""
    report = page(chain, "requirements")
    for text in ("Specification releases", "Délégation", chain.config.get("requirement_regex"), "PLT1, PLT2, TOP",
                 "Aucune exigence en release A."):
        assert text in plain(report), text
    assert re.search(r"<td>A</td><td>MOC2 ou MOC3</td>", report.html)
    # Chaque IADT de la configuration a sa ligne (NXV_IMPORT_REQ_065).
    for code in chain.config.get("iadt"):
        assert re.search(rf"<td>{code}</td><td>MOC", report.html), code


def test_without_moc_the_pages_do_not_ask_for_it(chain):
    """Sans MOC utilisé, ni colonne, ni comparaison de MOC.
    Exigence : NXV_VERIF_REQ_010."""
    assert "IADT, MOC, délégation et validation" in plain(page(chain, "plans"))
    chain.config.update({"use_moc": False})
    for kind in ("requirements", "plans"):
        assert "<td><code>MOC</code>" not in page(chain, kind).html, kind
    assert "MOC vide" not in plain(page(chain, "requirements"))
    assert "IADT, délégation et validation" in plain(page(chain, "plans"))


def test_the_documents_pages_follow_the_configuration(chain):
    """Plateforme de niveau système, présence du STDHL, balises et formats viennent de la configuration.
    Exigence : NXV_VERIF_REQ_010."""
    for kind in ("robot", "fiches"):
        assert f"plateforme de niveau système ({SYSTEM})" in plain(page(chain, kind)), kind
    assert "elles s'appliquent." in plain(page(chain, "fiches"))
    chain.config.update({"process_stdhl": False, "robot_requirements_tag": "@exig&:", "result_property": "Verdict"})
    assert "elles ne s'appliquent pas" in plain(page(chain, "fiches"))
    assert "ne sont pas comparés aux fiches Robot" in plain(page(chain, "robot"))
    assert "<code>@exig&amp;:</code>" in page(chain, "robot").html
    assert "<code>Verdict</code>" in page(chain, "fiches").html


def test_the_requirements_page_gives_the_rule_of_the_corrections(chain):
    """La page dit ce que l'import fait des corrections à la main : remplacées et signalées, sauf les exigences ajoutées
    à la main absentes du fichier, gardées si l'utilisateur ne les supprime pas.
    Exigences : NXV_VERIF_REQ_010, NXV_GEN_REQ_046, NXV_GEN_REQ_053."""
    text = plain(page(chain, "requirements"))
    assert "sont remplacées par le fichier et signalées" in text
    assert "Les exigences ajoutées à la main absentes du fichier sont gardées" in text
    assert "complément" not in text
