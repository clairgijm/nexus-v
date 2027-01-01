#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Configuration de NEXUS-V, gardée dans un fichier JSON.

Le fichier est un objet JSON découpé en parties, une pour les paramètres généraux et une par type de fichier importé
:

    {
      "general": {"release": "A", "system_platform": "TOP", "server_port": 8000, ...},
      "requirements": {"requirement_regex": "...", "iadt_moc_rules": {...}, "headers_requirements": {...}},
      "plan": {"headers_plan": {...}},
      "stdhl": {"fiche_regex": "...", "headers_stdhl": {...}},
      "robot": {"folder": "robot", "requirements_tag": "@requirements:", ...},
      "fiches": {"test_tag": "TestSuite", "test_case_tag": "TestCase", "step_tag": "TestStep", ...},
      "evolution": {"months": 0, "hidden_tomes": [], "show_stdhl": true, ...}
    }

Types : texte, entier, décimal, booléen, liste de textes, dictionnaire texte -> texte.

Le référentiel commun (tomes, plateformes, iadt, mocs), leurs couleurs et les descriptions des tomes ne sont pas dans
ce fichier : ils sont gardés dans la base SQL (nexus_db.py, fichier nexus-v.db) quand une base est donnée, et restent
accessibles ici comme les autres variables (get, update, to_dict). Une nouvelle base reçoit le référentiel par
défaut, une fois. La release, une seule, est le réglage general.release : « releases » ne fait que la donner. Une
variable absente du fichier prend sa valeur par défaut (DEFAULT_CONFIG), puis y est ajoutée.

Création : quand config.json n'existe pas, il est écrit d'après programme/donnees/config_default.json (CREATION_NAME),
et une base neuve reçoit les référentiels de sa partie « referentiels ». Ce fichier donne chaque réglage, sans release
ni plateforme de niveau système, toutes les options à true, aucune courbe masquée (creation_problems le vérifie ; le
constructeur de l'installeur refuse un fichier qui ne le respecte pas).

Variables :
  slogan                          slogan affiché sous le nom NEXUS-V
  server_port, open_browser       serveur.py
  chart_max_parts                 parts au plus d'un camembert de la page Accueil, NOT RUN
                                  non compté (toujours montré) ; au-delà : « Autres »
  chart_max_parts_platforms       la même chose pour les camemberts à une part par plateforme ; l'un et l'autre de 2 à
                                  CHART_MAX_PARTS
  color_set                       jeu de couleurs utilisé (couleurs.COLOR_SETS : normal, daltonian), partie « couleurs »
                                  du fichier comme les quatre suivants, réglés dans Configuration > Général
  state_colors_normal,            couleur (#rrggbb) de chaque état (couleurs.STATES) dans chaque jeu ; tout le reste
  state_colors_daltonian          s'en déduit (couleurs.py)
  palette_normal,                 les 15 couleurs données aux tomes, plateformes, IADT et MOC : celle d'une valeur
  palette_daltonian               ajoutée dans le jeu normal, celle du rang de la valeur dans le jeu pour daltoniens
  show_qualified,                 parts des exigences qualifiées et hors scope montrées dans tous les affichages
  show_out_of_scope               (statistiques, camemberts ; réglées dans Configuration > Exigences)
  show_*_chart                    camemberts montrés sur la page d'accueil, réglés par les interrupteurs de la page :
    show_platform_chart           « Exigences par plateforme »
    show_iadt_chart               « Exigences par IADT »
    show_moc_chart                « Exigences par MOC » (seulement quand le MOC est utilisé, use_moc)
    show_coverage_chart           « Couverture par les fiches »
    show_results_chart            « Résultats globaux » (toutes plateformes)
    show_system_results_chart     « Résultats » de la plateforme de niveau système
  evolution_*                     choix d'affichage de la page Évolution, réglés dans la page elle-même (partie
                                  « evolution » du fichier) :
    evolution_months              période montrée : les relevés des N derniers mois (0 : tous)
    evolution_hidden_tomes        courbes masquées dans les graphiques de couverture : noms de tome, et
                                  EVOLUTION_TOTAL pour la courbe de l'ensemble des tomes
    evolution_show_stdhl,         graphiques montrés : couverture des tomes par le STDHL, par les fiches,
    evolution_show_fiches,        nombre de fichiers de résultats (tests), nombre de test cases
    evolution_show_tests,         nombre de test cases, résultats des tests
    evolution_show_test_cases,
    evolution_show_results
  requirements_show_*             colonnes montrées dans la page Exigences, réglées par les interrupteurs de la page
                                  (partie « requirements » du fichier, show_*) : requirements_show_iadt,
                                  requirements_show_moc, requirements_show_key, requirements_show_special,
                                  requirements_show_facts (faits techniques), requirements_show_results (résultat
                                  des tests ou des justificatifs)
  requirement_regex               forme d'un numéro d'exigence
  fiche_regex                     nom d'une fiche (test) dans un paragraphe d'un STDHL
  stdhl2_*                        STDHL de format 2 (un document, sans tableau STDHL) :
    stdhl2_test_regex             titre d'un test, groupe 1 = nom du test (« TEST-001 : ZOULOU »)
    stdhl2_requirements_label     libellé qui ouvre la liste « Exigences associées » d'un test (la liste la termine)
    stdhl2_test_case_regex        début d'un test case : les exigences de ses phases sont la couverture du test
    stdhl2_skip_gaps              écart entre les exigences associées d'un test et celles de ses test cases : non,
                                  le fichier est refusé ; oui, l'écart est signalé (Dérogation)
  stdhl_skip_unknown              STDHL des deux formats, exigence citée qui n'est pas dans la base : non, le fichier
                                  est refusé ; oui, elle est signalée (Dérogation) et non importée
  stdhl_skip_other_platform       STDHL des deux formats, exigence citée déléguée à une autre plateforme que celle de
                                  niveau système : non, le fichier est refusé ; oui, elle est signalée (Dérogation)
                                  et non importée
  robot_*                         fiches Robot (code Robot Framework qui produit les fichiers de résultats XML), partie
                                  « robot » du fichier :
    robot_test_name_regex         nom du test d'après le nom du fichier (sans .robot), groupe 1 (une date en tête
                                  est laissée de côté)
    robot_test_cases_section      en-tête de la section des test cases (casse et espaces ignorés)
    robot_variables_section       en-tête de la section des variables ${nom}
    robot_documentation_keyword   mot de la documentation de la section *** Settings *** ; ses lignes « ... »
                                  la continuent
    robot_requirements_tag        balise de cette documentation qui liste les exigences de la fiche (déclarées)
    robot_requirements_param      paramètre des mots clés des test cases qui donne les exigences codées
                                  (requirements=…)
    robot_skip_unknown            exigence citée qui n'est pas dans la base : oui, elle est signalée (Dérogation) et
                                  non importée ; non, le fichier est refusé
    robot_skip_other_platform     exigence citée déléguée à une autre plateforme que celle de niveau système : oui,
                                  elle est signalée (Dérogation) et non importée ; non, le fichier est refusé
    robot_skip_gaps               écart entre les exigences déclarées (documentation) et codées (paramètre des
                                  exigences) : oui, il est signalé (Dérogation) ; non, le fichier est refusé
  release_separator_regex         séparateur des releases dans une cellule d'un fichier d'exigences
  code_separator_regex            séparateur des codes IADT et MOC dans une cellule d'un plan
  plan_validation_to_qualify      texte de la colonne Validation d'un plan pour une exigence à qualifier,
  plan_validation_qualified       déjà qualifiée,
  plan_validation_out_of_scope    hors scope (casse et accents ignorés)
  iadt_moc_rules                  MOC attendus pour chaque IADT, dans le fichier d'exigences (un autre MOC le refuse)
  et
                                  dans un plan : au moins un ; un autre MOC, ou aucun, est à régler à l'import
  test_tag                        fichiers de résultats (XML) : balise d'un test ; elle contient
  test_case_tag                   la balise d'un test case, qui contient
  step_tag                        la balise de ses étapes
  title_property                  propriété du nom d'un test case (et d'un test sans attribut name)
  requirement_property            propriété des exigences testées (étapes, test case, test)
  result_property                 propriété du résultat d'une étape (PASSED, FAILED)
                                  (pour fiche_regex : groupe 1 s'il y en a un, sinon toute la
                                  correspondance)
  use_moc                         MOC utilisé (onglet Général) : non, la colonne MOC n'est ni recherchée ni
                                  lue (exigences, plans) et le MOC n'est ni contrôlé ni montré ; se décoche à tout
                                  moment, ne se coche que tant qu'aucune exigence n'est importée
  use_faits, use_justifs          faits techniques, justificatifs utilisés (onglet Général) : non, ils sont ignorés et
                                  masqués, sans être supprimés ; se changent à tout moment
  process_plan, process_stdhl,    processus retenu pour la release (onglet Général) : étapes Plan
  process_robot                   d'acceptation, STDHL et Robot vérifiées ou non ; quand le STDHL entre dans le processus
                                  ou en sort, les fiches enregistrées sont relues (avec ou sans ses règles)
  skip_non_delegated_req          une exigence déléguée à une autre plateforme que celle d'un fichier de fiches :
                                  ignorée (signalée Dérogation) au lieu de refuser le fichier (onglet Résultats).
                                  Une exigence inconnue de la base refuse les fiches de la plateforme de niveau
                                  système ; dans celles des autres plateformes, elle est ignorée (une information)
  system_platform                 la plateforme de niveau système (paramètre général) : les STDHL s'appliquent à
  elle,
                                  seules les exigences qui lui sont déléguées sont attendues dans un STDHL, seules ses
                                  fiches sont vérifiées par rapport aux tests du STDHL. Non définie par défaut (aucune
                                  exigence attendue dans un STDHL) ; seulement une plateforme des délégations des
                                  exigences importées
  release                         release unique de la base (ne change que tant qu'aucun fichier n'est importé)
  base_id                         identifiant unique de la base (partie « general ») : donné quand il est vide, à la
                                  création de la base et à sa migration vers la 1.8, puis jamais changé ; la page ne
                                  peut pas le modifier, et la liste des bases le garde avec le dossier
  stdhl_hide_file                 page STDHL : colonne du fichier masquée (partie « stdhl », hide_file), réglée par la
                                  page et retrouvée à l'ouverture suivante
  stdhl_skip_no_fiche             STDHL au format 1 sans aucune fiche reconnue : oui, il est signalé (Dérogation) et
                                  importé sans tests demandés ; non, il est refusé (« Ignorer les STDHL sans fiche »)
  evolution_ft_total              page Évolution : une seule courbe, le total des faits techniques ; non, une courbe
                                  par sévérité (interrupteur « Par sévérité » de la page, à l'envers)
  tomes                           tomes auxquels appartiennent les fichiers d'exigences
  platforms                       plateformes de test (délégations)
  iadt                            codes IADT -> signification
  mocs                            codes MOC -> description
  headers_requirements            en-têtes attendus dans le fichier d'exigences (ligne 1)
  headers_plan                    en-têtes attendus dans les tableaux des plans d'acceptation
  headers_stdhl                   en-têtes attendus dans les tableaux des STDHL
  headers_justifs                 en-têtes attendus dans un fichier de justificatifs (ligne 1)
  headers_faits                   en-têtes attendus dans un fichier de faits techniques (ligne 1)
                                  Chacun est une liste ordonnée « texte d'en-tête -> champ » : le champ
                                  que NEXUS-V lit dans la colonne (HEADER_FIELDS : id, title, releases, validation,
                                  iadt, moc, delegation, is_key, is_special ; exigence, iadt, moc, delegation ;
                                  requirements ; requirement, method, reference, conclusion, date ; number,
                                  description, severity, requirements) ; ces colonnes sont obligatoires, sauf celles de
                                  OPTIONAL_HEADER_FIELDS (clé, spéciale), qui peuvent manquer dans le fichier.
                                  Les autres colonnes sont « check » (vérifiées pour valider le tableau) ou « ignore »
                                  (seulement documentées) ; elles peuvent être ajoutées ou retirées. Un en-tête est
                                  reconnu quand il contient le texte attendu, casse et accents ignorés.

Exigences : NXV_CONF_REQ_004, NXV_CONF_REQ_011, NXV_CONF_REQ_012, NXV_CONF_REQ_013,
NXV_CONF_REQ_019, NXV_CONF_REQ_021, NXV_CONF_REQ_031.
"""
import copy
import json
import os
import re
import threading
import unicodedata
import uuid
from pathlib import Path
from typing import Any, Optional

from metier.couleurs import (COLOR_SETS, DEFAULT_PALETTES, DEFAULT_STATES, MINIMUM_GAP, STATES, by_rank, color_set,
                             is_color)
from donnees.nexus_db import OBSOLETE_SETTINGS, error_text

# Les mêmes valeurs que config_default.json, le fichier d'une installation neuve (NXV_CONF_REQ_014).
# Exigences : NXV_CONF_REQ_012, NXV_CONF_REQ_013, NXV_CONF_REQ_018, NXV_CONF_REQ_019.
# Parts au plus d'un camembert (chart_max_parts, chart_max_parts_platforms) : au-delà, les couleurs des palettes (15)
# reviendraient.
# Exigence : NXV_CONF_REQ_019.
CHART_MAX_PARTS = 15
DEFAULT_CONFIG = {
    "slogan": "Le fil d’Ariane de la traçabilité, de la spécification à l'essai",
    "server_port": 8000,
    "open_browser": True,
    "chart_max_parts": 6,
    "chart_max_parts_platforms": 15,   # camemberts par plateforme : 15 plateformes au plus (hors parts réservées)
    # Couleurs (Configuration > Général) : le jeu utilisé, puis les couleurs d'état et la palette de chaque jeu.
    # Exigences : NXV_CONF_REQ_020, NXV_CONF_REQ_021, NXV_CONF_REQ_023.
    "color_set": "normal",
    **{f"state_colors_{name}": colors for name, colors in DEFAULT_STATES.items()},
    **{f"palette_{name}": colors for name, colors in DEFAULT_PALETTES.items()},
    # Parts des exigences qualifiées et hors scope montrées dans tous les affichages : statistiques et camemberts
    # (Configuration > Exigences).
    "show_qualified": True,
    "show_out_of_scope": True,
    # Camemberts montrés sur la page d'accueil (interrupteurs de la page).
    "show_platform_chart": True,
    "show_iadt_chart": True,
    "show_moc_chart": True,
    "show_coverage_chart": True,
    "show_results_chart": True,
    "show_system_results_chart": True,
    # Colonnes montrées dans la page Exigences (interrupteurs de la page).
    "requirements_show_iadt": True,
    "requirements_show_moc": True,
    "requirements_show_key": True,
    "requirements_show_special": True,
    "requirements_show_facts": True,
    "requirements_show_results": True,
    # Page Évolution : période montrée en mois (0 : tous les relevés), courbes masquées (noms de tome, et
    # EVOLUTION_TOTAL pour l'ensemble des tomes), graphiques montrés.
    "evolution_months": 0,
    "evolution_hidden_tomes": [],
    "evolution_show_stdhl": True,
    "evolution_show_fiches": True,
    "evolution_show_tests": True,
    "evolution_show_test_cases": True,
    "evolution_show_results": True,
    # Courbe des faits techniques : le total (oui) ou une courbe par sévérité (non). Nommé à l'envers de l'interrupteur
    # « Par sévérité » de la page, pour que toutes les options soient à oui par défaut (config_default.json).
    # Exigence : NXV_EVOL_REQ_009.
    "evolution_ft_total": True,
    # Deux formes, regroupées pour que \b borne les deux : SSS_[T<n°>_]<fonctionnalités>_REQ_<n°> (la partie T<n°>_
    # facultative), et HQ1/2_WF_<n°>[_REQ_<n°>] (la barre oblique fait partie du nom).
    "requirement_regex": r"\b(?:SSS_(?:T\d+_)?[A-Za-z0-9_-]+?_REQ_\d+|SOL_PREPA_ER_[EN]_\d+|HQ1/2_WF_\d+(?:_REQ_\d+)?)\b",
    # STDHL : fiche de test SYS_<type>_<fonctionnalités>_<n°> en début de paragraphe (éventuellement après une
    # numérotation).
    "fiche_regex": r"^\s*(?:[\d.]+\s+)?(SYS_[A-Za-z0-9-]+_[A-Za-z0-9_-]+?_\d+)(?![A-Za-z0-9_])",
    # STDHL de format 2 : pas de tableau, un titre par test, puis des parties étiquetées (libellés : casse et accents
    # ignorés).
    "stdhl2_test_regex": r"^\s*([A-Za-z][A-Za-z0-9_-]*?[_-]\d+)\s*:",
    "stdhl2_requirements_label": "Exigences associées",
    "stdhl2_test_case_regex": r"(?i)^\s*TEST CASE\s*#\s*\d+",
    # STDHL format 2 : coché, un écart entre les exigences associées d'un test et celles de ses test cases ne refuse
    # plus le fichier ; il est signalé (Dérogation), le test couvrant les exigences de ses test cases.
    "stdhl2_skip_gaps": True,
    # STDHL des deux formats : coché, une exigence citée qui n'est pas dans la base ne refuse plus le fichier ; elle est
    # signalée (Dérogation) et n'est pas importée.
    "stdhl_skip_unknown": True,
    # STDHL des deux formats : coché, une exigence citée déléguée à une autre plateforme que celle de niveau système ne
    # refuse plus le fichier ; elle est signalée (Dérogation) et n'est pas importée.
    "stdhl_skip_other_platform": True,
    # STDHL au format 1 : coché, un STDHL où aucune fiche n'est reconnue n'est plus refusé ; il est signalé
    # (Dérogation) et importé sans tests demandés. Exigence : NXV_IMPORT_REQ_076.
    "stdhl_skip_no_fiche": True,
    # Page STDHL : colonne du fichier masquée ; nommé ainsi pour être à oui par défaut. Exigence : NXV_STDHL_REQ_003.
    "stdhl_hide_file": True,
    # Fiches Robot : le nom du test est celui du fichier (une date en tête laissée de côté) ; les exigences sont
    # listées par la balise @requirements: de la documentation de *** Settings ***, et codées par le paramètre
    # requirements= des mots clés des test cases, en clair ou par des variables ${nom} de la section des variables.
    # Une exigence inconnue ou d'une autre plateforme est signalée et ignorée.
    "robot_test_name_regex": r"^(?:\d{4}-\d{2}-\d{2}[_-])?(.+)$",
    "robot_test_cases_section": "*** Test Cases ***",
    "robot_variables_section": "*** Variables ***",
    "robot_documentation_keyword": "Documentation",
    "robot_requirements_tag": "@requirements:",
    "robot_requirements_param": "requirements",
    "robot_skip_unknown": True,
    "robot_skip_other_platform": True,
    "robot_skip_gaps": True,
    # Dossier des fichiers importés (relatif au dossier de NEXUS-V) et son sous-dossier pour chaque type de fichier.
    "storage_dir": ".",
    "requirements_folder": "exigences",
    "plan_folder": "plans",
    "stdhl_folder": "stdhl",
    "robot_folder": "robot",
    "fiches_folder": "fiches",
    "justifs_folder": "justificatifs",
    "faits_folder": "faits-techniques",
    # Séparateurs dans une cellule, en expressions régulières.
    "release_separator_regex": r",",
    "code_separator_regex": r"[,;+\s]+",
    # Valeurs de la colonne Validation d'un plan pour chaque validation d'exigence (à figer : ces réglages partiront).
    "plan_validation_to_qualify": "à qualifier",
    "plan_validation_qualified": "déjà qualifiée",
    "plan_validation_out_of_scope": "hors scope",
    # Règles IADT / MOC : pour chaque code IADT, les codes MOC attendus (au moins l'un d'eux, et aucun autre).
    "iadt_moc_rules": {"D": ["MOC4"], "T": ["MOC4"], "I": ["MOC7"], "A": ["MOC2", "MOC3"]},
    # Résultats (XML, export de l'outil de campagne) : un test contient des test cases, qui contiennent des
    # étapes ; le nom, les exigences testées et le résultat sont des propriétés <Property name="...">.
    "test_tag": "TestSuite",
    "test_case_tag": "TestCase",
    "step_tag": "TestStep",
    "title_property": "Title",
    "requirement_property": "VerifiedRequirements",
    "result_property": "RunResult",
    "system_platform": "",
    # Processus retenu pour la release : les étapes Plan d'acceptation, STDHL et Robot sont facultatives (Exigences et
    # Résultats toujours là). Retenues par défaut.
    "process_plan": True,
    "use_moc": True,
    "use_faits": True,
    "use_justifs": True,
    "process_stdhl": True,
    "process_robot": True,
    # Exigences non déléguées : cochée, une exigence déléguée à une autre plateforme que celle d'un fichier de fiches
    # ne le refuse plus ; ses données sont ignorées (signalées Dérogation dans le rapport).
    "skip_non_delegated_req": True,
    # La release sur laquelle travaille la base : chaque exigence importée et chaque fichier importé lui appartient.
    "release": "",
    # Identifiant unique de la base, donné quand il est vide (une base neuve, ou migrée d'une version qui n'en avait
    # pas), puis jamais changé. Exigence : NXV_CONF_REQ_031.
    "base_id": "",
    "tomes": [],
    # Les méthodes de test s'écrivent « V&V [PLATEFORME] : ... ».
    "platforms": [],
    "iadt": {"I": "Inspection", "A": "Analyse", "D": "Démonstration", "T": "Test"},
    "mocs": {f"MOC{i}": "" for i in range(10)},
    # En-têtes attendus des tableaux, dans l'ordre : texte d'en-tête → champ lu (« check » = colonne seulement
    # vérifiée).
    # Une cellule d'en-tête doit contenir le texte (casse et accents ignorés).
    "headers_requirements": {"ID": "id", "Titre": "title", "Specification releases": "releases",
                             "Validation releases": "validation", "IADT": "iadt", "MOC": "moc",
                             "Délégation": "delegation", "Clé": "is_key", "Spéciale": "is_special"},
    "headers_plan": {"Exigence": "exigence", "Méthode": "ignore", "IADT": "iadt", "MOC": "moc", "Délégation": "delegation",
                     "Validation": "validation"},
    "headers_stdhl": {"Description du test": "check", "Résultat attendu": "check", "Exigences associées": "requirements"},
    "headers_justifs": {"ID": "requirement", "Méthode": "method", "Référence": "reference",
                        "Conclusion": "conclusion", "Date": "date"},
    "headers_faits": {"Numéro": "number", "Description": "description", "Sévérité": "severity",
                      "Exigences": "requirements"},
}

# Champs que NEXUS-V lit dans les colonnes de chaque réglage d'en-têtes, avec le libellé montré par la page
# Configuration : chacun doit être donné par exactement une colonne. La page reçoit cette liste (to_dict,
# « header_fields ») : elle n'en garde pas de copie.
HEADER_FIELDS = {
    "headers_requirements": {
        "id": "Identifiant de l'exigence",
        "title": "Titre",
        "releases": "Specification releases (conserve les exigences de la release de la base)",
        "validation": "Validation releases (à qualifier, qualifiée ou hors scope)",
        "iadt": "IADT",
        "moc": "MOC",
        "delegation": "Délégation",
        "is_key": "Exigence clé (oui ; non sinon)",
        "is_special": "Exigence spéciale (oui ; non sinon)",
    },
    "headers_plan": {"exigence": "numéros d'exigence (le titre n'est pas lu)", "iadt": "IADT", "moc": "MOC",
                     "delegation": "Délégation", "validation": "Validation (à qualifier, déjà qualifiée ou hors scope)"},
    "headers_stdhl": {"requirements": "Exigences associées"},
    "headers_justifs": {"requirement": "ID de l'exigence", "method": "Méthode (Analyse ou Inspection, ou A, I)",
                        "reference": "Référence du document", "conclusion": "Conclusion (conforme ou non conforme)",
                        "date": "Date (JJ/MM/AAAA)"},
    "headers_faits": {"number": "Numéro du fait technique", "description": "Description du fait technique",
                      "severity": "Sévérité (Bloquant, Majeur ou Mineur)",
                      "requirements": "ID des exigences (séparés par une virgule, un point-virgule ou un retour à la "
                                      "ligne)"},
}
# Champs dont la colonne peut manquer dans le fichier importé : ils sont alors faux pour toutes ses exigences.
OPTIONAL_HEADER_FIELDS = ("is_key", "is_special")

# Parties du fichier et leurs variables, toujours écrites : le fichier montre chaque réglage, et toutes les règles pour
# décoder les fichiers importés. Les autres variables (réglages de l'installation) restent à la racine du fichier.
# Une partie fait correspondre les noms écrits dans le fichier aux variables : dans une partie, un nom n'a pas besoin de
# préfixe (« folder »).
SECTIONS = {
    "general": {n: n for n in ("release", "system_platform", "base_id", "process_plan", "process_stdhl", "process_robot",
                               "use_moc", "use_faits", "use_justifs",
                               "slogan", "server_port",
                               "open_browser", "chart_max_parts", "chart_max_parts_platforms",
                               "show_platform_chart", "show_iadt_chart", "show_moc_chart",
                               "show_coverage_chart", "show_results_chart", "show_system_results_chart",
                               "show_qualified", "show_out_of_scope",
                               "storage_dir")},
    "requirements": {"folder": "requirements_folder",
                     **{n: n for n in ("requirement_regex", "release_separator_regex",
                                       "iadt_moc_rules",
                                       "headers_requirements")},
                     **{n: f"requirements_{n}" for n in ("show_iadt", "show_moc", "show_key", "show_special",
                                                         "show_facts", "show_results")}},
    "plan": {"folder": "plan_folder",
             **{n: n for n in ("code_separator_regex",
                               "plan_validation_to_qualify", "plan_validation_qualified",
                               "plan_validation_out_of_scope", "headers_plan")}},
    "stdhl": {"folder": "stdhl_folder",
              **{n: n for n in ("fiche_regex", "headers_stdhl",
                                "stdhl2_test_regex", "stdhl2_requirements_label",
                                "stdhl2_test_case_regex", "stdhl2_skip_gaps", "stdhl_skip_unknown",
                                "stdhl_skip_other_platform", "stdhl_skip_no_fiche")},
              "hide_file": "stdhl_hide_file"},
    "robot": {"folder": "robot_folder",
              **{n: f"robot_{n}" for n in ("test_name_regex", "test_cases_section", "variables_section",
                                           "documentation_keyword", "requirements_tag", "requirements_param")},
              **{n: n for n in ("robot_skip_unknown", "robot_skip_other_platform", "robot_skip_gaps")}},
    "fiches": {"folder": "fiches_folder", **{n: n for n in ("test_tag", "test_case_tag", "step_tag",
                                                            "title_property", "requirement_property",
                                                            "result_property", "skip_non_delegated_req")}},
    "justificatifs": {"folder": "justifs_folder", "headers_justifs": "headers_justifs"},
    "faits_techniques": {"folder": "faits_folder", "headers_faits": "headers_faits"},
    "couleurs": {n: n for n in ("color_set", "state_colors_normal", "palette_normal", "state_colors_daltonian",
                                "palette_daltonian")},
    "evolution": {n: f"evolution_{n}" for n in ("months", "hidden_tomes", "show_stdhl", "show_fiches", "show_tests",
                                                "show_test_cases", "show_results", "ft_total")},
}

# Nom de la courbe de l'ensemble des tomes dans evolution_hidden_tomes (page Évolution) : il ne peut pas être celui
# d'un tome.
EVOLUTION_TOTAL = "*"
# Périodes proposées pour la page Évolution, en mois (0 : tous les relevés).
EVOLUTION_MONTHS = (0, 1, 3, 6, 12, 24)
SECTION_VARIABLES = tuple(var for names in SECTIONS.values() for var in names.values())

# Variables qui contiennent le nom d'un sous-dossier du dossier des fichiers.
FOLDER_VARIABLES = ("requirements_folder", "plan_folder", "stdhl_folder", "robot_folder", "fiches_folder",
                    "justifs_folder", "faits_folder")

# Variables qui contiennent le nom d'une balise XML, ou d'une propriété (attribut name d'une balise Property), des
# fichiers de résultats.
TAG_VARIABLES = ("test_tag", "test_case_tag", "step_tag", "title_property", "requirement_property", "result_property")

# Variables qui contiennent une expression régulière.
REGEX_VARIABLES = ("requirement_regex", "fiche_regex",
                   "release_separator_regex", "code_separator_regex",
                   "stdhl2_test_regex", "stdhl2_test_case_regex", "robot_test_name_regex")

# Variables gardées dans la base SQL (nexus_db.py) plutôt que dans le fichier JSON.
REFERENTIALS = ("tomes", "platforms", "iadt", "mocs")
# Refus d'un changement de la plateforme de niveau système quand un STDHL est importé (NXV_CONF_REQ_029).
STDHL_LOCK = ("la plateforme de niveau système ne peut changer que si aucun STDHL n'est importé : supprimer d'abord "
              "les STDHL")
# Refus d'un changement de l'identifiant de la base (NXV_CONF_REQ_031).
BASE_ID_LOCK = "l'identifiant de la base ne peut pas être modifié"
# Données calculées que to_dict ajoute pour la page : jamais enregistrées.
COMPUTED_VALUES = ("system_platforms", "header_fields", "chart_colors", "color_choices")

# Fichier de création : le config.json d'une installation neuve, et les référentiels d'une base neuve (partie
# « referentiels »), livré avec le programme.
CREATION_NAME = "config_default.json"
CREATION_PATH = Path(__file__).resolve().parent / CREATION_NAME
CREATION_REFERENTIALS = "referentiels"


def creation_values(path=CREATION_PATH) -> dict:
    """Les valeurs du fichier de création, par variable (parties dépliées, référentiels compris) ; ValueError s'il
    manque ou n'est pas un JSON de parties."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"{Path(path).name} illisible : {error_text(e)}") from None
    if not isinstance(data, dict) or not all(isinstance(v, dict) for v in data.values()):
        raise ValueError(f"{Path(path).name} : chaque partie doit être un objet JSON")
    values = {}
    for part, content in data.items():
        names = SECTIONS.get(part, {}) if part != CREATION_REFERENTIALS else {n: n for n in REFERENTIALS}
        for key, value in content.items():
            values[names.get(key, f"{part}.{key}")] = value
    return values


def creation_problems(path=CREATION_PATH) -> list:
    """Ce qui ne va pas dans le fichier de création ([] : rien) : réglages en trop ou manquants (par rapport à
    DEFAULT_CONFIG), type différent, release, plateforme de niveau système ou identifiant de base rempli, option à
    false, courbe masquée dans evolution.hidden_tomes.
    Exigences : NXV_CONF_REQ_014, NXV_CONF_REQ_031."""
    try:
        values = creation_values(path)
    except ValueError as e:
        return [str(e)]
    problems = []
    extra = sorted(set(values) - set(DEFAULT_CONFIG))
    missing = sorted(set(DEFAULT_CONFIG) - set(values))
    if extra:
        problems.append("réglages inconnus : " + ", ".join(extra))
    if missing:
        problems.append("réglages manquants : " + ", ".join(missing))
    for name, value in values.items():
        if name in DEFAULT_CONFIG and type_name(value) != type_name(DEFAULT_CONFIG[name]):
            problems.append(f"{name} : {type_name(value)} au lieu de {type_name(DEFAULT_CONFIG[name])}")
        elif isinstance(value, bool) and not value:
            problems.append(f"{name} : toutes les options doivent être à true")
    for name in ("release", "system_platform"):
        if values.get(name):
            problems.append(f"{name} doit être vide (réglé par l'utilisateur après l'installation)")
    if values.get("base_id"):
        problems.append("base_id doit être vide (donné à chaque base à sa création)")
    if values.get("evolution_hidden_tomes"):
        problems.append("evolution.hidden_tomes doit être vide")
    return problems

_MISSING = object()


def new_base_id() -> str:
    """Un nouvel identifiant de base, unique (UUID).
    Exigence : NXV_CONF_REQ_031."""
    return str(uuid.uuid4())


def fold(text):
    """Forme comparable d'un libellé : sans accents, en minuscules, espaces simples."""
    # NFD sépare une lettre accentuée en la lettre et son accent (un caractère combinant), qui est ensuite laissé de
    # côté.
    text = unicodedata.normalize("NFD", text or "")
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+", " ", text).strip().lower()


METHOD_PLATFORM = re.compile(r"^\s*V\s*&\s*V\s*\[\s*([^]]*?)\s*]", re.I)


def storage_path(config, base):
    """Dossier des fichiers importés : general.storage_dir, relatif à `base` (pour NEXUS-V, le dossier
    fichiers-references de la base ; « . » est ce dossier lui-même) sauf s'il est absolu.
    Exigences : NXV_CONF_REQ_013, NXV_CONF_REQ_016."""
    folder = Path(config.get("storage_dir"))
    return (folder if folder.is_absolute() else Path(base) / folder).resolve()


def plural(n: int, singular: str, several: Optional[str] = None) -> str:
    """« 1 ligne », « 3 lignes » (singulier jusqu'à 1, comme en français)."""
    return f"{n} {(several or singular + 's') if n > 1 else singular}"


def header_column(cells, expected, taken=()):
    """Index de la cellule d'en-tête qui correspond au texte attendu (casse et accents ignorés), où qu'elle soit :
    une cellule égale à lui d'abord, sinon une cellule où il commence un mot (« Titre de l'exigence », « Releases » ;
    pas « ID » dans « Validation »), la plus courte ; les cellules `taken` par une autre colonne sont sautées. None
    quand il n'y en a pas.
    Exigences : NXV_IMPORT_REQ_013, NXV_IMPORT_REQ_015."""
    key = fold(expected)
    folded = [fold(str(c or "")).strip() for c in cells]
    free = [i for i in range(len(folded)) if i not in taken]
    exact = next((i for i in free if folded[i] == key), None)
    if exact is not None or not key:
        return exact
    word = re.compile(r"(?<![a-z0-9])" + re.escape(key))
    found = [i for i in free if word.search(folded[i])]
    return min(found, key=lambda i: len(folded[i])) if found else None


def match_header(cells, headers) -> tuple[dict[str, int], list[str]]:
    """Colonnes d'une ligne d'en-tête pour un réglage d'en-têtes (texte → champ) : ({champ: index de
    colonne} pour les colonnes trouvées qui portent un champ lu, [textes attendus non trouvés]). L'ordre des
    colonnes n'importe pas : les
    cellules égales à un texte attendu sont prises d'abord, puis les autres, chaque cellule pour une seule colonne.
    Exigences : NXV_IMPORT_REQ_013, NXV_IMPORT_REQ_015, NXV_CONF_REQ_011."""
    cols, missing, taken = {}, [], set()
    wanted = [(text, field) for text, field in headers.items() if field != "ignore"]   # « ignore » : seulement documentée
    found = {}
    for text, field in sorted(wanted, key=lambda w: header_column(cells, w[0]) is None or
                             fold(str(cells[header_column(cells, w[0])] or "")).strip() != fold(w[0])):
        k = header_column(cells, text, taken)
        if k is not None:
            taken.add(k)
        found[text] = k
    for text, field in wanted:
        k = found[text]
        if k is None:
            missing.append(text)
        elif field not in ("check", ""):
            cols[field] = k
    return cols, missing


def uses_moc(config=None) -> bool:
    """Le MOC est utilisé (réglage use_moc ; oui sans configuration).
    Exigence : NXV_PROCESS_REQ_005."""
    get = config.get if config is not None else DEFAULT_CONFIG.get
    return bool(get("use_moc", True))


def uses_faits(config=None) -> bool:
    """Les faits techniques sont utilisés (réglage use_faits ; oui sans configuration).
    Exigence : NXV_PROCESS_REQ_007."""
    get = config.get if config is not None else DEFAULT_CONFIG.get
    return bool(get("use_faits", True))


def headers_in_use(headers, config=None):
    """Les en-têtes attendus d'un tableau (texte -> champ), sans la colonne MOC quand le MOC n'est pas utilisé : elle
    n'est alors ni recherchée ni lue.
    Exigences : NXV_PROCESS_REQ_005, NXV_IMPORT_REQ_015."""
    return headers if uses_moc(config) else {text: field for text, field in headers.items() if field != "moc"}


def table_left_out(number, missing):
    """Message d'un tableau d'un document Word laissé de côté parce qu'il manque des textes attendus à son en-tête."""
    texts = "en-têtes attendus introuvables" if len(missing) > 1 else "en-tête attendu introuvable"
    return f"tableau {number} : {texts} : " + ", ".join(f"« {m} »" for m in missing)


def header_text(headers, field):
    """Texte d'en-tête attendu de la colonne qui porte un champ, dans un réglage d'en-têtes."""
    return next(text for text, f in headers.items() if f == field)


def method_platform(text):
    """Plateforme nommée dans une méthode de test « V&V [PLATEFORME] : ... », ou None quand la méthode a une autre
    forme."""
    m = METHOD_PLATFORM.match(text or "")
    return m[1] if m else None


def type_name(value) -> str:
    """Nom du type d'une valeur (bool est testé avant int : True est aussi un int)."""
    for t, name in ((bool, "bool"), (int, "int"), (float, "float"), (str, "str"), (list, "list"), (dict, "dict")):
        if isinstance(value, t):
            return name
    raise ValueError(f"type non géré : {type(value).__name__}")


def cleaned(name: str, kind: str, value: Any) -> Any:
    """Valeur de la variable `name` nettoyée selon son type `kind` (type_name) : un int devient float si besoin, les
    listes et dictionnaires ne gardent que des textes non vides, un texte perd ses espaces de bord."""
    if kind == "float":
        return float(value)
    if kind in ("list", "dict"):
        items = value.values() if kind == "dict" else value
        if any(isinstance(v, (list, dict)) for v in items):
            raise ValueError(f"{name} : une liste ou un dictionnaire ne peut contenir que des valeurs simples")
    if kind == "list":
        return [str(v).strip() for v in value if str(v).strip()]
    if kind == "dict":
        return {str(k).strip(): str(v or "").strip() for k, v in value.items() if str(k).strip()}
    if kind == "str":
        return value.strip()
    return value


class Configuration:
    """Lit, écrit, donne et fixe les variables de configuration gardées dans un fichier JSON.
    Exigence : NXV_CONF_REQ_004."""

    def __init__(self, path, defaults=None, database=None):
        """database : la NexusDatabase qui contient le référentiel (tomes, plateformes, iadt, mocs) ; sans elle, ils
        sont gardés dans le fichier JSON comme les autres variables."""
        path = Path(path)
        self.database = database
        self.path = path.with_suffix(".json")
        self.defaults: dict[str, Any] = copy.deepcopy(DEFAULT_CONFIG if defaults is None else defaults)
        # Valeurs de création (config_default.json) : seulement avec les valeurs par défaut du programme, et seulement
        # quand elles servent (pas de config.json, ou une base neuve).
        self.creation: dict[str, Any] = {}
        if defaults is None and (not self.path.is_file() or (database is not None and database.created)):
            self.creation = creation_values()
        self._values: dict[str, Any] = {}   # variables lues dans le fichier ou fixées dedans
        self._lock = threading.RLock()
        self.read()

    # ------------------------------------------------------------------ #
    # Lecture / écriture du fichier JSON
    # ------------------------------------------------------------------ #

    def read(self):
        """(Re)charge depuis le disque ; un fichier absent veut dire que chaque variable a sa valeur par défaut. Une
        base sans identifiant en reçoit un.
        Exigences : NXV_CONF_REQ_015, NXV_CONF_REQ_031."""
        with self._lock:
            self._values = {}
            changed = False
            if not self.path.is_file() and self.creation:
                # Installation neuve : le fichier est écrit d'après le fichier de création (référentiels à part).
                for name, value in self.creation.items():
                    if name not in REFERENTIALS:
                        self._values[name] = self._check(name, value)
                changed = True
            if self.path.is_file():
                data = self._load_json()
                # Le fichier est lu partie par partie ; dans une partie, un nom peut être court (« folder ») et
                # correspond à sa variable (« requirements_folder »). Chaque valeur est validée : une erreur faite à la
                # main est signalée au démarrage.
                # Un réglage obsolète (OBSOLETE_SETTINGS) est laissé de côté : le fichier est réécrit sans lui.
                for name, value in data.items():
                    if name in OBSOLETE_SETTINGS:
                        changed = True
                    elif name in SECTIONS:
                        for key, v in value.items():
                            var = SECTIONS[name].get(key, key)
                            if var in OBSOLETE_SETTINGS or key in OBSOLETE_SETTINGS:
                                changed = True
                                continue
                            self._values[var] = self._check(var, v)
                    else:
                        self._values[name] = self._check(name, value)
            self._default_referential()
            # Chaque variable d'une partie est toujours écrite dans le fichier, sa valeur par défaut comprise : le
            # fichier documente chaque règle utilisée pour lire les documents importés.
            for name in SECTION_VARIABLES:
                if name in self.defaults and name not in self._values:
                    self._values[name] = copy.deepcopy(self.defaults[name])
                    changed = True
            # Une base reçoit son identifiant quand elle n'en a pas : à sa création, ou à sa migration depuis une
            # version qui n'en avait pas (NXV_CONF_REQ_031).
            if self.database is not None and "base_id" in self.defaults and not self._values.get("base_id"):
                self._values["base_id"] = new_base_id()
                changed = True
            if changed:
                self.write()
            if self.database is not None:
                self.database.release = self.get("release")
                self.database.use_facts = bool(self.get("use_faits"))
                self.database.palette = self.get("palette_normal")

    def _default_referential(self):
        """Une base juste créée à partir du schéma reçoit les référentiels par défaut, une fois ; ensuite, seul
        l'utilisateur les change (un référentiel vidé reste vide)."""
        if self.database is None:
            return
        if self.database.created:
            self.database.created = False
            source = self.creation or self.defaults
            for name in REFERENTIALS:
                if name in source:
                    self.database.set(name, self._check(name, source[name]))

    def write(self):
        """Enregistre sur le disque de façon atomique (fichier temporaire, puis renommage). Seules les variables
        fixées sont écrites.
        Exigence : NXV_CONF_REQ_004."""
        with self._lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            # Écrit dans un fichier temporaire puis renommé : un arrêt brutal pendant l'écriture ne laisse jamais un
            # config.json à moitié écrit.
            tmp = self.path.with_suffix(".tmp")
            parts = {part: {key: self._values[var] for key, var in names.items() if var in self._values}
                     for part, names in SECTIONS.items()}
            others = {n: v for n, v in self._values.items() if n not in SECTION_VARIABLES}
            data = {**{part: values for part, values in parts.items() if values}, **others}
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp, self.path)

    def _load_json(self):
        """Variables du fichier JSON. ValueError quand ce n'est pas un objet JSON valide.
        Exigence : NXV_CONF_REQ_015."""
        try:
            values = json.loads(self.path.read_text(encoding="utf-8"))
        except ValueError as e:
            raise ValueError(f"{self.path} : fichier illisible ({error_text(e)})") from None
        if not isinstance(values, dict):
            raise ValueError(f"{self.path} : un objet JSON est attendu")
        return values

    # ------------------------------------------------------------------ #
    # Accès
    # ------------------------------------------------------------------ #

    def names(self) -> list[str]:
        """Chaque nom de variable : celles par défaut d'abord, puis celles en plus fixées dans le fichier."""
        with self._lock:
            return list(dict.fromkeys([*self.defaults, *self._values]))

    def __contains__(self, name):
        """True pour une variable fixée ou qui a une valeur par défaut."""
        return name in self._values or name in self.defaults

    def get(self, name, default=_MISSING) -> Any:
        """Valeur d'une variable (copie) : valeur fixée, sinon valeur par défaut, sinon `default`, sinon KeyError.
        Les référentiels sont lus dans la base quand il y en a une."""
        # Valeurs gardées dans la base plutôt que dans le fichier JSON.
        if name == "tome_descriptions":   # ce que contient chaque tome, dans la base : {tome: texte}
            return self.database.tome_descriptions() if self.database is not None else {}
        if name == "platform_labels":   # libellé de chaque plateforme, dans la base : {plateforme: texte}
            return self.database.platform_labels() if self.database is not None else {}
        if name == "colors":   # couleur de chaque valeur des référentiels, dans la base : {type: {nom : couleur}}
            return {kind: self.database.colors(kind) for kind in REFERENTIALS} if self.database is not None else {}
        if name == "chart_colors":   # les mêmes valeurs, dans les graphiques du jeu de couleurs choisi
            return self._chart_colors()
        if name == "releases":   # les releases déclarées : celle de la base
            release = self.get("release")
            return {release: ""} if release else {}
        if self.database is not None and name in REFERENTIALS:
            return self.database.get(name)
        with self._lock:
            if name in self._values:
                return copy.deepcopy(self._values[name])
            if name in self.defaults:
                return copy.deepcopy(self.defaults[name])
        if default is _MISSING:
            raise KeyError(name)
        return default

    def _chart_colors(self):
        """Couleur de chaque valeur des référentiels dans le jeu choisi, {type: {nom: couleur}} : celle de la base dans
        le jeu normal, celle de son rang dans la palette dans le jeu pour daltoniens (jamais gardée dans la base).
        Exigences : NXV_CONF_REQ_021, NXV_CONF_REQ_023."""
        if color_set(self) == "normal":
            return self.get("colors")
        return {kind: by_rank(self.get("palette_daltonian"), self.get(kind)) for kind in REFERENTIALS}

    def to_dict(self) -> dict[str, Any]:
        """Chaque variable avec sa valeur actuelle, référentiels et leurs couleurs compris, et ce que la page
        Configuration montre des couleurs (color_choices : libellés des jeux et des états, valeurs par défaut, écart minimum)."""
        return {**{name: self.get(name) for name in self.names()}, "colors": self.get("colors"),
                "chart_colors": self.get("chart_colors"),
                "color_choices": {"sets": COLOR_SETS, "states": {s: label for s, (label, *_) in STATES.items()},
                                  "default_states": DEFAULT_STATES, "default_palettes": DEFAULT_PALETTES,
                                  "minimum_gap": MINIMUM_GAP},
                "tome_descriptions": self.get("tome_descriptions"), "platform_labels": self.get("platform_labels"),
                "system_platforms": self.system_platforms(),
                "header_fields": HEADER_FIELDS}

    def system_platforms(self):
        """Les plateformes que peut être la plateforme de niveau système : celles auxquelles les exigences importées
        sont déléguées.
        Exigence : NXV_CONF_REQ_006."""
        return self.database.requirement_platforms() if self.database is not None else []

    def set(self, name, value):
        """Fixe une variable après validation et enregistre."""
        self.update({name: value})

    def update(self, values):
        """Fixe plusieurs variables après validation et enregistre une fois. ValueError si l'une est invalide.

        Une variable fixée à sa valeur par défaut n'est pas écrite dans le fichier, pour qu'un changement ultérieur
        de la valeur par défaut s'applique encore à elle.
        Exigences : NXV_CONF_REQ_004, NXV_CONF_REQ_029, NXV_CONF_REQ_031, NXV_IMPORT_REQ_065.
        """
        values: dict[str, Any] = dict(values)
        # Valeurs que la page envoie en plus des variables : les renommages, les couleurs et les descriptions vont dans
        # la base.
        renames = values.pop("renames", None) or {}   # {type: {ancien nom: nouveau nom}}, voir NexusDatabase.rename
        colors = values.pop("colors", None) or {}   # {type: {nom: "#rrggbb"}}
        descriptions = values.pop("tome_descriptions", None) or {}   # {tome: texte}
        labels = values.pop("platform_labels", None) or {}   # {plateforme: libellé}
        # Données calculées que to_dict ajoute pour la page : jamais enregistrées.
        for name in COMPUTED_VALUES:
            values.pop(name, None)
        if not isinstance(descriptions, dict):
            raise ValueError("descriptions des tomes : format invalide")
        if not isinstance(labels, dict):
            raise ValueError("libellés des plateformes : format invalide")
        if any(kind not in REFERENTIALS or not isinstance(v, dict) for kind, v in colors.items()):
            raise ValueError("couleurs : liste inconnue")
        bad = [c for v in colors.values() for c in v.values() if not is_color(c)]
        if bad:
            raise ValueError(f"couleur invalide : {bad[0]}")
        # Chaque valeur est validée avant toute écriture : une valeur invalide refuse toute la mise à jour.
        clean: dict[str, Any] = {name: self._check(name, value) for name, value in values.items()}
        if "base_id" in clean and clean["base_id"] != self.get("base_id"):
            raise ValueError(BASE_ID_LOCK)
        if "release" in clean and clean["release"] != self.get("release") and self.database is not None \
                and self.database.row_count("files"):
            raise ValueError("la release ne peut changer que si aucun fichier n'est importé : supprimer d'abord les "
                             "fichiers")
        # Le MOC peut toujours cesser d'être utilisé (les MOC enregistrés sont alors ignorés et masqués). Il ne peut
        # devenir utilisé que tant qu'aucune exigence n'est importée : celles lues sans MOC n'en ont pas.
        if clean.get("use_moc") and not self.get("use_moc") and self.database is not None \
                and self.database.row_count("requirements"):
            raise ValueError("le MOC ne peut être utilisé que si aucune exigence n'est importée : les exigences déjà "
                             "importées ont été lues sans leur colonne MOC ; supprimer d'abord les fichiers "
                             "d'exigences")
        # Un code IADT ou MOC renommé garde ses règles.
        # Les règles IADT → MOC sont écrites avec des codes : un code renommé l'est aussi dans les règles.
        moved = {kind: {o.upper(): n.upper() for o, n in (renames.get(kind) or {}).items()} for kind in ("iadt", "mocs")}
        if any(moved.values()):
            rules = clean.get("iadt_moc_rules", self.get("iadt_moc_rules"))
            clean["iadt_moc_rules"] = {moved["iadt"].get(i, i): [moved["mocs"].get(m, m) for m in mocs]
                                       for i, mocs in rules.items()}
        # Quand le MOC est utilisé, chaque IADT a au moins un MOC attendu : vérifié dès qu'un enregistrement touche
        # l'utilisation du MOC, les IADT ou les règles (un autre réglage ne bute pas sur une configuration ancienne).
        if ({"use_moc", "iadt", "iadt_moc_rules"} & set(clean) or moved["iadt"]) \
                and clean.get("use_moc", self.get("use_moc")):
            rules = clean.get("iadt_moc_rules", self.get("iadt_moc_rules")) or {}
            codes = [moved["iadt"].get(c, c) for c in (clean.get("iadt", self.get("iadt")) or {})]
            missing = [c for c in codes if not rules.get(c)]
            if missing:
                raise ValueError("règles IADT → MOC : chaque IADT doit avoir au moins un MOC attendu ; sans règle : "
                                 + ", ".join(missing))
        # La plateforme de niveau système suit le renommage de sa plateforme ; quand elle est fixée, ce doit être l'une
        # des plateformes auxquelles les exigences importées sont déléguées.
        moved_platforms = renames.get("platforms") or {}
        system_platform = clean.get("system_platform", self.get("system_platform")) or ""
        system_platform = moved_platforms.get(system_platform, system_platform)
        if system_platform:
            clean["system_platform"] = system_platform
        # Le STDHL spécifie les tests de la plateforme de niveau système : dès qu'un STDHL est importé, elle ne change
        # plus (un renommage n'est pas un changement).
        if system_platform != moved_platforms.get(self.get("system_platform") or "", self.get("system_platform") or "") \
                and self.database is not None and self.database.stdhl_count():
            raise ValueError(STDHL_LOCK)
        # Deux types de fichiers dans le même sous-dossier mélangeraient leurs copies.
        folders: list[str] = [clean.get(name, self.get(name)) for name in FOLDER_VARIABLES]
        same = sorted({f for f in folders if [x.casefold() for x in folders].count(f.casefold()) > 1})
        if same:
            raise ValueError("chaque type de fichier doit avoir son propre sous-dossier : « " + "», « ".join(same)
                             + " » est utilisé plusieurs fois")
        if self.database is not None:
            if renames:
                self.database.rename(renames)
            # Les référentiels vont dans la base, en une transaction, avant l'écriture du fichier JSON.
            referentials = {name: clean.pop(name) for name in REFERENTIALS if name in clean}
            if referentials:
                self.database.set_many(referentials)
            if colors:
                self.database.set_colors(colors)
            if descriptions:
                self.database.set_tome_descriptions(descriptions)
            if labels:
                self.database.set_platform_labels(labels)
        with self._lock:
            # Les variables restantes vont dans le fichier JSON.
            for name, value in clean.items():
                if name in self.defaults and value == self.defaults[name] and name not in SECTION_VARIABLES:
                    self._values.pop(name, None)
                else:
                    self._values[name] = value
            self.write()
            if self.database is not None:
                self.database.release = self.get("release")
                self.database.use_facts = bool(self.get("use_faits"))
                self.database.palette = self.get("palette_normal")
            return self.to_dict()

    def reset(self, name):
        """Oublie la valeur fixée d'une variable (elle reprend sa valeur par défaut) et enregistre."""
        with self._lock:
            if self._values.pop(name, _MISSING) is not _MISSING:
                self.write()

    @staticmethod
    def _check_rules(value):
        """Règles validées {code IADT: [codes MOC attendus]} : codes en majuscules, chaque IADT une fois, au moins un
        MOC.
        Exigence : NXV_CONF_REQ_008."""
        if not isinstance(value, dict):
            raise ValueError("iadt_moc_rules doit associer chaque IADT à une liste de MOC")
        rules = {}
        for iadt, mocs in value.items():
            code = str(iadt).strip().upper()
            if not code:
                continue
            if code in rules:
                raise ValueError(f"règle en double pour l'IADT {code}")
            if not isinstance(mocs, list):
                raise ValueError(f"règle de l'IADT {code} : liste de MOC attendue")
            expected = list(dict.fromkeys(str(m).strip().upper() for m in mocs if str(m).strip()))
            if not expected:
                raise ValueError(f"règle de l'IADT {code} : choisir au moins un MOC")
            rules[code] = expected
        return rules

    def _check_colors(self, name, value):
        """Couleurs validées d'un jeu : une par état (un état absent prend sa couleur par défaut), ou les 15 d'une
        palette.
        Exigences : NXV_CONF_REQ_020, NXV_CONF_REQ_022, NXV_CONF_REQ_023."""
        default = self.defaults[name]
        if isinstance(default, dict):
            unknown = sorted(set(value) - set(default))
            if unknown:
                raise ValueError(f"{name} : état inconnu : {', '.join(unknown)}")
            value = {**default, **value}
        elif len(value) != len(default):
            raise ValueError(f"{name} : {len(default)} couleurs attendues ({plural(len(value), 'trouvée')})")
        bad = [c for c in (value.values() if isinstance(value, dict) else value) if not is_color(c)]
        if bad:
            raise ValueError(f"{name} : couleur invalide « {bad[0]} » (attendu #rrggbb)")
        return value

    def _check(self, name, value) -> Any:
        """Copie validée d'une valeur : même type que la valeur par défaut, listes de plateformes et de codes
        nettoyées.
        Exigences : NXV_IMPORT_REQ_016, NXV_IMPORT_REQ_029, NXV_CONF_REQ_006, NXV_CONF_REQ_007, NXV_CONF_REQ_009,
        NXV_CONF_REQ_011, NXV_CONF_REQ_013, NXV_CONF_REQ_019, NXV_CONF_REQ_021."""
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            raise ValueError(f"nom de variable invalide : « {name} »")
        # Le type doit être celui de la valeur par défaut (un int est accepté pour un float).
        kind = type_name(value)
        if name in self.defaults:
            expected = type_name(self.defaults[name])
            if expected == "float" and kind == "int":
                kind = "float"
            if kind != expected:
                raise ValueError(f"{name} doit être de type {expected}, pas {kind}")
        if name == "iadt_moc_rules":
            return self._check_rules(value)
        value = cleaned(name, kind, value)

        # Vérifications propres à certaines variables : doublons dans les référentiels, rôles d'en-tête présents une
        # fois chacun, noms de dossier et de balise valides, expressions régulières compilables, plages de nombres.
        if name in ("platforms", "tomes"):
            keys = [fold(n) for n in value]
            duplicates: list[str] = sorted({n for n in value if keys.count(fold(n)) > 1})
            if duplicates:
                raise ValueError(f"{'plateformes' if name == 'platforms' else 'tomes'} en double : {', '.join(duplicates)}")
        elif name in ("iadt", "mocs"):
            # Toujours un dictionnaire ici (type vérifié plus haut) : le test le dit aussi au vérificateur de types.
            if not isinstance(value, dict):
                raise ValueError(f"{name} : dictionnaire attendu")
            codes = {}
            for code, label in value.items():
                code = code.upper()
                if code in codes:
                    raise ValueError(f"code en double dans {name} : {code}")
                codes[code] = label
            value = codes
        elif name in HEADER_FIELDS:
            if not isinstance(value, dict):   # toujours un dictionnaire ici, comme ci-dessus
                raise ValueError(f"{name} : dictionnaire attendu")
            fields = HEADER_FIELDS[name]
            # {texte d'en-tête: champ lu} ; une colonne sans champ lu est vérifiée (« check ») ou
            # seulement documentée (« ignore »).
            unknown = sorted({f for f in value.values() if f not in fields and f not in ("check", "ignore")})
            if unknown:
                raise ValueError(f"{name} : {'champs inconnus' if len(unknown) > 1 else 'champ inconnu'} : "
                                 f"{', '.join(unknown)}")
            for field in fields:
                count = list(value.values()).count(field)
                if count != 1:
                    raise ValueError(f"{name} : la colonne « {field} » doit apparaître une fois ({plural(count, 'trouvée')})")
            keys = [fold(t) for t in value]
            duplicates: list[str] = sorted({t for t in value if keys.count(fold(t)) > 1})
            if duplicates:
                raise ValueError(f"{name} : {'en-têtes' if len(duplicates) > 1 else 'en-tête'} en double : {', '.join(duplicates)}")
        elif name in FOLDER_VARIABLES:
            if not re.fullmatch(r"[^\\/:*?\"<>|.][^\\/:*?\"<>|]*", value):
                raise ValueError(f"nom de dossier invalide ({name}) : « {value} »")
        elif name in TAG_VARIABLES:
            if not re.fullmatch(r"[^\W\d][\w.-]*", value):
                raise ValueError(f"nom de balise ou de propriété XML invalide ({name}) : « {value} »")
        elif name in REGEX_VARIABLES:
            try:
                re.compile(value)
            except re.error as e:
                raise ValueError(f"expression régulière invalide ({name}) : {error_text(e)}") from None
        elif name == "server_port" and not 1 <= value <= 65535:
            raise ValueError("server_port doit être compris entre 1 et 65535")
        elif name == "release":
            value = value.upper()
            if value and not re.fullmatch(r"[^\s,;]+", value):
                raise ValueError(f"nom de release invalide : « {value} »")
        elif name == "color_set" and value not in COLOR_SETS:
            raise ValueError(f"color_set : jeu de couleurs inconnu « {value} », attendu {' ou '.join(COLOR_SETS)}")
        elif name.startswith(("state_colors_", "palette_")) and name in self.defaults:
            value = self._check_colors(name, value)
        elif name in ("chart_max_parts", "chart_max_parts_platforms") and not 2 <= value <= CHART_MAX_PARTS:
            raise ValueError(f"{name} doit être compris entre 2 et {CHART_MAX_PARTS}")
        elif name == "evolution_months" and value not in EVOLUTION_MONTHS:
            raise ValueError(f"evolution_months : période invalide ({value}), attendu l'une de "
                             f"{', '.join(map(str, EVOLUTION_MONTHS))} (0 : tous les relevés)")
        elif name == "evolution_hidden_tomes":
            value = list(dict.fromkeys(value))   # chaque courbe une fois
        return copy.deepcopy(value)

    # ------------------------------------------------------------------ #
    # Vérifications utilisées sur les tableaux des plans d'acceptation
    # ------------------------------------------------------------------ #

    def find_platform(self, text):
        """Plateforme configurée d'une méthode de test, ou None.

        « V&V [PLATEFORME] : ... » nomme la plateforme entre crochets ; sinon la méthode doit commencer par un nom de
        plateforme (le plus long suivi d'un caractère non alphanumérique).
        """
        # « V&V [TOP] : ... » nomme la plateforme entre crochets ; sinon, le plus long nom de plateforme par lequel
        # commence la méthode (suivi d'un séparateur, pour que « TOP2 » ne soit pas lu « TOP »).
        named = method_platform(text)
        if named is not None:
            return next((p for p in self.get("platforms") if fold(p) == fold(named)), None)
        key = fold(text)
        best = None
        for name in self.get("platforms"):
            p = fold(name)
            if p and key.startswith(p) and (len(key) == len(p) or not key[len(p)].isalnum()):
                if best is None or len(p) > len(fold(best)):
                    best = name
        return best

    def is_platform(self, name):
        """True pour une plateforme de la configuration (casse et accents ignorés)."""
        return any(fold(name) == fold(p) for p in self.get("platforms"))
