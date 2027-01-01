#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""NEXUS-V — vérification de fichiers avant leur import, sans les importer.

Plusieurs fichiers d'une étape (classeurs d'exigences, plans d'acceptation, STDHL, fichiers de résultats, justificatifs,
faits techniques) sont lus avec les mêmes fonctions que l'import (RequirementsDatabase.analyse et ses calculs,
PlansDatabase.differences, StdhlDatabase, FichesDatabase.screen, JustificatifsDatabase.read,
FaitsTechniquesDatabase.read) : chaque problème qui refuserait un fichier, demanderait un choix à l'utilisateur,
ignorerait des lignes ou laisserait une exigence non couverte est listé avec la correction à faire. Les fichiers sont
aussi comparés. Rien n'est écrit : la base est seulement lue, et l'effet sur la couverture est calculé en lançant la
Verification sur les exigences, plans et STDHL de la base avec, en mémoire, le contenu des fichiers vérifiés. Le
résultat est un rapport HTML autonome.

Exigences : NXV_VERIF_REQ_001, NXV_VERIF_REQ_004, NXV_VERIF_REQ_005.
"""
import base64
import functools
import html
import re
from typing import Any, Optional
from datetime import datetime
from pathlib import Path

from donnees.classeur import at_lines
from donnees.configuration import fold, plural, uses_moc
from metier.couleurs import report_css
from donnees.faits_db import SEVERITIES as FACT_SEVERITIES, FaitsTechniquesDatabase
from donnees.file_database import FileDatabase
from donnees.justifs_db import METHODS, JustificatifsDatabase, key_of
from donnees.nexus_db import error_text, natural_key
from donnees.plans_db import COMPARED, PlansDatabase, natural_key
from donnees.requirements_db import VALIDATION_STATES, RequirementsDatabase, effective_validation
from donnees.robot_db import RobotDatabase
from donnees.stdhl_db import StdhlDatabase, unique
from metier.verification import Verification

# Sévérité d'un problème, du plus grave : un fichier rejeté, une règle bloquante dont la configuration
# lève le rejet, un choix demandé à l'import, des lignes que l'import ignore, un point à regarder, une remarque
# (NXV_VERIF_REQ_006).
BLOCKING, WAIVED, SETTLE, IGNORED, CHECK, INFO = "bloquant", "derogation", "regler", "ignore", "verifier", "info"
SEVERITIES = (BLOCKING, WAIVED, SETTLE, IGNORED, CHECK, INFO)
SEVERITY_LABELS = {BLOCKING: "Bloquant", WAIVED: "Dérogation", SETTLE: "À régler", IGNORED: "Ignoré",
                   CHECK: "À vérifier",
                   INFO: "Information"}
# Verdict d'un fichier, d'après son problème le plus grave (NXV_VERIF_REQ_014 pour une dérogation).
VERDICTS = {BLOCKING: "Rejeté à l'import", WAIVED: "Importable, avec dérogation",
            SETTLE: "Importable, avec des choix à faire",
            IGNORED: "Importable, avec des lignes ignorées", CHECK: "Importable, à vérifier", INFO: "Importable"}
STEP_TITLES = {"requirements": "Exigences", "plans": "Plans d'acceptation", "stdhl": "STDHL", "robot": "Fiches Robot",
               "fiches": "Résultats", "justifs": "Justificatifs", "faits": "Faits techniques"}
FILE_NAMES = {"requirements": "exigences", "plans": "plans", "stdhl": "stdhl", "robot": "robot", "fiches": "fiches",
              "justifs": "justificatifs", "faits": "faits-techniques"}
# Logo de Simone & Marcel Software en bas à droite du rapport (le logo horizontal, affiché sur 48 pixels de haut), mis
# dans la page en base64 pour que le rapport reste autonome (enregistré dans rapport/, ouvert depuis la page).
COMPANY_LOGO = Path(__file__).resolve().parent.parent / "interface" / "images" / "SMS-logo-horizontal.png"


def company_logo_html() -> str:
    """Le pied du rapport avec le logo, ou rien si l'image manque."""
    try:
        data = base64.b64encode(COMPANY_LOGO.read_bytes()).decode("ascii")
    except OSError:
        return ""
    return (f'<footer class="company"><img src="data:image/png;base64,{data}" '
            f'alt="Simone &amp; Marcel Software"></footer>')


MODE_LABELS = {"replace": "Si le fichier écrase la base (import en remplacement)",
               "complement": "Si le fichier modifie la base (import en complément)"}
MODE_SHORT = {"replace": "écrase la base", "complement": "modifie la base"}
FIELD_LABELS = {"title": "titre", "releases": "release", "validation": "validation", "iadt": "IADT", "moc": "MOC",
                "delegation": "délégation", "is_key": "champ Clé", "is_special": "champ Spéciale"}
# Les champs d'une exigence, comme la fenêtre d'import les nomme (différences avec le tome).
DIFF_LABELS = {"title": "Titre", "releases": "Releases", "validation": "Validation", "iadt": "IADT", "moc": "MOC",
               "delegation": "Délégation", "is_key": "Clé", "is_special": "Spéciale"}
# Champs de la référence d'une exigence, comptés dans le résumé du rapport des exigences.
# Validation d'une exigence au singulier et au pluriel, pour les récapitulatifs du rapport (les autres libellés de
# VALIDATION_STATES, « à qualifier » et « hors scope », ne changent pas au pluriel).
STATE_WORDS = {"qualified": ("qualifiée", "qualifiées"), "to_qualify": ("à qualifier", "à qualifier"),
               "out_of_scope": ("hors scope", "hors scope")}


def concerned_tomes(touched):
    """« tome de la base concerné : fct1 (93) », ou « tomes de la base concernés : fct1 (93), fct2 (5) »."""
    head = "tomes de la base concernés" if len(touched) > 1 else "tome de la base concerné"
    return f"{head} : " + ", ".join(f"{t} ({len(ids)})" 
                                    for t, ids in sorted(touched.items(), key=lambda x: natural_key(x[0])))


REFERENCE_FIELDS = (("iadt", "IADT"), ("moc", "MOC"), ("delegation", "Délégation"), ("validation", "Validation"))


def problem(severity, text, correction="", place=""):
    """Un problème d'un fichier : sa sévérité, ce qui ne va pas, la correction à faire et où (tableau, ligne).
    Exigences : NXV_VERIF_REQ_005, NXV_VERIF_REQ_006."""
    return {"severity": severity, "text": text, "correction": correction, "place": place}


def waived_by(option, place):
    """La fin du texte d'une dérogation : l'option (Configuration > `place`) qui l'accorde.
    Exigence : NXV_VERIF_REQ_012."""
    return f" — dérogation accordée par l'option « {option} » (Configuration > {place})"


def file_order(name):
    """Clé de l'ordre des fichiers d'un lot : leur nom, sans tenir compte des majuscules, les nombres dans l'ordre
    naturel (FCT2 avant FCT10, natural_key) ; la page trie de même les fichiers qu'elle importe (byFileName).
    Exigences : NXV_IMPORT_REQ_056, NXV_VERIF_REQ_011, NXV_GEN_REQ_008."""
    return natural_key(name), name


def fix_of(error, default):
    """La correction d'une erreur de lecture : celle d'un fichier illisible (UnreadableError : vide, protégé par un mot
    de passe, d'un ancien format), sinon `default`.
    Exigence : NXV_IMPORT_REQ_059."""
    return getattr(error, "fix", None) or default


def wrong_type(kind, name):
    """Le problème bloquant d'un fichier qui n'a pas l'extension de sa boîte `kind` (FileDatabase.expect_type), qui
    donne le type attendu, ou None.
    Exigence : NXV_IMPORT_REQ_058."""
    try:
        FileDatabase.expect_type(kind, name)
    except ValueError as e:
        return problem(BLOCKING, str(e), "déposer le fichier dans la boîte de son type, ou choisir un fichier du type "
                                         "attendu")
    return None


def in_name_order(check):
    """Une vérification de plusieurs fichiers [(nom, octets, …)] qui les simule dans l'ordre de leur nom, quel que soit
    l'ordre de la sélection, comme leur import.
    Exigences : NXV_IMPORT_REQ_056, NXV_VERIF_REQ_011."""
    @functools.wraps(check)
    def ordered(self, files):
        return check(self, sorted(files, key=lambda f: file_order(f[0])))
    return ordered


def robot_date(name):
    """La date AAAA-MM-JJ au début du nom d'une fiche Robot (sans le dossier), ou "" : elle date ses versions."""
    m = re.match(r"(\d{4}-\d{2}-\d{2})", Path(str(name).replace("\\", "/")).name)
    return m[1] if m else ""


def listed(numbers):
    """Numéros joints, tous (la liste n'est jamais tronquée)."""
    numbers = list(numbers)
    return ", ".join(numbers)


listed_ = listed   # pour les méthodes où `listed` nomme une liste


class RequirementsInMemory:
    """Les exigences de la base, certains tomes remplacés par le contenu de fichiers vérifiés : ce que lit
    Verification.
    Exigence : NXV_VERIF_REQ_011."""

    def __init__(self, requirements, replaced):
        """requirements : RequirementsDatabase ; replaced : {tome: [exigences du fichier]}."""
        self.requirements, self.replaced = requirements, replaced

    def to_dict(self, only=None) -> dict[str, Any]:
        data = self.requirements.to_dict(only)
        tomes = dict(data["tomes"])
        for tome, reqs in self.replaced.items():
            tomes[tome] = {"description": "", "files": [], "requirements": reqs}
        return {**data, "tomes": tomes}


class PlansInMemory:
    """Les plans de la base tels que les laissent des fichiers de plan vérifiés (un plan accepté remplace ceux de son
    tome) : ce que lit Verification.
    Exigence : NXV_VERIF_REQ_011."""

    def __init__(self, plans):
        """plans : sous la forme de PlansDatabase.plans."""
        self.list = plans

    # Même signature que PlansDatabase.plans : file_id, config et with_deleted ne servent pas ici.
    def plans(self, tome=None, file_id=None, config=None, with_deleted=False) -> list[dict[str, Any]]:
        return [p for p in self.list if tome is None or p["tome"] == tome]


class StdhlInMemory:
    """Les STDHL de la base tels que les laissent des fichiers STDHL vérifiés : ce que lit Verification.
    Exigence : NXV_VERIF_REQ_011."""

    def __init__(self, documents):
        """documents : sous la forme de StdhlDatabase.documents."""
        self.list = documents

    def documents(self) -> list[dict[str, Any]]:
        return self.list


class RobotInMemory:
    """Les fiches Robot de la base telles que les laissent des fichiers .robot vérifiés : ce que lit Verification.
    Exigence : NXV_VERIF_REQ_011."""

    def __init__(self, documents):
        """documents : sous la forme de RobotDatabase.documents."""
        self.list = documents

    def documents(self) -> list[dict[str, Any]]:
        return self.list


class FichesInMemory:
    """Les fiches XML de la base telles que les laissent des fichiers de fiches vérifiés : ce que lit Verification.
    Exigence : NXV_VERIF_REQ_011."""

    def __init__(self, documents):
        """documents : sous la forme de FichesDatabase.documents."""
        self.list = documents

    # Même signature que FichesDatabase.documents : source ne sert pas ici.
    def documents(self, source="xml") -> list[dict[str, Any]]:
        return self.list


class JustifsInMemory:
    """Les justificatifs de la base tels que les laissent des fichiers de justificatifs vérifiés : ce que lit
    Verification.
    Exigence : NXV_VERIF_REQ_011."""

    def __init__(self, found):
        """found : sous la forme de JustificatifsDatabase.by_requirement."""
        self.found = found

    def by_requirement(self) -> dict[str, list[dict[str, Any]]]:
        return self.found


class FileCheck:
    """Vérification de fichiers par rapport à la base, avant leur import. Comme toute règle métier, elle n'écrit pas de
    SQL : elle lit la base par les classes d'accès aux données.
    Exigences : NXV_VERIF_REQ_001, NXV_CONC_REQ_014."""

    def __init__(self, config, requirements, plans, stdhl, fiches, files, robot=None, justifs=None, faits=None):
        """files : la FileDatabase (fichiers déjà importés) ; robot : la RobotDatabase (aucune : pas de fiche Robot) ;
        justifs, faits : la JustificatifsDatabase et la FaitsTechniquesDatabase (aucune : ni justificatif ni fait
        technique dans la base)."""
        self.justifs, self.faits = justifs, faits
        self.config, self.requirements, self.plans = config, requirements, plans
        self.stdhl, self.fiches, self.files, self.robot = stdhl, fiches, files, robot

    # ------------------------------------------------------------------ #
    # Exigences
    # ------------------------------------------------------------------ #

    @in_name_order
    def check_requirements(self, files):
        """Vérifie des classeurs d'exigences [(nom, octets)] pour les deux imports : ce qui se passe si chaque
        fichier écrase la base (remplacement) et s'il la modifie (complément). Les problèmes trouvés dans les deux
        sont donnés une fois, ceux d'un seul import à part ; les tuiles après import sont calculées pour chacun.
        Exigence : NXV_VERIF_REQ_009."""
        runs = {mode: self._requirements_mode(files, mode) for mode in MODE_LABELS}
        return self._both_modes("requirements", runs)

    def _both_modes(self, step, runs):
        """Rapport d'une vérification lancée pour les deux imports ({mode: {results, between, requirements, plans}}) : les problèmes trouvés dans les deux donnés une fois, ceux d'un seul import à part, les tuiles
        après chaque import.
        Exigence : NXV_VERIF_REQ_009."""
        rep, comp = runs["replace"], runs["complement"]
        results = []
        for a, b in zip(rep["results"], comp["results"]):
            common = [x for x in a["problems"] if x in b["problems"]]
            results.append({**a, "problems": common, "facts": [f for f in a["facts"] if f in b["facts"]],
                            "diffs": {"replace": a.get("diff"), "complement": b.get("diff")},
                            "by_mode": {"replace": [x for x in a["problems"] if x not in common],
                                        "complement": [x for x in b["problems"] if x not in common]},
                            "mode_facts": {"replace": [f for f in a["facts"] if f not in b["facts"]],
                                           "complement": [f for f in b["facts"] if f not in a["facts"]]}})
        between = [x for x in rep["between"] if x in comp["between"]]
        between_by_mode = {"replace": [x for x in rep["between"] if x not in between],
                           "complement": [x for x in comp["between"] if x not in between]}
        return self._result(step, results, between, None, None, None,
                            modes={m: (runs[m]["requirements"], runs[m]["plans"], runs[m].get("stdhl", self.stdhl))
                                   for m in MODE_LABELS},
                            between_by_mode=between_by_mode)

    def _requirements_mode(self, files, mode="replace"):
        """Vérifie des classeurs d'exigences [(nom, octets, feuille choisie facultative)] pour un import en `mode` :
        « replace » (le fichier
        remplace le tome où il est importé) ou « complement » (ses exigences s'ajoutent ou mettent à jour celles de
        même numéro, rien n'est retiré). Le tome nommé dans le nom du fichier n'est pas utilisé : chaque exigence du
        fichier est cherchée dans toute la base, et les tomes concernés sont ceux qui la contiennent. Un résultat par
        fichier, les problèmes entre fichiers et les tuiles de la Verification avant et après leur import.
        Exigences : NXV_IMPORT_REQ_020, NXV_IMPORT_REQ_021, NXV_IMPORT_REQ_022, NXV_IMPORT_REQ_025,
        NXV_IMPORT_REQ_026, NXV_IMPORT_REQ_027."""
        mode = mode if mode in MODE_LABELS else "replace"
        release = self.config.get("release")
        # La base après les fichiers déjà vérifiés, tome par tome : {tome: {numéro: exigence}}, remplie à mesure que
        # chaque fichier est appliqué ; et où se trouve chaque numéro de la base.
        tomes, deleted = {}, {}
        for r in self.requirements.requirements():
            if r["deleted"]:
                deleted.setdefault(r["tome"], set()).add(r["id"])
            else:
                tomes.setdefault(r["tome"], {})[r["id"]] = {k: v for k, v in r.items() if k != "tome"}
        results, touched_all = [], set()
        # Les fichiers d'exigences de chaque tome, tenus à jour à mesure : un nom en conflit fait rejeter le fichier
        # (NXV_IMPORT_REQ_061).
        names = self.requirements.tome_files()
        # Les plans de la base, et les tomes où un fichier est importé : leur plan sera à réimporter (NXV_IMPORT_REQ_036).
        plans, imported = [dict(q) for q in self.plans.plans(config=self.config)], set()
        for name, content, *chosen in files:
            found: dict = {"name": name, "tome": "", "problems": [], "facts": [], "tomes": []}
            results.append(found)
            if bad := wrong_type("requirements", name):
                found["problems"].append(bad)
                continue
            # Le tome choisi par l'utilisateur (loupe, ou import), comme à l'import : "" pour un nouveau tome ; None
            # quand aucun n'est donné (il est alors celui de la base qui contient le plus d'exigences du fichier).
            chosen_tome = chosen[1] if len(chosen) > 1 else None
            try:
                sheets = RequirementsDatabase.sheet_names(content)
                # La feuille choisie par l'utilisateur (la page la demande pour un classeur de plusieurs feuilles) ;
                # la première à défaut.
                sheet = (chosen[0] if chosen and chosen[0] else sheets[0]) if len(sheets) > 1 else None
                data = self.requirements.analyse(content, sheet, None, mode, self.config, [release])
            except ValueError as e:
                # Un en-tête non conforme (les colonnes manquantes) et les erreurs de référence (une par ligne) sont
                # dits tels quels ; une autre erreur de lecture est précédée de « fichier illisible ou rejeté ».
                header = str(e).startswith("en-tête non conforme")
                direct = header or "dans la référence des exigences" in str(e)
                found["problems"].append(problem(
                    BLOCKING, str(e) if direct else f"fichier illisible ou rejeté : {e}",
                    "ajouter en ligne 1 la ou les colonnes manquantes, dans n'importe quel ordre (textes réglés dans "
                    "Configuration > Exigences)"
                    if header else fix_of(e, "corriger les lignes citées (IADT, MOC, délégation)")))
                continue
            p = found["problems"]
            if len(sheets) > 1:
                p.append(problem(INFO, f"classeur de {len(sheets)} feuilles ({', '.join(sheets)}) : la feuille "
                                       f"« {sheet} » a été vérifiée",
                                 "à l'import, choisir la même feuille"))
            reqs = data["requirements"]
            absent = data.get("absent_columns") or []
            if absent:
                several = len(absent) > 1
                p.append(problem(CHECK, f"colonne{'s' if several else ''} facultative{'s' if several else ''} absente"
                                        f"{'s' if several else ''} du fichier : " + ", ".join(f"« {c} »" for c in absent)
                                        + " : la valeur sera « non » pour toutes ses exigences",
                                 "ajouter la colonne en ligne 1 si des exigences du fichier sont clés ou spéciales"))
            outside = [r for g in data["outside"] for r in g["requirements"]]
            states = {s: sum(r["validation"] == s for r in data["requirements"]) for s in VALIDATION_STATES}
            # « 90 exigences en release A : 80 à qualifier, 4 qualifiées, 6 hors scope ».
            found["facts"].append(f"{plural(data['count'], 'exigence')} en release {release} : "
                                  + ", ".join(plural(n, *STATE_WORDS.get(s, (VALIDATION_STATES[s],)))
                                              for s, n in states.items()))
            if not reqs:
                p.append(problem(BLOCKING, f"aucune exigence en release {release}",
                                 f"renseigner la colonne Specification releases (la base est en release {release})"))
            ignored = []   # un problème par groupe hors release (complété une fois l'import calculé)
            for group in data["outside"]:
                label = (f"release{'s' if ',' in group['key'] else ''} {group['key']}" if group["key"]
                         else "sans release")
                ignored.append(problem(IGNORED, f"{plural(group['count'], 'exigence')} {label}, hors de la release "
                                                  f"{release}, ignorée{'s' if group['count'] > 1 else ''} à l'import : "
                                                  + listed(r["id"] for r in group["requirements"]),
                                        f"si elles concernent la release {release}, corriger la colonne Specification "
                                        "releases"))
                p.append(ignored[-1])
            for r in data["repeated"]:
                rows = ", ".join(str(v["row"]) for v in r["rows"])
                p.append(problem(SETTLE, f"{r['id']} présente sur plusieurs lignes ({rows})",
                                 "ne garder qu'une ligne dans le fichier (sinon, la choisir à l'import)",
                                 f"lignes {rows}"))
            bad = data.get("rejected_numbers") or []
            if bad:
                p.append(problem(IGNORED, f"{plural(len(bad), 'numéro')} hors du format des exigences, ignoré"
                                           f"{'s' if len(bad) > 1 else ''} à l'import : {listed(bad)}",
                                 "corriger le numéro (format réglé dans Configuration > Expressions régulières)"))
            for platform, ids in (data.get("new_platforms") or {}).items():
                p.append(problem(CHECK, f"nouvelle plateforme à ajouter : {platform} ({plural(len(ids), 'exigence')} "
                                        "déléguée" + ("s" if len(ids) > 1 else "") + " : " + listed(ids) + ")",
                                 "elle sera ajoutée aux plateformes à l'import ; sinon, corriger la délégation"))
            # L'ID et le titre sont obligatoires : une ligne sans l'un des deux est ignorée (NXV_IMPORT_REQ_028).
            untitled = [r for r in data["incomplete"] if r["id"]]
            if untitled:
                p.append(problem(IGNORED, f"{plural(len(untitled), 'exigence')} sans titre, ignorée"
                                           f"{'s' if len(untitled) > 1 else ''} à l'import : "
                                           + listed(r["id"] for r in untitled), "renseigner la colonne Titre",
                                 f"ligne{'s' if len(untitled) > 1 else ''} " + listed(str(r["row"]) for r in untitled)))
            unnamed = [str(r["row"]) for r in data["incomplete"] if not r["id"]]
            if unnamed:
                s_ = "s" if len(unnamed) > 1 else ""
                p.append(problem(IGNORED, f"{plural(len(unnamed), 'ligne')} sans ID d'exigence, ignorée{s_} à "
                                           f"l'import : ligne{s_} {listed(unnamed)}", 
                                 "renseigner l'ID de l'exigence, ou vider la ligne",
                                 f"ligne{s_} {listed(unnamed)}"))

            # Ce que fait l'import, calculé par les fonctions de l'import sur la base en mémoire (rien n'est écrit). Le
            # fichier va dans un tome : celui de la base qui contient le plus de ses exigences (un nouveau tome quand il
            # n'y en a aucun ; le tome n'est jamais deviné d'après le nom du fichier). Un numéro répété garde sa
            # première ligne ; une exigence d'un autre tome fait rejeter le fichier (un fichier ne porte qu'un tome) et reste
            # dans son tome.
            existing = [{**r, "tome": t} for t, rs in tomes.items() for r in rs.values()]
            before = {r["id"]: r for r in existing}
            fresh = list(dict.fromkeys(r["id"] for r in reqs))
            touched = {}
            for i in fresh + [r["id"] for r in outside]:
                if i in before:
                    touched.setdefault(before[i]["tome"], []).append(i)
            if chosen_tome is not None:
                # Le tome choisi : un tome de la base (sans tenir compte des majuscules), ou un nouveau tome.
                wanted = str(chosen_tome).casefold()   # str() : PyCharm ne suit pas le « is not None » ci-dessus
                target = next((t for t in tomes if (t or "").casefold() == wanted), None) \
                    or chosen_tome or "(nouveau tome)"
            else:
                target = max(touched, key=lambda t: len(touched[t])) if touched else "(nouveau tome)"
            found["target"] = target
            conflicts = self.requirements.conflicts(reqs, target, mode, existing)
            elsewhere = {d["id"] for d in conflicts["duplicates"]}
            # Les lignes d'un numéro répété : la première, telle qu'elle est lue.
            repeated = [{**r, "chosen": r["rows"][0]["row"]} for r in data["repeated"]]
            resolved = [r for r in RequirementsDatabase.resolve(reqs, {**conflicts, "repeated": repeated}, True)
                        if r["id"] not in elsewhere]
            plan = RequirementsDatabase.merge(list(tomes[target].values()) if target in tomes else None, resolved, mode)
            # Les différences avec le tome, comme la fenêtre d'import les montre (un tome qui a déjà des exigences, un
            # fichier qui n'est pas rejeté pour des exigences d'un autre tome).
            stored = FileDatabase.safe_name(name)
            clash = RequirementsDatabase.name_conflict(stored, "" if target == "(nouveau tome)" else target, mode, names)
            refused = bool(conflicts["duplicates"]) or not reqs or bool(clash)
            if target in tomes and not refused:
                found["diff"] = RequirementsDatabase.diff_of(list(tomes[target].values()), resolved, mode)
                self._add_reasons(found["diff"], tomes[target], deleted.get(target, set()), resolved, data)
                found["diff_tome"] = target
            added, removed, changes = plan["added"], plan["removed"] if reqs else [], plan["updated"]
            changes = {i: [f for f in fields if f in FIELD_LABELS] for i, fields in changes.items()}
            changes = {i: fields for i, fields in changes.items() if fields}
            unchanged = len([i for i in fresh if i in before]) - len(changes)
            found["reference_changes"] = {f: sum(f in fields for fields in changes.values()) for f, _ in REFERENCE_FIELDS}
            found["tomes"] = sorted(touched, key=natural_key)
            found["tome"] = ", ".join(found["tomes"]) or "aucun (exigences nouvelles)"
            # Le bilan de l'import (NXV_IMPORT_REQ_027) ; un fichier rejeté n'importe rien : ce qu'il contient est alors
            # seulement comparé à la base.
            skipped = len(outside) + len(bad) + len(data["incomplete"])
            found["facts"].append(
                "fichier rejeté, rien n'est importé ; par rapport à la base : " + ", ".join(
                    [plural(len(added), "nouvelle"), plural(len(changes), "modifiée"), plural(unchanged, "inchangée")])
                if refused else "bilan de l'import : " + ", ".join(
                    [plural(len(added), "ajoutée"), plural(len(changes), "mise à jour", "mises à jour"),
                     plural(len(removed), "retirée"), plural(skipped, "ignorée")])
                     + f" ({plural(unchanged, 'inchangée')})")
            if touched:
                found["facts"].append(concerned_tomes(touched))
            found["facts"].append(f"importé dans le tome {target}"
                                  + (" (choisi)" if chosen_tome is not None else
                                     " (celui de la base qui contient le plus de ses exigences)"))
            # Exigences hors release déjà dans la base : ce que l'import en fait.
            for k, group in enumerate(data["outside"]):
                known = [r["id"] for r in group["requirements"] if r["id"] in before]
                if known:
                    gone = [i for i in known if i in removed]
                    fate = (f"retirée{'s' if len(gone) > 1 else ''} de la base" if len(gone) == len(known) else
                            f"gardée{'s' if len(known) > 1 else ''} en release {release} par la base" if not gone else
                            f"{len(gone)} retirée{'s' if len(gone) > 1 else ''} de la base")
                    ignored[k]["text"] += f" ; dont {len(known)} déjà en base, {fate}"
            # Le bilan de l'import, en tête du fichier dans le rapport : les exigences importées (dans quel tome) et
            # celles qui ne le sont pas, avec la raison. Un fichier rejeté n'importe rien.
            not_imported = []
            if clash:
                p.append(problem(BLOCKING, clash, "donner au fichier un autre nom, puis l'importer"))
                not_imported.append(("fichier rejeté : nom de fichier en conflit", [r["id"] for r in resolved]))
            elif conflicts["duplicates"]:
                not_imported.append(("fichier rejeté : il contient des exigences d'un autre tome de la base",
                                     [r["id"] for r in resolved] + sorted(elsewhere)))
            for group in data["outside"]:
                not_imported.append((f"hors de la release {release}"
                                     + (f" (release{'s' if ',' in group['key'] else ''} {group['key']})"
                                        if group["key"] else " (sans release)"),
                                     [r["id"] for r in group["requirements"]]))
            if bad:
                not_imported.append(("numéro hors du format des exigences", list(bad)))
            if untitled:
                not_imported.append(("sans titre", [r["id"] for r in untitled]))
            if unnamed:
                not_imported.append((
                    f"sans ID d'exigence (ligne{'s' if len(unnamed) > 1 else ''} {listed(unnamed)})", []))
            for r in data["repeated"]:
                rows = [str(v["row"]) for v in r["rows"]]
                not_imported.append((f"{r['id']} : ligne{'s' if len(rows) > 2 else ''} {', '.join(rows[1:])} "
                                     f"non retenue{'s' if len(rows) > 2 else ''} (la ligne {rows[0]} est importée)", []))
            found["outcome"] = {"tome": target, "imported": [] if refused else [r["id"] for r in resolved],
                                "not_imported": not_imported}
            if conflicts["duplicates"]:
                # Rien n'est importé : les exigences d'un autre tome sont données tome par tome.
                by_tome = {}
                for d in conflicts["duplicates"]:
                    by_tome.setdefault(d["existing"]["tome"], []).append(d["id"])
                in_base = set(touched) | ({target} if target in tomes else set())   # un nouveau tome n'y est pas
                p.append(problem(BLOCKING, f"le fichier contient des exigences de {plural(len(in_base), 'tome')} "
                                           f"de la base : importé dans {target}, "
                                           f"{plural(len(conflicts['duplicates']), 'exigence')} d'un autre tome, aucune "
                                           "exigence du fichier n'est importée : "
                                           + " ; ".join(f"{t} : {listed(ids)}" for t, ids in
                                                        sorted(by_tome.items(), key=lambda x: natural_key(x[0]))),
                                 "un fichier d'exigences ne porte qu'un tome : le scinder, une partie par tome"))
            if added:
                p.append(problem(INFO, f"{plural(len(added), 'exigence nouvelle', 'exigences nouvelles')}, absente"
                                       f"{'s' if len(added) > 1 else ''} de la base : " + listed(added),
                                 f"elles rejoindront le tome {target}" if touched or chosen_tome is not None else
                                 "à l'import, choisir le tome où elles vont"))
            for field, label in FIELD_LABELS.items():
                changed = [i for i, fields in changes.items() if field in fields]
                if changed:
                    where: list[str] = sorted({before[i]["tome"] for i in changed}, key=natural_key)
                    what = {"delegation": "à la délégation modifiée",
                            "validation": "à la validation modifiée (à qualifier, qualifiée, hors scope)"}.get(
                        field, f"au {label} modifié")
                    p.append(problem(INFO, f"{plural(len(changed), 'exigence')} de la base {what} "
                                           f"(tome{'s' if len(where) > 1 else ''} {', '.join(where)}) : " + listed(changed)))
            if removed:
                p.append(problem(CHECK, f"{plural(len(removed), 'exigence')} du tome {target} absente"
                                        f"{'s' if len(removed) > 1 else ''} du fichier : " + listed(removed),
                                 "l'import remplace le tome : elles seront retirées de la base, avec leur "
                                 "couverture ; les ajouter au fichier si elles doivent rester"))
            if not refused:
                self._check_linked(p, target, plan, mode)

            # La base en mémoire après ce fichier, telle que l'import la laisse : le tome importé devient la fusion ; un
            # fichier rejeté (exigences d'un autre tome, ou aucune de la release) la laisse telle quelle.
            if not refused:
                imported.add(target)
                waiting: list[str] = [str(q["name"]) for q in plans if q["tome"] == target]
                if waiting and self.config.get("process_plan"):
                    found["facts"].append(f"plan du tome {target} à réimporter après cet import : {', '.join(waiting)}")
                tomes[target] = {r["id"]: {"manual": None, "deleted": False, **r} for r in plan["merged"]}
                # Le fichier rejoint son tome : il en devient le seul fichier après un remplacement (ou un premier
                # import), le dernier après un complément.
                kept = names.get(target, []) if mode == "complement" else []
                names[target] = [*kept, stored]
            touched_all |= set(touched) | {target}
        replaced = {t: list(tomes.get(t, {}).values()) for t in touched_all}
        between = self._between_requirements(results, files, mode)
        plans = [{**q, "stale": q["stale"] or q["tome"] in imported} for q in plans]
        return {"results": results, "between": between, "plans": PlansInMemory(plans),
                "requirements": RequirementsInMemory(self.requirements, replaced)}

    def _check_linked(self, p, tome, plan, mode):
        """Ajoute à `p` ce que l'import d'un tome fait aux justificatifs et aux faits techniques de ses exigences :
        justificatifs à revoir ou perdus, faits techniques sans plus aucune exigence. `plan` : la fusion du fichier et
        du tome (RequirementsDatabase.merge).
        Exigences : NXV_JUSTIF_REQ_004, NXV_EXIG_REQ_008."""
        justified = self.justifs.by_requirement() if self.justifs and self.config.get("use_justifs") else {}
        review = [i for i, fields in plan["updated"].items() if i in justified and {"title", "iadt"} & set(fields)]
        if review:
            p.append(problem(CHECK, f"{plural(len(review), 'exigence')} au titre ou à l'IADT modifié : leurs "
                                    "justificatifs seront à revoir : " + listed(review),
                             "enregistrer de nouveau chaque justificatif après l'avoir revu (accueil, Justificatifs)"))
        lost = [i for i in plan["removed"] if i in justified]
        if lost:
            p.append(problem(CHECK, f"{plural(len(lost), 'exigence')} retirée{'s' if len(lost) > 1 else ''} : leurs "
                                    "justificatifs seront perdus : " + listed(lost),
                             "les ajouter au fichier si elles doivent rester"))
        orphans = []
        if self.faits and self.config.get("use_faits") and mode == "replace":
            orphans = self.faits.orphans(tome, [r["id"] for r in plan["merged"]])
        if orphans:
            several = len(orphans) > 1
            p.append(problem(SETTLE, f"{plural(len(orphans), 'fait technique', 'faits techniques')} sans plus aucune "
                                     "exigence après l'import : " + listed(f["number"] for f in orphans),
                             f"à l'import, choisir de le{'s' if several else ''} supprimer ou de "
                             f"le{'s' if several else ''} garder"))

    def _add_reasons(self, diff, current, deleted, resolved, data):
        """Ajoute aux différences d'un fichier avec son tome (RequirementsDatabase.diff_of) leur raison : « reason » de
        chaque champ changé, « reasons » {ID: texte} des exigences ajoutées et retirées. `current` : les exigences du
        tome, `deleted` : ses ID supprimés à la main, `data` : la lecture du fichier.
        Exigence : NXV_VERIF_REQ_009."""
        read = {r["id"]: r for r in resolved}
        headers = self.config.get("headers_requirements") or {}
        absent = {headers[text]: text for text in data.get("absent_columns") or () if text in headers}
        for item in diff["updated"]:
            for change in item["changes"]:
                field = change["field"]
                if field in absent:
                    reason = f"colonne « {absent[field]} » absente du fichier"
                elif field == "validation":
                    named = read[item["id"]].get("validation_releases") or []
                    reason = "« Validation releases » du fichier : " + (", ".join(named) or "vide")
                else:
                    reason = "valeur différente dans le fichier"
                if current[item["id"]].get("manual"):
                    reason += " ; la correction faite à la main dans la base est remplacée"
                change["reason"] = reason
        ignored = {**{r["id"]: "hors de la release de la base dans le fichier" for g in data["outside"]
                      for r in g["requirements"]},
                   **{r["id"]: "sans titre dans le fichier : ligne ignorée" for r in data["incomplete"] if r["id"]}}
        diff["reasons"] = {
            **{r["id"]: "supprimée à la main dans la base, rétablie par le fichier" if r["id"] in deleted
               else "absente du tome" for r in diff["added"]},
            **{r["id"]: ignored.get(r["id"], "absente du fichier") for r in diff["removed"]}}

    def _between_requirements(self, results, files, mode="replace"):
        """Problèmes entre fichiers d'exigences : en remplacement, un tome de la base concerné par plusieurs fichiers
        (le dernier importé l'emporterait) ; un numéro dans plusieurs fichiers."""
        found = []
        by_tome = {}
        for r in results:
            # Les tomes concernés par ses exigences, et celui où il est importé (choisi, ou deviné).
            for t in sorted(set(r.get("tomes", [])) | ({r["target"]} if r.get("target") not in (None, "(nouveau tome)")
                                                       else set()), key=natural_key):
                by_tome.setdefault(t, []).append(r["name"])
        for tome, names in sorted(by_tome.items(), key=lambda x: natural_key(x[0])):
            if len(names) > 1 and mode == "replace":
                found.append(problem(SETTLE, f"tome {tome} concerné par {len(names)} fichiers : {', '.join(names)}",
                                     "un import en remplacement remplace le tome : seul le dernier importé resterait ; "
                                     "les réunir en un fichier, ou importer les suivants en complément"))
        numbers = {}
        for name, content, *chosen in files:
            try:
                sheets = RequirementsDatabase.sheet_names(content)
                # La feuille choisie (classeur de plusieurs feuilles), la première à défaut.
                sheet = chosen[0] if chosen and chosen[0] in sheets else sheets[0]
                data = RequirementsDatabase.read_excel(content, sheet, self.config)
            except ValueError:
                continue
            for r in data["requirements"]:
                numbers.setdefault(r["id"], []).append(name)
        shared = {n: names for n, names in numbers.items() if len(set(names)) > 1}
        if shared:
            pairs = {}
            for n, names in shared.items():
                pairs.setdefault(" et ".join(sorted(set(names))), []).append(n)
            for names, ids in pairs.items():
                found.append(problem(SETTLE, f"{plural(len(ids), 'exigence')} dans plusieurs fichiers ({names}) : "
                                             + listed(ids),
                                     "une exigence n'appartient qu'à un tome : la retirer de l'un des fichiers"))
        return found

    # ------------------------------------------------------------------ #
    # Plans
    # ------------------------------------------------------------------ #

    @in_name_order
    def check_plans(self, files):
        """Vérifie des fichiers de plan d'acceptation [(nom, octets)] avec les règles de l'import : chaque plan est
        comparé aux exigences de son tome (PlansDatabase.differences), toute différence est Bloquant. Le tome est
        celui des exigences de la base que le plan cite (le nom du fichier n'est pas utilisé). Un plan accepté
        remplace les plans de son tome : la couverture après import est calculée ainsi.
        Exigences : NXV_IMPORT_REQ_031, NXV_IMPORT_REQ_034."""
        reqs = [r for r in self.requirements.requirements() if not r["deleted"]]
        tome_of = {r["id"]: r["tome"] for r in reqs}
        # Les plans de la base ; ceux acceptés y remplacent ceux de leur tome une fois tous les fichiers jugés.
        plans = [dict(q) for q in self.plans.plans(config=self.config)]
        results, contents, accepted = [], [], []
        for k, (name, content) in enumerate(files, 1):
            found: dict = {"name": name, "tome": "", "problems": [], "facts": [], "tomes": []}
            results.append(found)
            p = found["problems"]
            if bad := wrong_type("plans", name):
                p.append(bad)
                continue
            try:
                data = PlansDatabase.readable(content, self.config)
            except ValueError as e:
                p.append(problem(BLOCKING, f"fichier illisible ou rejeté : {e}", fix_of(
                                 e, "le plan doit avoir au moins un tableau dont la première ligne porte les en-têtes "
                                 "Exigence, IADT, MOC, Délégation et Validation (textes réglés dans Configuration > Plan "
                                 "d'acceptation)")))
                continue
            entries = PlansDatabase.entries(data["rows"])
            contents.append((name, entries))
            found["facts"].append(f"{plural(len(entries), 'exigence')} lue{'s' if len(entries) > 1 else ''} dans le plan")
            for skipped in data["skipped"]:   # un tableau de plan incomplet fait rejeter le plan, comme à l'import
                p.append(problem(BLOCKING, f"tableau de plan incomplet : {skipped}",
                                 "compléter les en-têtes du tableau (ou le retirer s'il ne fait pas partie du plan)"))
            # Le tome du plan : celui de ses exigences dans la base (le plus cité), comme à l'import.
            touched = {}
            for e in entries:
                if e["requirement"] in tome_of:
                    touched.setdefault(tome_of[e["requirement"]], []).append(e["requirement"])
            found["tomes"] = sorted(touched, key=natural_key)
            tome = PlansDatabase.cited_tome(entries, tome_of)
            if tome is None:
                found["tome"] = "aucun"
                p.append(problem(BLOCKING, "aucune exigence du plan n'est dans la base",
                                 "importer d'abord les exigences du tome, ou corriger les numéros"))
                continue
            found["tome"] = tome
            found["facts"].append(concerned_tomes(touched))
            # Les différences avec les exigences du tome, comme à l'import : chacune fait rejeter le plan. Elles sont
            # regroupées par sorte (et par champ), avec les exigences et les emplacements de leurs lignes.
            # Toutes les exigences du tome et uniquement elles : une exigence d'un autre tome refuse toujours le plan.
            diffs = PlansDatabase.other_tomes(
                PlansDatabase.differences(entries, self.plans.tome_requirements(tome), self.config), tome_of)
            # Chaque différence fait rejeter le plan, un numéro inconnu de la base aussi : un plan a exactement les
            # exigences de son tome.
            groups = {}
            for d in diffs:
                groups.setdefault((d["kind"], d["field"]), []).append(d)
            labels = dict(COMPARED)
            for (kind, field), items in groups.items():
                ids = [d["requirement"] for d in items]
                places = self._places([x for d in items for x in d["places"]])
                if kind == "unknown":
                    what = "ne sont pas des exigences" if len(ids) > 1 else "n'est pas une exigence"
                    text, fix = (f"{plural(len(ids), 'numéro')} qui {what} de la base : {listed(ids)}",
                                 "retirer ces lignes, ou corriger les numéros")
                elif kind == "other_tome":
                    others: list[str] = sorted({d["expected"] for d in items}, key=natural_key)
                    text, fix = (f"{plural(len(ids), 'exigence')} d'un autre tome que {tome} "
                                 f"({', '.join(others)}) : {listed(ids)} — un plan a toutes les exigences d'un tome "
                                 "et uniquement de ce tome", "retirer ces lignes : elles vont dans le plan de leur tome")
                elif kind == "duplicate":
                    text, fix = (f"{plural(len(ids), 'exigence')} citée{'s' if len(ids) > 1 else ''} plus d'une fois "
                                 f"dans le plan : {listed(ids)}",
                                 "ne garder qu'une ligne par exigence (une exigence n'apparaît qu'une fois dans un plan)")
                elif kind == "missing":
                    text, fix = (f"{plural(len(ids), 'exigence')} du tome {tome} absente{'s' if len(ids) > 1 else ''} "
                                 f"du plan : {listed(ids)}", "ajouter une ligne pour chacune, avec la référence du "
                                                             "fichier d'exigences")
                else:
                    shown = "; ".join(f"{d['requirement']} : « {d['plan']} » au lieu de « {d['expected']} »"
                                      for d in items)
                    more = ""
                    text, fix = (f"{plural(len(ids), 'exigence')} avec une {labels[field]} différente de celle du "
                                 f"fichier d'exigences : {shown}{more}",
                                 f"mettre la {labels[field]} du fichier d'exigences (une seule valeur par cellule)")
                p.append(problem(BLOCKING, text, fix, places))
            if not diffs:
                found["facts"].append(f"identique aux exigences du tome {tome} : le plan est accepté")
                replaced: list[str] = [str(q["name"]) for q in plans if q["tome"] == tome]
                if replaced:
                    p.append(problem(INFO, f"remplace le plan du tome {tome} déjà importé : {', '.join(replaced)}"))
                accepted.append((found, {"file_id": -k, "name": name, "tome": tome, "stale": False,
                                         "releases": [self.config.get("release")]}))
        between = self._between_plans(results, contents)
        for found, plan in accepted:   # un plan rejeté, seul ou avec un autre du même tome, laisse la base telle quelle
            if not self._refused(found["problems"]):
                plans = [q for q in plans if q["tome"] != plan["tome"]] + [plan]
        return self._result("plans", results, between, self.requirements, PlansInMemory(plans),
                            "chaque plan accepté remplace les plans de son tome ; un plan rejeté ne change rien")

    @staticmethod
    def _places(places):
        """Emplacements de lignes de plan, tableau par tableau : « tableau 1, lignes 3, 4 ; tableau 2, ligne 7 »."""
        tables = {}
        for t, r in places:
            tables.setdefault(t, []).append(str(r))
        return " ; ".join(f"tableau {t}, ligne{'s' if len(rows) > 1 else ''} {listed(rows)}" for t, rows in tables.items())

    @staticmethod
    def _between_plans(results, contents):
        """Problèmes entre fichiers de plan : même fichier deux fois ; un tome concerné par plusieurs plans de la même
        sélection est Bloquant pour chacun de ces plans (aucun n'est importé, comme à l'import).
        Exigence : NXV_IMPORT_REQ_035."""
        found = []
        names = [n for n, _ in contents]
        for n in sorted({n for n in names if names.count(n) > 1}):
            found.append(problem(SETTLE, f"fichier {n} sélectionné plusieurs fois", "n'en garder qu'un"))
        by_tome = {}
        for r in results:
            if r["tome"] and r["tome"] != "aucun":
                by_tome.setdefault(r["tome"], []).append(r["name"])
        for t, files in sorted(by_tome.items(), key=lambda x: natural_key(x[0])):
            if len(files) > 1:
                for r in results:
                    if r["name"] in files:
                        r["problems"].insert(0, problem(BLOCKING, f"tome {t} concerné par {len(files)} plans de la "
                                                                  f"même sélection : {', '.join(files)}",
                                                        "n'en importer qu'un : un tome a un seul plan"))
        return found

    # ------------------------------------------------------------------ #
    # STDHL (format 1, un par tome, et format unique)
    # ------------------------------------------------------------------ #

    @in_name_order
    def check_stdhl(self, files):
        """Vérifie des fichiers STDHL [(nom, octets)] comme à leur import : un STDHL n'est rattaché à aucun
        tome, il s'ajoute aux STDHL de la base, et un fichier STDHL de même nom est remplacé. Chaque exigence citée
        est cherchée dans toute la base, et les tests demandés pour elle comparés à ceux des STDHL de la base. Le
        point important : après l'import, chaque exigence de la plateforme de niveau système doit être citée par un
        STDHL.
        Exigences : NXV_IMPORT_REQ_041, NXV_IMPORT_REQ_042, NXV_VERIF_REQ_008, NXV_CONF_REQ_018."""
        release = self.config.get("release")
        default = self.config.get("system_platform")   # plateforme de niveau système (celle des STDHL)
        tome_of = {r["id"]: r["tome"] for r in self.requirements.requirements() if not r["deleted"]}
        # D'après leur référence : les exigences déléguées à une autre plateforme que celle de niveau système (non
        # spécifiées dans un STDHL).
        other = {r["id"] for r in self.requirements.requirements()
                 if default and not r["deleted"] and fold(r.get("delegation") or "") != fold(default)}
        ended = {r["id"] for r in self.requirements.requirements()
                 if not r["deleted"] and effective_validation(r) in ("qualified", "out_of_scope")}
        # Les STDHL de la base, copiés : chaque fichier à son tour y remplace ou y retire des lignes.
        docs: list[dict[str, Any]] = [{**d, "rows": list(d["rows"])} for d in self.stdhl.documents()]
        results, contents = [], []
        for k, (name, content) in enumerate(files, 1):
            found: dict = {"name": name, "tome": "", "problems": [], "facts": [], "tomes": []}
            results.append(found)
            p = found["problems"]
            if bad := wrong_type("stdhl", name):
                p.append(bad)
                continue
            try:
                data = StdhlDatabase.read_docx(content, name, self.config)
            except ValueError as e:
                data: dict[str, Any] = {"tables": 0, "error": str(e), "fix": fix_of(e, "")}
            if not data["tables"]:
                p.append(problem(BLOCKING, "fichier illisible ou rejeté : " + data.get("error", "aucun tableau STDHL "
                                           "valide (format par tome) ni test du format unique"),
                                 data.get("fix") or
                                 "format par tome : au moins un tableau dont la première ligne porte les en-têtes "
                                 "Description du test, Résultat attendu et Exigences associées ; format unique : des "
                                 "titres de test « <nom>_<n°> : <titre> » (Configuration > STDHL)"))
                continue
            for issue in data["issues"]:
                p.append(problem(CHECK, issue, "corriger le document"))
            # Format « unique » : les exigences associées d'un test doivent être celles de ses test cases ; un écart
            # fait rejeter le fichier à l'import, sauf avec stdhl2_skip_gaps (l'écart est alors une Dérogation) :
            # NXV_IMPORT_REQ_042, NXV_CONF_REQ_012.
            skip_gaps = bool(self.config.get("stdhl2_skip_gaps"))
            gaps = {}
            for x in data["gaps"]:
                gaps.setdefault((x["test"], x["side"]), []).append(x["requirement"])
            for (test, side), ids in gaps.items():
                where = ("citée{s} dans les test cases mais absente{s} des exigences associées" if side == "test case"
                         else "associée{s} citée{s} dans aucun test case").format(s="s" if len(ids) > 1 else "")
                p.append(problem(WAIVED if skip_gaps else BLOCKING,
                                 f"test {test} : {plural(len(ids), 'exigence')} {where} : " + listed(ids)
                                 + (waived_by("Ne pas bloquer sur un écart", "STDHL") if skip_gaps else ""),
                                 "mettre dans les exigences associées exactement les exigences des test cases"
                                 + (" ; le test couvre les exigences de ses test cases" if skip_gaps
                                    else " : le fichier n'est pas importable (ou cocher l'option dans Configuration > "
                                         "STDHL)")))
            # Paires exigence / test demandé, une fois chacune, dans l'ordre du document.
            pairs = list(dict.fromkeys((i, r["fiche"]) for r in data["rows"] for i in r["requirements"]))
            contents.append((name, pairs))
            found["facts"].append((f"format unique : {plural(data['tables'], 'test')}, {plural(data['cases'], 'test case')} · "
                                     if data["format"] == "unique" else "format par tome : " +
                                     f"{plural(data['tables'], 'tableau valide', 'tableaux valides')} · ")
                                  + f"{plural(len({i for i, _ in pairs}), 'exigence')}, "
                                  f"{plural(len({t for _, t in pairs if t}), 'test')}")
            # Une exigence inconnue de la base fait rejeter le fichier ; avec stdhl_skip_unknown (les deux formats),
            # elle est signalée (Dérogation) et n'est pas importée (NXV_IMPORT_REQ_041, NXV_CONF_REQ_012).
            unknown = list(dict.fromkeys(i for i, _ in pairs if i not in tome_of))
            skip_unknown = bool(self.config.get("stdhl_skip_unknown"))
            if unknown:
                p.append(problem(WAIVED if skip_unknown else BLOCKING,
                                 f"{plural(len(unknown), 'exigence inconnue', 'exigences inconnues')} de la base : "
                                 + listed(unknown) + (" — non importée" + ("s" if len(unknown) > 1 else "")
                                                      + waived_by("Ignorer les exigences inconnues", "STDHL")
                                                      if skip_unknown else " — le STDHL serait rejeté"),
                                 "corriger les numéros, ou importer d'abord ces exigences"))
            # Une exigence déléguée à une autre plateforme fait rejeter le fichier (les deux formats) ; avec
            # stdhl_skip_other_platform, elle est signalée (Dérogation) et n'est pas importée (NXV_IMPORT_REQ_041,
            # NXV_CONF_REQ_012).
            skip_other = bool(self.config.get("stdhl_skip_other_platform"))
            elsewhere = list(dict.fromkeys(i for i, _ in pairs if i in other))
            if elsewhere:
                p.append(problem(WAIVED if skip_other else BLOCKING,
                                 f"{plural(len(elsewhere), 'exigence')} déléguée{'s' if len(elsewhere) > 1 else ''} à "
                                 f"une autre plateforme que {default} : " + listed(elsewhere)
                                 + (" — non importée" + ("s" if len(elsewhere) > 1 else "")
                                    + waived_by("Ignorer les exigences d'une autre plateforme", "STDHL")
                                    if skip_other else " — le STDHL serait rejeté"),
                                 f"un STDHL ne spécifie que les exigences de {default} : les retirer, ou corriger la "
                                 "délégation dans le fichier d'exigences"))
            # Les exigences laissées de côté par ces options ne comptent plus dans la suite : elles ne sont pas importées.
            dropped = set(unknown if skip_unknown else []) | set(elsewhere if skip_other else [])
            if dropped:
                pairs = [(i, t) for i, t in pairs if i not in dropped]
                contents[-1] = (name, pairs)
            p.extend(self._not_expected([i for i, _ in pairs], "ce STDHL"))
            no_test = list(dict.fromkeys(i for i, t in pairs if not t))
            if no_test:
                p.append(problem(CHECK, f"{plural(len(no_test), 'exigence')} sans test SYS_ : " + listed(no_test),
                                 "mettre le nom du test (paragraphe SYS_…) avant son tableau"))
            # Une exigence peut être spécifiée dans plusieurs STDHL : rien n'est signalé, les tests demandés par chacun
            # s'additionnent.
            # Un fichier STDHL de même nom est remplacé à l'import (FileDatabase.remove_older).
            if any(d["name"] == name for d in docs if d["file_id"] > 0):
                p.append(problem(INFO, "un fichier STDHL de même nom est déjà importé : l'import le remplacera"))

            # Chaque paire par rapport aux STDHL de la base qui s'appliquent au tome de l'exigence : une exigence
            # nouvellement spécifiée, une exigence dont les tests changent, ou inchangée.
            kept = [(i, t) for i, t in pairs if i in tome_of]
            touched = {}
            for i, _ in kept:
                touched.setdefault(tome_of[i], set()).add(i)
            found["tomes"] = sorted(touched, key=natural_key)
            found["tome"] = ", ".join(found["tomes"]) or "aucun"
            asked = {}
            for d in docs:
                for row in d["rows"]:
                    for i in row["requirements"]:
                        if d["tome"] is None or d["tome"] == tome_of.get(i):
                            asked.setdefault(i, set()).add(row["test"])
            tests = {}
            for i, t in kept:
                tests.setdefault(i, set()).add(t)
            new = [i for i in tests if i not in asked]
            changed = [i for i in tests if i in asked and asked[i] != tests[i]]
            found["facts"].append(f"par rapport aux STDHL de la base : "
                                  f"{plural(len(new), 'exigence nouvellement spécifiée', 'exigences nouvellement spécifiées')}, "
                                  f"{len(changed)} au test modifié, {plural(len(tests) - len(new) - len(changed), 'inchangée')}")
            if touched:
                found["facts"].append(concerned_tomes(touched))
            # Une ligne par tome : les listes d'un STDHL de plusieurs tomes restent lisibles.
            for ids, text in ((new, "citée{s} par ce fichier et par aucun STDHL déjà importé"),
                              (changed, "de la base au test demandé modifié")):
                by_tome = {}
                for i in ids:
                    by_tome.setdefault(tome_of[i], []).append(i)
                for t, group in sorted(by_tome.items(), key=lambda item: natural_key(item[0])):
                    p.append(problem(INFO, f"tome {t} : {plural(len(group), 'exigence')} "
                                           + text.format(s="s" if len(group) > 1 else "") + " : " + listed(group)))

            specified_before = {i for d in docs for row in d["rows"] for i in row["requirements"]}
            # Les STDHL après ce fichier, comme à l'import : un fichier STDHL de même nom laisse la place, le fichier
            # s'ajoute (sans tome : il vaut pour toutes les exigences qu'il cite).
            after = [d for d in docs if d["name"] != name]
            after.append({"file_id": -k, "name": name, "tome": None, "releases": [release], "issues": [],
                          "rows": [{"requirements": [i], "test": test} for i, test in kept]})
            # Exigences de la plateforme de niveau système citées par aucun STDHL : celles qui ne l'étaient déjà pas,
            # et celles qui ne le sont plus (le fichier remplace un fichier de même nom qui les citait).
            specified = {i for d in after for row in d["rows"] for i in row["requirements"]}
            # Un fichier rejeté ne change rien : ses problèmes sont donnés, mais la base reste telle quelle.
            if not self._refused(p):
                docs = after
            # Les exigences attendues dans un STDHL : celles de la plateforme de niveau système, à qualifier (une
            # exigence qualifiée ou hors scope n'est pas attendue).
            top = sorted((i for i in tome_of if i not in other and i not in ended), key=natural_key)
            still = [i for i in top if i not in specified_before and i not in specified]
            lost = [i for i in top if i in specified_before and i not in specified]
            for ids, text, fix in (
                    (still, "citée{s} dans aucun STDHL, ni ceux déjà importés ni ce fichier",
                     "les ajouter à ce STDHL ou à un autre : toutes les exigences de {d} doivent être spécifiées"),
                    (lost, "citée{s} par le STDHL de même nom déjà importé, mais plus par aucun après l'import",
                     "les ajouter à ce fichier si elles doivent rester spécifiées")):
                by_tome = {}
                for i in ids:
                    by_tome.setdefault(tome_of[i], []).append(i)
                for t, group in sorted(by_tome.items(), key=lambda x: natural_key(x[0])):
                    s_ = "s" if len(group) > 1 else ""
                    p.append(problem(CHECK, f"{plural(len(group), 'exigence')} de {default} du tome {t} "
                                            + text.format(s=s_) + " : " + listed(group), fix.format(d=default)))
        between = self._between_stdhl(contents)
        # L'hypothèse suit l'option d'import (NXV_IMPORT_REQ_041, NXV_CONF_REQ_012).
        unknown_rule = ("n'est pas importée (dérogation)" if self.config.get("stdhl_skip_unknown")
                        else "fait rejeter le fichier")
        return self._result("stdhl", results, between, self.requirements, self.plans,
                            "le fichier s'ajoute aux STDHL de la base, sans tome ; un fichier STDHL de même nom est "
                            f"remplacé ; une exigence inconnue de la base {unknown_rule} ; format unique : la "
                            "couverture d'un test est l'ensemble des exigences de ses test cases",
                            stdhl=StdhlInMemory(docs))

    @staticmethod
    def _between_stdhl(contents):
        """Problèmes entre fichiers STDHL : le même fichier sélectionné deux fois. Une exigence peut être spécifiée
        dans plusieurs STDHL : rien n'est signalé.
        Exigence : NXV_IMPORT_REQ_040."""
        found = []
        names = [n for n, _ in contents]
        for n in sorted({n for n in names if names.count(n) > 1}):
            found.append(problem(SETTLE, f"fichier {n} sélectionné plusieurs fois", "n'en garder qu'un"))
        return found

    # ------------------------------------------------------------------ #
    # Fiches Robot
    # ------------------------------------------------------------------ #

    @in_name_order
    def check_robot(self, files):
        """Vérifie des fiches Robot [(nom, octets)] comme à leur import : chacune est un test de la
        plateforme de niveau système, elle s'ajoute aux fiches Robot de la base, et la fiche Robot du même test est
        remplacée (le test est le nom du fichier sans la date). Ses exigences sont comparées à celles que le STDHL demande pour son test (avec le STDHL dans le
        processus). Le point important : après l'import, chaque exigence à qualifier de la plateforme de niveau
        système devrait être citée par une fiche Robot.
        Exigences : NXV_IMPORT_REQ_045, NXV_IMPORT_REQ_046, NXV_IMPORT_REQ_069, NXV_CONF_REQ_012, NXV_CONF_REQ_018."""
        release = self.config.get("release")
        default = self.config.get("system_platform")
        skip_unknown = bool(self.config.get("robot_skip_unknown"))
        skip_other = bool(self.config.get("robot_skip_other_platform"))
        reqs = [r for r in self.requirements.requirements() if not r["deleted"]]
        tome_of = {r["id"]: r["tome"] for r in reqs}
        other = {r["id"] for r in reqs if default and fold(r.get("delegation") or "") != fold(default)}
        ended = {r["id"] for r in reqs if effective_validation(r) in ("qualified", "out_of_scope")}
        # Exigences demandées par le STDHL pour chaque test (avec le STDHL dans le processus).
        asked = {}
        if self.config.get("process_stdhl"):
            for d in self.stdhl.documents():
                for row in d["rows"]:
                    for i in row["requirements"]:
                        if row.get("test"):
                            asked.setdefault(row["test"], set()).add(i)
        docs: list[dict[str, Any]] = [{**d, "rows": list(d["rows"])}
                                      for d in (self.robot.documents() if self.robot is not None else [])]
        coded_before = {i for d in docs for row in d["rows"] for i in row["requirements"]}
        cited_by_refused = set()   # exigences citées par des fiches rejetées : elles ne manquent pas dans ces fichiers
        results, contents = [], []
        for k, (name, content) in enumerate(files, 1):
            found: dict = {"name": name, "tome": "", "problems": [], "facts": [], "tomes": []}
            results.append(found)
            p = found["problems"]
            if bad := wrong_type("robot", name):
                p.append(bad)
                continue
            try:
                data = RobotDatabase.read(content, name, self.config)
            except ValueError as e:
                p.append(problem(BLOCKING, "fichier rejeté : " + str(e), fix_of(
                                 e, f"une fiche Robot a une section « {self.config.get('robot_test_cases_section')} » "
                                 "avec au moins un test case, et son nom donne le test (Configuration > Robot)")))
                continue
            test = data["test"]
            contents.append((name, test))
            for issue in data["issues"]:
                p.append(problem(CHECK, issue, "corriger la fiche Robot"))
            # Écart entre exigences déclarées et codées : la fiche serait rejetée, sauf avec robot_skip_gaps (l'écart
            # est alors une Dérogation) : NXV_IMPORT_REQ_069, NXV_CONF_REQ_012.
            skip_gaps = bool(self.config.get("robot_skip_gaps"))
            for issue in RobotDatabase.gap_issues(data, self.config):
                p.append(problem(WAIVED if skip_gaps else BLOCKING,
                                 issue + (waived_by("Ne pas bloquer sur un écart", "Robot") if skip_gaps
                                          else " — la fiche Robot serait rejetée"),
                                 "déclarer dans la documentation de *** Settings *** les exigences codées, et coder "
                                 "les exigences déclarées" + ("" if skip_gaps else " (ou cocher l'option dans "
                                                                                   "Configuration > Robot)")))
            cited = RobotDatabase.cited(data)
            twice = RobotDatabase.duplicates(data["cases"])
            found["facts"].append(f"test {test} : {plural(len(data['cases']), 'test case')}, "
                                  f"{plural(len(data['declared']), 'exigence')}"
                                  + (f", dont {len(twice)} codée{'s' if len(twice) > 1 else ''} par plusieurs test "
                                     f"cases" if twice else ""))
            # Exigence inconnue ou d'une autre plateforme : refus, ou Dérogation avec l'option (NXV_IMPORT_REQ_046,
            # NXV_CONF_REQ_012).
            unknown = [i for i in cited if i not in tome_of]
            if unknown:
                p.append(problem(WAIVED if skip_unknown else BLOCKING,
                                 f"{plural(len(unknown), 'exigence inconnue', 'exigences inconnues')} de la base : "
                                 + listed(unknown) + (" — non importée" + ("s" if len(unknown) > 1 else "")
                                                      + waived_by("Ignorer les exigences inconnues", "Robot")
                                                      if skip_unknown else " — la fiche Robot serait rejetée"),
                                 "corriger les numéros, ou importer d'abord ces exigences"))
            elsewhere = [i for i in cited if i in other]
            if elsewhere:
                p.append(problem(WAIVED if skip_other else BLOCKING,
                                 f"{plural(len(elsewhere), 'exigence')} déléguée{'s' if len(elsewhere) > 1 else ''} à "
                                 f"une autre plateforme que {default} : " + listed(elsewhere)
                                 + (" — non importée" + ("s" if len(elsewhere) > 1 else "")
                                    + waived_by("Ignorer les exigences d'une autre plateforme", "Robot")
                                    if skip_other else " — la fiche Robot serait rejetée"),
                                 f"une fiche Robot ne couvre que les exigences de {default} : les retirer, ou corriger "
                                 "la délégation dans le fichier d'exigences"))
            dropped = set(unknown if skip_unknown else []) | set(elsewhere if skip_other else [])
            kept = [i for i in cited if i not in dropped and i in tome_of]
            p.extend(self._not_expected(kept, "cette fiche Robot"))
            for d in docs:
                if d["file_id"] < 0 or fold(d["test"]) != fold(test):
                    continue
                if robot_date(d["name"]) > robot_date(name):
                    p.append(problem(CHECK, f"la fiche Robot du test {test} déjà importée, {d['name']}, est plus "
                                             f"récente "
                                            "que ce fichier : l'import la remplacera par une version plus ancienne",
                                     "vérifier qu'il s'agit bien de la bonne version de la fiche Robot"))
                else:
                    p.append(problem(INFO, f"la fiche Robot du test {test} est déjà importée ({d['name']}) : l'import "
                                           "la remplacera"))
            # Par rapport au STDHL : le test est-il demandé, et ses exigences sont-elles celles demandées ?
            if self.config.get("process_stdhl"):
                if test not in asked:
                    p.append(problem(INFO, f"test {test} demandé par aucun STDHL",
                                     "vérifier le nom du fichier, ou ajouter le test au STDHL"))
                else:
                    wanted = [i for i in sorted(asked[test], key=natural_key) if i not in ended]
                    missing = [i for i in wanted if i not in kept]
                    extra = [i for i in kept if i not in asked[test]]
                    if missing:
                        p.append(problem(CHECK, f"{plural(len(missing), 'exigence')} demandée{'s' if len(missing) > 1 else ''}"
                                                f" par le STDHL pour le test {test} et citée{'s' if len(missing) > 1 else ''}"
                                                f" par aucun test case : " + listed(missing),
                                         "les ajouter à la balise des exigences d'un test case"))
                    if extra:
                        p.append(problem(INFO, f"{plural(len(extra), 'exigence')} citée{'s' if len(extra) > 1 else ''}"
                                               f" que le STDHL ne demande pas pour le test {test} : " + listed(extra)))
            touched = {}
            for i in kept:
                touched.setdefault(tome_of[i], set()).add(i)
            found["tomes"] = sorted(touched, key=natural_key)
            found["tome"] = ", ".join(found["tomes"]) or "aucun"
            if touched:
                found["facts"].append(concerned_tomes(touched))
            if self._refused(p):   # rejetée, elle ne change rien
                cited_by_refused |= set(kept)
                continue
            # Les fiches Robot après ce fichier, comme à l'import : la fiche du même test laisse la place.
            docs = [d for d in docs if d["name"] != name and fold(d["test"]) != fold(test)]
            docs.append({"file_id": -k, "name": name, "tome": None, "releases": [release], "issues": [],
                         "platform": default, "test": test, "cases": plural(len(data["cases"]), "test case"),
                         "rows": [{"requirements": [i], "test": test, "test_cases": ""} for i in kept]})
        # Exigences à qualifier de la plateforme de niveau système citées par aucune fiche Robot après l'import.
        coded = {i for d in docs for row in d["rows"] for i in row["requirements"]} | cited_by_refused
        top = [i for i in tome_of if i not in other and i not in ended]
        for ids, text, fix in (
                ([i for i in top if i not in coded and i not in coded_before],
                 "citée{s} par aucune fiche Robot, ni celles déjà importées ni ces fichiers",
                 "les ajouter à une fiche Robot : toutes les exigences à qualifier de {d} doivent être codées"),
                ([i for i in top if i in coded_before and i not in coded],
                 "citée{s} par une version déjà importée de ces fiches Robot, mais plus par aucune après l'import",
                 "les ajouter à ces fichiers si elles doivent rester codées")):
            by_tome = {}
            for i in ids:
                by_tome.setdefault(tome_of[i], []).append(i)
            for t, group in sorted(by_tome.items(), key=lambda item: natural_key(item[0])):
                if results:
                    s_ = "s" if len(group) > 1 else ""
                    results[-1]["problems"].append(problem(CHECK, f"{plural(len(group), 'exigence')} de {default} du "
                                                                  f"tome {t} " + text.format(s=s_) + " : "
                                                                  + listed(group), fix.format(d=default)))
        between = []
        names = [n for n, _ in contents]
        for n in sorted({n for n in names if names.count(n) > 1}):
            between.append(problem(SETTLE, f"fichier {n} sélectionné plusieurs fois", "n'en garder qu'un"))
        tests = [t for _, t in contents]
        for t in sorted({t for t in tests if tests.count(t) > 1}):
            between.append(problem(CHECK, f"test {t} donné par plusieurs fichiers sélectionnés",
                                   "un test est une fiche Robot : n'en garder qu'une"))
        return self._result("robot", results, between, self.requirements, self.plans,
                            "chaque fiche Robot est un test de la plateforme de niveau système (son nom de fichier) ; "
                            "elle s'ajoute aux fiches Robot de la base, la fiche du même test est remplacée ; une "
                            "exigence inconnue ou d'une autre plateforme est signalée et non importée (ou refuse le "
                            "fichier, selon Configuration > Robot)",
                            robot=RobotInMemory(docs))

    # ------------------------------------------------------------------ #
    # Résultats
    # ------------------------------------------------------------------ #

    def _not_expected(self, ids, kind):
        """Informations sur les exigences qualifiées ou hors scope (champ validation) citées par un STDHL ou
        des fiches (`kind`) : elles n'y sont pas attendues. Un problème par sorte, rien quand il n'y en a pas.
        Exigence : NXV_TRACE_REQ_004."""
        validation = {r["id"]: effective_validation(r) for r in self.requirements.requirements() if not r["deleted"]}
        found = []
        for state, label in (("qualified", "qualifiée"), ("out_of_scope", "hors scope")):
            group = [i for i in dict.fromkeys(ids) if validation.get(i) == state]
            if group:
                s_ = "s" if len(group) > 1 else ""
                agreed = label + (s_ if state == "qualified" else "")   # « hors scope » ne s'accorde pas
                found.append(problem(INFO, f"{plural(len(group), 'exigence')} {agreed} citée{s_} par {kind} : "
                                           + listed(group),
                                     f"une exigence {label} n'est attendue ni dans les STDHL ni dans les "
                                     "fichiers de résultats : "
                                     "la retirer, ou corriger sa validation dans le fichier d'exigences (une "
                                     "exigence associée à un fait technique est hors scope)"))
        return found

    @in_name_order
    def check_fiches(self, files):
        """Vérifie des fichiers de résultats XML [(nom, octets, plateforme)], export de l'outil de campagne, chacun
        venant de sa plateforme (obligatoire), avec les règles de l'import (FichesDatabase.screen). Une fiche ne
        modifie pas la base : un résultat par fichier, le fichier importé tel quel (un fichier de même nom remplacé).
        Le tome nommé dans le nom du fichier n'est pas utilisé : chaque exigence est cherchée dans toute la base. Les
        fichiers sont pris à tour de rôle, chacun après les précédents.
        Exigences : NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_049, NXV_IMPORT_REQ_050, NXV_CONF_REQ_018."""
        from donnees.fiches_db import FichesDatabase
        release = self.config.get("release")
        tome_of = {r["id"]: r["tome"] for r in self.requirements.requirements() if not r["deleted"]}
        docs: list[dict[str, Any]] = self.fiches.documents()
        covered_before = {i for d in docs for i in d["ids"]}
        results, names = [], [f[0] for f in files]
        for k, (name, content, *rest) in enumerate(files, start=1):
            p, facts = [], []
            platform = (rest[0] if rest else "") or ""
            if not platform:
                raise ValueError(f"{name} : choisir la plateforme d'où vient le fichier")
            if not self.config.is_platform(platform):
                raise ValueError(f"{name} : plateforme {platform} absente de la configuration")
            if bad := wrong_type("fiches", name):
                results.append({"name": name, "tome": "", "platform": platform, "problems": [bad], "facts": []})
                continue
            try:
                data = FichesDatabase.readable(content, self.config)
            except Exception as e:   # XML mal formé, aucun numéro d'exigence
                results.append({"name": name, "tome": "", "platform": platform,
                                "problems": [problem(BLOCKING, error_text(e), fix_of(
                                    e, "corriger le fichier (XML bien formé), ou les balises et propriétés "
                                       "(Configuration > Résultats)"))], "facts": []})
                continue
            found = self.fiches.screen(data, None, self.config, platform)
            # Une exigence inconnue refuse les fiches de la plateforme de niveau système ; ailleurs, elle est
            # ignorée. Une exigence déléguée ailleurs fait rejeter le fichier, sauf avec skip_non_delegated_req
            # (Dérogation : NXV_IMPORT_REQ_049, NXV_CONF_REQ_012).
            skip = FileDatabase.skip_unknown(self.config, platform)
            skip_delegated = FileDatabase.skip_non_delegated(self.config)
            if found["not_specified"]:   # une information : leurs lignes sont importées
                s_ = "s" if len(found["not_specified"]) > 1 else ""
                p.append(problem(INFO, f"{plural(len(found['not_specified']), 'exigence')} citée{s_} par aucun STDHL, "
                                       f"importée{s_} : " + listed(found["not_specified"])))
            if found["unknown"]:
                p.append(problem(INFO if skip else BLOCKING,
                                 f"{plural(len(found['unknown']), 'numéro')} absent"
                                 f"{'s' if len(found['unknown']) > 1 else ''} de la base des exigences : "
                                 + listed(found["unknown"]) + (" — les données liées à ces exigences seront ignorées"
                                                               if skip else " — le fichier serait rejeté"),
                                 "corriger les numéros, ou importer d'abord ces exigences"))
            p.extend(self._not_expected([i for _, _, ids, _ in found["rows"] for i in ids], "ces fichiers"))
            if found["delegated"]:
                # Une exigence n'est couverte que par une fiche de la plateforme à laquelle elle est déléguée.
                s_ = "s" if len(found["delegated"]) > 1 else ""
                p.append(problem(WAIVED if skip_delegated else BLOCKING,
                                 f"{plural(len(found['delegated']), 'exigence')} déléguée{s_} à une autre plateforme "
                                 f"que {platform} : " + listed(found["delegated"])
                                 + (f" — ignorée{s_}" + waived_by("Ignorer les exigences non déléguées", "Résultats")
                                    if skip_delegated else " — le fichier serait rejeté"),
                                 "une exigence n'est couverte que par un fichier de la plateforme à laquelle elle est "
                                 "déléguée (fichier d'exigences)"
                                 + ("" if skip_delegated else " ; pour les ignorer, cocher « Ignorer les exigences non "
                                                              "déléguées » (Configuration > Résultats)")))
            if found["unasked_tests"]:
                p.append(problem(INFO, f"{plural(len(found['unasked_tests']), 'test')} qu'aucun STDHL ne demande, "
                                       "importé" + ("s" if len(found["unasked_tests"]) > 1 else "") + " : "
                                       + listed(found["unasked_tests"])))
            if found["unasked_cases"]:
                s_ = "s" if len(found["unasked_cases"]) > 1 else ""
                p.append(problem(INFO, f"{plural(len(found['unasked_cases']), 'test case')} absent{s_} du STDHL de "
                                       f"leur test, importé{s_} : " + listed(found["unasked_cases"])))
            # Un résultat autre que PASSED, FAILED ou NOT RUN est traité comme NOT RUN (NXV_IMPORT_REQ_051).
            if data["unknown_results"]:
                s_ = "s" if len(data["unknown_results"]) > 1 else ""
                unknown = plural(len(data["unknown_results"]), "résultat inconnu", "résultats inconnus")
                p.append(problem(CHECK, f"{unknown}, "
                                        f"traité{s_} comme NOT RUN : "
                                        + listed(f"{t} / {c} : « {v} »" for t, c, v in data["unknown_results"]),
                                 "corriger le résultat dans le fichier (PASSED, FAILED ou NOT RUN)"))
            if found["untitled"]:
                p.append(problem(INFO, f"{plural(len(found['untitled']), 'test case')} sans titre, ignoré"
                                       f"{'s' if len(found['untitled']) > 1 else ''} (test"
                                       f"{'s' if len(set(found['untitled'])) > 1 else ''} "
                                       + listed(unique(found["untitled"])) + ")"))
            # Résultats des test cases gardés : ceux qui ont échoué, ceux non exécutés.
            cases = {}
            for test, case, ids, result in found["rows"]:
                if result != "NOT_RUN" or (test, case) not in cases:
                    cases[(test, case)] = result
            failed = [f"{t} / {c}" for (t, c), r in cases.items() if r == "FAILED"]
            not_run = [f"{t} / {c}" for (t, c), r in cases.items() if r == "NOT_RUN"]
            if failed:
                p.append(problem(INFO, f"{plural(len(failed), 'test case')} FAILED : " + listed(failed)))
            if not_run:
                p.append(problem(INFO, f"{plural(len(not_run), 'test case')} non exécuté"
                                       f"{'s' if len(not_run) > 1 else ''} : " + listed(not_run)))
            kept = unique(i for _, _, ids, _ in found["rows"] for i in ids)
            touched: list[str] = sorted({tome_of[i] for i in kept if i in tome_of}, key=natural_key)
            new = [i for i in kept if i not in covered_before]
            if new:
                p.append(problem(INFO, f"{plural(len(new), 'exigence')} sans résultat dans la base, couverte"
                                       f"{'s' if len(new) > 1 else ''} par ce fichier : " + listed(new)))
            if any(d["name"] == name for d in docs):
                p.append(problem(INFO, f"un fichier de même nom est déjà importé : il sera remplacé"))
            facts = [f"plateforme {platform}", f"format {data['format']}", plural(len({t for t, _ in cases}), "test"),
                     plural(len(cases), "test case"), plural(len(kept), "exigence importée", "exigences importées")]
            # Les fiches après ce fichier : un fichier de même nom lui laisse la place ; rejeté (la même règle qu'à
            # l'import), la base reste telle qu'elle était (NXV_VERIF_REQ_005).
            if FichesDatabase.refusal(found, self.config, platform) is None:
                docs = [d for d in docs if d["name"] != name]
                rows: list[dict[str, Any]] = [{"test_id": 0, "test": t, "test_case": c, "result": r, "requirements": list(ids)}
                        for t, c, ids, r in found["rows"]]
                docs.append({"file_id": -k, "name": name, "source": "xml", "platform": platform,
                             "tome": touched[0] if len(touched) == 1 else None, "releases": [release],
                             "ids": unique(i for row in rows for i in row["requirements"]), "rows": rows})
            results.append({"name": name, "tome": ", ".join(touched), "tomes": touched, "platform": platform,
                            "problems": p, "facts": facts,
                            "kept": kept})
        # Tests demandés par le STDHL et absents de toutes les fiches après l'import, pour les exigences de chaque
        # fichier.
        after = Verification(self.config, self.requirements, self.plans, self.stdhl, FichesInMemory(docs),
                             self.robot, self.justifs).run(())
        # Le statut de l'étape Résultats : le dernier, quelles que soient les étapes du processus retenu (sans plan
        # ou sans STDHL, il y en a moins de trois).
        missing = {r["id"]: r.get("tests_absent") or [] for r in after.get("rows", []) if r["statuses"][-1] == "test"}
        for r in results:
            absent = [f"{i} ({', '.join(missing[i])})" for i in r.pop("kept", []) if i in missing]
            if absent:
                r["problems"].append(problem(CHECK, f"{plural(len(absent), 'exigence')} sans tous les tests demandés par "
                                                    "le STDHL après import (PARTIEL) : " + listed(absent),
                                             "ajouter les tests manquants dans un fichier de résultats"))
        between = [problem(SETTLE, f"fichier {n} sélectionné plusieurs fois", "n'en garder qu'un")
                   for n in sorted({n for n in names if names.count(n) > 1})]
        return self._result("fiches", results, between, self.requirements, self.plans,
                            "le fichier est importé tel quel (un fichier de même nom est remplacé) ; les exigences "
                            "inconnues et les test cases sans titre sont ignorés ; un fichier rejeté laisse la base telle quelle ; le nom du "
                            "fichier n'est pas utilisé", fiches=FichesInMemory(docs))

    # ------------------------------------------------------------------ #
    # Justificatifs et faits techniques
    # ------------------------------------------------------------------ #

    def _read_workbook(self, read, name, content, cited, kind):
        """Lit un classeur de justificatifs ou de faits techniques avec la fonction de l'import (`read`), et cherche ses
        exigences (`cited`, celles d'une ligne) dans la base. Renvoie (résultat du fichier, ses lignes) ; les problèmes
        qui le feraient rejeter sont ceux de l'import, il n'a pas de lignes quand il est illisible ou d'un autre type
        que celui de sa boîte `kind` (« justifs » ou « faits »).
        Exigences : NXV_VERIF_REQ_001, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_058."""
        found: dict = {"name": name, "tome": "", "problems": [], "facts": [], "tomes": []}
        p = found["problems"]
        tome_of = {r["id"]: r["tome"] for r in self.requirements.requirements() if not r["deleted"]}
        if not tome_of:
            p.append(problem(BLOCKING, "aucune exigence dans la base", "importer d'abord les exigences"))
            return found, []
        if bad := wrong_type(kind, name):
            p.append(bad)
            return found, []
        try:
            data = read(content, self.config)
        except ValueError as e:
            p.append(problem(BLOCKING, "fichier rejeté : " + str(e), fix_of(
                e, "une feuille doit avoir en ligne 1 toutes les colonnes attendues (textes réglés dans la "
                   "Configuration)")))
            return found, []
        p.extend(problem(BLOCKING, e["text"], e["correction"], e["place"]) for e in data["errors"])
        ids = unique(i for row in data["rows"] for i in cited(row))
        unknown = [i for i in ids if i not in tome_of]
        if unknown:
            p.append(problem(BLOCKING, f"{plural(len(unknown), 'ID')} absent{'s' if len(unknown) > 1 else ''} de la "
                                       "base des exigences : " + listed(unknown) + " — le fichier serait rejeté",
                             "corriger les ID, ou importer d'abord ces exigences",
                             at_lines(row["row"] for row in data["rows"] if set(cited(row)) & set(unknown))))
        touched = {}
        for i in ids:
            if i in tome_of:
                touched.setdefault(tome_of[i], []).append(i)
        found["tomes"] = sorted(touched, key=natural_key)
        found["tome"] = ", ".join(found["tomes"]) or "aucun"
        found["facts"].append(f"feuille « {data['sheet']} »")
        if touched:
            found["facts"].append(concerned_tomes(touched))
        return found, data["rows"]

    @staticmethod
    def _twice(files):
        """Les problèmes entre fichiers : le même fichier choisi plusieurs fois."""
        names = [f[0] for f in files]
        return [problem(SETTLE, f"fichier {n} sélectionné plusieurs fois", "n'en garder qu'un")
                for n in sorted({n for n in names if names.count(n) > 1})]

    def _replaces(self, slot, name):
        """L'information qu'un fichier de même nom est déjà importé ; [] sinon.
        Exigences : NXV_IMPORT_REQ_007, NXV_CONC_REQ_014."""
        if not self.files.is_imported(slot, name):
            return []
        return [problem(INFO, "un fichier de même nom est déjà importé : il sera remplacé")]

    @in_name_order
    def check_justifs(self, files):
        """Vérifie des fichiers de justificatifs [(nom, octets)] comme à leur import (JustificatifsDatabase.read). Un
        justificatif de même exigence et de même référence est remplacé ; les fichiers sont pris à tour de rôle.
        Exigences : NXV_JUSTIF_REQ_002, NXV_VERIF_REQ_001, NXV_VERIF_REQ_011."""
        base = {r["id"]: r for r in self.requirements.requirements() if not r["deleted"]}
        # Ceux supprimés à la main comptent : l'import les remplace aussi (NXV_GEN_REQ_038).
        present = {key_of(j["requirement"], j["reference"]): j for j in (self.justifs.justifs() if self.justifs else [])
                   if not j["requirement_deleted"]}
        results = []
        for name, content in files:
            found, rows = self._read_workbook(JustificatifsDatabase.read, name, content,
                                              lambda row: [row["requirement"]], "justifs")
            results.append(found)
            p = found["problems"]
            known = [row for row in rows if row["requirement"] in base]
            p.extend(self._not_expected([row["requirement"] for row in known], "ce fichier"))
            # La méthode du justificatif et celle de l'exigence (son code IADT).
            by_test = unique(row["requirement"] for row in known if base[row["requirement"]]["iadt"] not in METHODS)
            if by_test:
                s_ = "s" if len(by_test) > 1 else ""
                p.append(problem(CHECK, f"{plural(len(by_test), 'exigence')} à vérifier par Test ou Démonstration : "
                                        f"leur justificatif est importé, mais ne les couvre pas : " + listed(by_test),
                                 f"retirer ce{'s' if s_ else ''} justificatif{s_}, ou corriger l'IADT dans le fichier "
                                 "d'exigences"))
            other = unique(row["requirement"] for row in known if row["method"] in METHODS
                           and base[row["requirement"]]["iadt"] in METHODS
                           and row["method"] != base[row["requirement"]]["iadt"])
            if other:
                p.append(problem(CHECK, f"{plural(len(other), 'exigence')} dont le justificatif n'a pas la méthode de "
                                        "son code IADT (Analyse ou Inspection) : " + listed(other),
                                 "corriger la méthode, ou l'IADT dans le fichier d'exigences"))
            # Ce que l'import remplace : un justificatif saisi ou venu d'un autre fichier.
            replaced = {}
            for row in known:
                old = present.get(key_of(row["requirement"], row["reference"]))
                if old and old.get("file") != name:
                    replaced.setdefault(old.get("file") or "", []).append(f"{row['requirement']} ({row['reference']})")
            for source, lines in replaced.items():
                where = f"venu{'s' if len(lines) > 1 else ''} de {source}" if source \
                    else f"saisi{'s' if len(lines) > 1 else ''} à la main"
                p.append(problem(CHECK, f"{plural(len(lines), 'justificatif')} {where}, remplacé"
                                        f"{'s' if len(lines) > 1 else ''} par ce fichier : " + listed(lines),
                                 "vérifier que ce fichier donne la bonne version"))
            p.extend(self._replaces("justif", name))
            bad = [row["requirement"] for row in rows if row["conform"] is False]
            if bad:
                p.append(problem(INFO, f"{plural(len(bad), 'justificatif')} non conforme{'s' if len(bad) > 1 else ''} "
                                       "(résultat FAILED) : " + listed(bad)))
            if rows:
                found["facts"].append(f"{plural(len(rows), 'justificatif')}, "
                                      + plural(len({row["requirement"] for row in rows}), "exigence"))
            if self._refused(p):
                continue
            # Les justificatifs après ce fichier : ceux d'un fichier de même nom lui laissent la place.
            present = {k: j for k, j in present.items() if j.get("file") != name}
            present.update({key_of(row["requirement"], row["reference"]): {**row, "file": name, "review": []}
                            for row in rows})
        after = {}
        for (requirement, _), j in present.items():
            after.setdefault(requirement, []).append(j)
        return self._result("justifs", results, self._twice(files), self.requirements, self.plans,
                            "chaque ligne est un justificatif ; celui de même exigence et de même référence est "
                            "remplacé ; un fichier rejeté laisse la base telle quelle", justifs=JustifsInMemory(after))

    @in_name_order
    def check_faits(self, files):
        """Vérifie des fichiers de faits techniques [(nom, octets)] comme à leur import (FaitsTechniquesDatabase.read).
        Chaque classeur remplace la liste précédente : les faits qu'il ne contient plus sont supprimés, ceux saisis à
        la main seulement avec l'accord de l'utilisateur (À régler ; la vérification les compte comme gardés). Une
        exigence à qualifier associée à un fait technique devient hors scope, et redevient à qualifier quand elle n'en
        a plus : la couverture après import en tient compte.
        Exigences : NXV_FT_REQ_001, NXV_FT_REQ_006, NXV_FT_REQ_008, NXV_FT_REQ_009, NXV_VERIF_REQ_001,
        NXV_VERIF_REQ_011."""
        facts = {fold(f["number"]): dict(f) for f in (self.faits.to_dict()["faits"] if self.faits else [])}
        links = self.faits.links() if self.faits else []
        tomes: dict[str, list[dict[str, Any]]] = {}
        base = {}
        for r in self.requirements.requirements():
            copy = dict(r)
            tomes.setdefault(r["tome"], []).append(copy)
            base[r["id"]] = copy
        label = lambda key: FACT_SEVERITIES.get(key, key or "")
        results = []
        for name, content in files:
            found, rows = self._read_workbook(FaitsTechniquesDatabase.read, name, content,
                                              lambda row: row["requirements"], "faits")
            results.append(found)
            p = found["problems"]
            rows = [row for row in rows if row["number"]]
            listed_ = {fold(row["number"]) for row in rows}
            described = [f"{facts[fold(row['number'])]['number']} (« {facts[fold(row['number'])]['description']} » → "
                         f"« {row['description']} »)" for row in rows if row["description"]
                         and fold(row["number"]) in facts
                         and facts[fold(row["number"])]["description"] != row["description"]]
            if described:
                p.append(problem(CHECK, f"{plural(len(described), 'fait technique', 'faits techniques')} de la base à "
                                        "la description modifiée : " + listed(described),
                                 "vérifier que ce fichier donne la bonne description"))
            graded = [f"{facts[fold(row['number'])]['number']} ({label(facts[fold(row['number'])]['severity'])} → "
                      f"{label(row['severity'])})" for row in rows if row["severity"]
                      and fold(row["number"]) in facts and facts[fold(row["number"])]["severity"] != row["severity"]]
            if graded:
                p.append(problem(CHECK, f"{plural(len(graded), 'fait technique', 'faits techniques')} de la base à la "
                                        "sévérité modifiée : " + listed(graded),
                                 "vérifier que ce fichier donne la bonne sévérité"))
            alone = [row["number"] for row in rows if not row["requirements"]]
            if alone:
                p.append(problem(INFO, f"{plural(len(alone), 'fait technique', 'faits techniques')} sans exigence : "
                                       + listed(alone)))
            new = [row["number"] for row in rows if fold(row["number"]) not in facts]
            if new:
                p.append(problem(INFO, plural(len(new), "nouveau fait technique", "nouveaux faits techniques") + " : "
                                       + listed(new)))
            # La liste précédente est remplacée : les faits absents du classeur partent avec les anciens classeurs ;
            # ceux saisis à la main, seulement si l'utilisateur le choisit à l'import.
            absent = [f for key, f in facts.items() if key not in listed_]
            gone = [f["number"] for f in absent if f["file_id"] is not None]
            manual = [f["number"] for f in absent if f["file_id"] is None]
            if gone:
                p.append(problem(INFO, f"{plural(len(gone), 'fait technique', 'faits techniques')} absent"
                                       f"{'s' if len(gone) > 1 else ''} du classeur, supprimé"
                                       f"{'s' if len(gone) > 1 else ''} à l'import avec "
                                       f"{'leurs' if len(gone) > 1 else 'ses'} associations : " + listed(gone)))
            if manual:
                several = len(manual) > 1
                p.append(problem(SETTLE, f"{plural(len(manual), 'fait technique saisi', 'faits techniques saisis')} à "
                                         f"la main et absent{'s' if several else ''} du classeur : " + listed(manual),
                                 f"à l'import, choisir de le{'s' if several else ''} supprimer ou de "
                                 f"le{'s' if several else ''} garder"))
            older = [r["name"] for r in self.files.list(slot="ft")] if self.files else []
            if older:
                p.append(problem(INFO, "remplace la liste des faits techniques importée de " + listed(older)))
            if self._refused(p):
                continue
            # Ce qui restera après l'import : les faits du classeur et leurs exigences, les faits saisis à la main
            # absents du classeur (gardés), et les associations faites à la main des faits du classeur.
            by_row = {fold(row["number"]): row for row in rows}
            count = {}
            for link in links:
                key = fold(link["number"])
                if (key not in listed_ and link["fact_file"] is None) or (key in listed_ and link["link_file"] is None):
                    count.setdefault(link["req_id"], set()).add(key)
            for key, row in by_row.items():
                for i in row["requirements"]:
                    count.setdefault(i, set()).add(key)
            before = {i: effective_validation(r) for i, r in base.items()}
            for i, r in base.items():
                r["facts"] = len(count.get(i, ()))
            scope = [i for i in sorted(base, key=natural_key)
                     if before[i] == "to_qualify" and effective_validation(base[i]) == "out_of_scope"]
            if scope:
                p.append(problem(INFO, f"{plural(len(scope), 'exigence')} à qualifier, hors scope après l'import "
                                       f"(associée{'s' if len(scope) > 1 else ''} à un fait technique) : "
                                       + listed(scope)))
            back = [i for i in sorted(base, key=natural_key)
                    if before[i] == "out_of_scope" and effective_validation(base[i]) == "to_qualify"]
            if back:
                p.append(problem(INFO, f"{plural(len(back), 'exigence')} hors scope par fait technique, de nouveau à "
                                       f"qualifier après l'import (plus aucun fait technique) : " + listed(back)))
            if rows:
                found["facts"].append(f"{plural(len(rows), 'fait technique', 'faits techniques')}, "
                                      + plural(len({i for row in rows for i in row["requirements"]}), "exigence"))
            # Le fichier suivant de la sélection remplace celui-ci : la base de comparaison devient ce classeur.
            facts = {key: {"number": row["number"], "description": row["description"], "severity": row["severity"],
                           "file_id": -1} for key, row in by_row.items()}
            facts.update({fold(f["number"]): f for f in absent if f["file_id"] is None})
            links = [link for link in links if fold(link["number"]) not in listed_ and link["fact_file"] is None]
            links += [{"req_id": i, "number": row["number"], "fact_file": -1, "link_file": -1}
                      for row in rows for i in row["requirements"]]
        return self._result("faits", results, self._twice(files), RequirementsInMemory(self.requirements, tomes),
                            self.plans, "chaque ligne est un fait technique, avec sa description, sa sévérité et ses "
                                        "exigences ; le classeur remplace la liste précédente des faits techniques ; "
                                        "un fichier rejeté laisse la base telle quelle")

    # ------------------------------------------------------------------ #
    # Résultat et rapport
    # ------------------------------------------------------------------ #

    @staticmethod
    def _refused(problems):
        """Un problème bloquant fait refuser le fichier : l'import ne changerait rien.
        Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_011."""
        return any(x["severity"] == BLOCKING for x in problems)

    @staticmethod
    def _verdict(problems):
        """(verdict, nombres par sévérité) d'une liste de problèmes : sa sévérité la plus grave.
        Exigences : NXV_VERIF_REQ_006, NXV_VERIF_REQ_014."""
        severities = [x["severity"] for x in problems]
        return next((s for s in SEVERITIES if s in severities), INFO), {s: severities.count(s) for s in SEVERITIES}

    @staticmethod
    def _counts_text(results, key):
        """« 1 rejeté, 2 avec des choix à faire, 3 importables, dont 1 avec dérogation » pour les verdicts
        results[i][key]. Exigences : NXV_VERIF_REQ_003, NXV_VERIF_REQ_014."""
        refused = sum(r[key] == BLOCKING for r in results)
        settle = sum(r[key] == SETTLE for r in results)
        loadable = sum(r[key] in (WAIVED, IGNORED, CHECK, INFO) for r in results)
        waived = sum(r[key] == WAIVED for r in results)
        return (f"{refused} rejeté{'s' if refused > 1 else ''}, {settle} avec des choix à faire, "
                f"{loadable} importable{'s' if loadable > 1 else ''}"
                + (f", dont {waived} avec dérogation" if waived else ""))

    def _result(self, step, results, between, requirements, plans, hypothesis, modes=None, between_by_mode=None,
                fiches=None, stdhl=None, robot=None, justifs=None):
        """Verdict de chaque fichier, tuiles avant et après, et le rapport HTML. Avec `modes` ({mode: (exigences,
        plans) en mémoire}), les fichiers sont jugés pour chaque import : verdict et tuiles par mode. `hypothesis` :
        comment l'import est simulé, montré dans la Synthèse (None quand la Synthèse le dit déjà). `fiches` : les fiches après import (vérification de fichiers de fiches), celles de
        la base sinon ; `stdhl` : de même, les STDHL après import (vérification de fichiers STDHL) ; `robot` : les
        fiches Robot après import (vérification de fichiers .robot) ; `justifs` : les justificatifs après import.
        Exigences : NXV_VERIF_REQ_005, NXV_VERIF_REQ_011."""
        before = Verification(self.config, self.requirements, self.plans, self.stdhl, self.fiches, self.robot,
                              self.justifs).run(())
        for r in results:
            r["verdict"], r["counts"] = self._verdict(r["problems"])
            for m, extra in (r.get("by_mode") or {}).items():
                r.setdefault("verdicts", {})[m] = self._verdict(r["problems"] + extra)[0]
        afters = {m: Verification(self.config, q, pl, st, fiches or self.fiches, robot or self.robot,
                                  justifs or self.justifs).run(())
                  for m, (q, pl, st) in (modes or {None: (requirements, plans, stdhl or self.stdhl)}).items()}
        labels = [t["label"] for t in next(iter(afters.values())).get("tiles", []) or before.get("tiles", [])]
        tiles = []
        for k, label in enumerate(labels):
            b = before.get("tiles", [])
            before_text = self._tile_text(b[k]) if k < len(b) else "—"
            after = {m: self._tile_text(a["tiles"][k]) if k < len(a.get("tiles", [])) else "—" for m, a in afters.items()}
            row: dict[str, Any] = {
                "label": label, "before": before_text, "after": after,
                "changed": any(v != before_text for v in after.values()),
                # Sens de chaque variation, pour la couleur de la valeur après import : « up » (hausse), « down »
                # (baisse).
                "trend": {m: self._trend(b[k] if k < len(b) else None,
                                         a["tiles"][k] if k < len(a.get("tiles", [])) else None)
                          for m, a in afters.items()}}
            # Une étape sans fichier (« à importer » dans la page) avant et après import : sa ligne est laissée de côté.
            if row["before"] == "—" and all(v == "—" for v in row["after"].values()):
                continue
            tiles.append(row)
        if step == "requirements":
            # La référence des exigences avant et après import : leur répartition par IADT, MOC et validation.
            def spread(source, name):
                reqs = [q for t in source.to_dict()["tomes"].values() for q in t["requirements"] if not q.get("deleted")]
                if name == "validation":
                    counts = {VALIDATION_STATES[s]: sum(effective_validation(q) == s for q in reqs)
                              for s in VALIDATION_STATES}
                else:
                    counts = {}
                    for q in reqs:
                        counts[q.get(name) or "vide"] = counts.get(q.get(name) or "vide", 0) + 1
                    counts = dict(sorted(counts.items(), key=lambda c: -c[1]))
                return " · ".join(f"{key} {v}" for key, v in counts.items() if v) or "—"
            sources = {m: q for m, (q, _, _) in (modes or {None: (requirements, plans, self.stdhl)}).items()}
            for field, label in (("iadt", "Exigences par IADT"), ("moc", "Exigences par MOC"),
                                 ("validation", "Exigences par validation")):
                if field == "moc" and not uses_moc(self.config):   # MOC non utilisé : pas de répartition
                    continue
                before_text = spread(self.requirements, field)
                after = {m: spread(q, field) for m, q in sources.items()}
                row: dict[str, Any] = {"label": label, "before": before_text, "after": after,
                                       "changed": any(v != before_text for v in after.values()),
                                       "trend": {}}   # une répartition : pas de sens de variation
                tiles.append(row)
        summary: dict[str, Any] = {
            "files": len(results), "between": len(between) + sum(len(v) for v in (between_by_mode or {}).values()),
            # Problèmes bloquants, des fichiers et entre eux : le bandeau d'un rapport de rejet les compte.
            "blocking": (sum((r.get("counts") or {}).get(BLOCKING, 0) for r in results)
                         + sum(x["severity"] == BLOCKING for x in between))}
        changed = {f: sum((r.get("reference_changes") or {}).get(f, 0) for r in results) for f, _ in REFERENCE_FIELDS}
        fields = [(f, label) for f, label in REFERENCE_FIELDS if f != "moc" or uses_moc(self.config)]
        reference_text = ("Référence modifiée : " + ", ".join(f"{label} {changed[f]}" for f, label in fields)
                          + ". " if any(changed.values()) else "")
        if modes:
            summary["text"] = (f"{plural(len(results), 'fichier vérifié', 'fichiers vérifiés')}. "
                               + " ; ".join(f"S'il {MODE_SHORT[m]} : "
                                            + self._counts_text([{"v": r["verdicts"][m]} for r in results if "verdicts" in r]
                                                                + [{"v": r["verdict"]} for r in results if "verdicts" not in r], "v")
                                            for m in modes)
                               + (f" ; {plural(summary['between'], 'problème')} entre les fichiers" if summary["between"] else "")
                               + ". " + reference_text + "Rien n'a été importé.")
        else:
            summary["text"] = (f"{plural(len(results), 'fichier vérifié', 'fichiers vérifiés')} : "
                               + self._counts_text(results, "verdict")
                               + (f" ; {plural(len(between), 'problème')} entre les fichiers" if between else "")
                               + ". Rien n'a été importé.")
        stamp = datetime.now()
        return {"summary": summary, "file_name": f"verification-{FILE_NAMES[step]}-{stamp:%Y-%m-%d-%H%M}.html",
                "html": self._html(step, results, between, tiles, hypothesis, stamp, list(modes or []),
                                   between_by_mode or {})}

    @staticmethod
    def _trend(before: Optional[dict], after: Optional[dict]) -> str:
        """Sens de la variation d'une tuile avant et après import : « up », « down » ou "" (inchangée). Une étape sans
        fichier avant et couverte après est une hausse, l'inverse une baisse. Une étape de couverture se compare par son taux exact (exigences trouvées / attendues, sans
        l'arrondi du pourcentage) : moins d'exigences attendues au même taux n'est pas une baisse. Une tuile sans
        attendu (Exigences) se compare par sa valeur.
        Exigence : NXV_VERIF_REQ_007."""
        if not before or not after:
            return ""
        # Une étape sans fichier d'un côté (« — ») : une couverture qui apparaît est une hausse, une qui disparaît une
        # baisse.
        if before.get("waiting") or after.get("waiting"):
            if before.get("waiting") and not after.get("waiting") and after.get("value"):
                return "up"
            if after.get("waiting") and not before.get("waiting") and before.get("value"):
                return "down"
            return ""
        measure = lambda t: (t["value"] / t["expected"] if t["expected"] else 1.0) if t.get("expected") is not None             else t["value"]
        old, new = measure(before), measure(after)
        return "up" if new > old else "down" if new < old else ""

    @staticmethod
    def _tile_text(tile):
        """Valeur d'une tuile telle que la page la montre ; une étape sans fichier (« à importer » dans la page) donne
        « — »."""
        if tile.get("waiting"):
            return "—"
        if tile.get("expected") is None:
            return str(tile["value"])
        return f"{tile['value']} / {tile['expected']} ({tile['percent']} %)"

    def _html(self, step, results, between, tiles, hypothesis, stamp, modes, between_by_mode):
        """Le rapport autonome.
        Exigences : NXV_VERIF_REQ_004, NXV_VERIF_REQ_005, NXV_VERIF_REQ_007."""
        e = lambda text: html.escape(str(text))
        badge = lambda s: f'<span class="badge {s}">{SEVERITY_LABELS[s]}</span>'
        verdict = lambda s: f'<span class="verdict {s}">{VERDICTS[s]}</span>'
        title = f"Rapport d'import — {STEP_TITLES[step]}"
        out = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><style>
:root {{ --text:#1c2330; --muted:#5e6878; --border:#d8dce3; --bg:#ffffff; --head:#eef0f4; }}
body {{ font-family: "Segoe UI", system-ui, sans-serif; color: var(--text); background: var(--bg); margin: 24px auto;
  max-width: 1100px; padding: 0 16px; font-size: 14px; line-height: 1.45; }}
h1 {{ font-size: 1.6rem; margin: 0 0 4px; color: #0569a3; padding-bottom: 6px; border-bottom: 3px solid #10aed6; }}
h2 {{ font-size: 1.15rem; margin: 30px 0 8px; padding: 7px 12px; color: #0569a3; background: #e8f4fb;
  border-left: 5px solid #0569a3; border-radius: 4px; }}
h3 {{ font-size: 1rem; margin: 16px 0 6px; padding: 2px 0 2px 10px; color: #1c2330; border-left: 4px solid #10aed6; }}
.mode {{ margin-left: 10px; }} .mode:first-child {{ margin-left: 0; }}
.meta {{ color: var(--muted); margin: 0 0 16px; }}
table {{ border-collapse: collapse; width: 100%; margin: 8px 0 12px; }}
th, td {{ border: 1px solid var(--border); padding: 6px 8px; text-align: left; vertical-align: top; }}
th {{ background: var(--head); font-weight: 600; }}
td.n {{ text-align: right; font-variant-numeric: tabular-nums; }} td.text {{ white-space: pre-line; }}
td.old {{ color: var(--st-failed-text); text-decoration: line-through; }} td.new {{ color: var(--st-passed-text); }}
.badge, .verdict {{ display: inline-block; border-radius: 10px; padding: 1px 8px; font-size: .85em; font-weight: 600;
  white-space: nowrap; }}
{report_css(self.config)}
/* Une dérogation : sa ligne, sa cellule de la synthèse et le bandeau en orange clair, gardé à l'impression
   (NXV_VERIF_REQ_013). */
tr.waived td, td.waived, .waived-note, .badge, .verdict {{ print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
.waived-note {{ border-left: 5px solid var(--st-partial-text); border-radius: 4px; padding: 8px 12px;
  margin: 8px 0 12px; }}
tr.changed td {{ font-weight: 600; }} td.up {{ background: var(--st-passed-bg); }} td.down {{ background: var(--st-partial-bg); }}
.facts {{ color: var(--muted); margin: 0 0 6px; }}
.hint {{ color: var(--muted); font-size: .9em; }}
table.outcome th {{ width: 30%; }} table.outcome td {{ word-break: break-word; }}
.company {{ display: flex; justify-content: flex-end; margin: 24px 0 0; }} .company img {{ height: 48px; }}
@media print {{ body {{ margin: 0; max-width: none; }} h2 {{ break-after: avoid; }} tr {{ break-inside: avoid; }} }}
</style></head><body>
<h1>{e(title)}</h1>
<p class="meta">{stamp:%d/%m/%Y %H:%M} · base en release {e(self.config.get("release"))} · {plural(len(results), "fichier vérifié", "fichiers vérifiés")} ·
rien n'a été importé</p>"""]
        mode_head = "".join(f"<th>{e(MODE_SHORT[m].capitalize())}</th>" for m in modes)
        out.append("<h2>Synthèse</h2>")
        if hypothesis:
            out.append(f"<p>Hypothèse : {e(hypothesis)}.</p>")
        if modes:
            out.append("<p>Chaque fichier est vérifié pour les deux imports : s'il <b>écrase la base</b> (import en "
                       + ("remplacement : les exigences des tomes concernés absentes du fichier sont retirées) et s'il "
                          "<b>modifie la base</b> (import en complément : rien n'est retiré). Le calcul suit le code de "
                          "l'import, sans rien écrire dans la base : sans tome choisi, le fichier va dans le tome qui "
                          "contient le plus de ses exigences ; un numéro répété garde sa première ligne ; une "
                          "exigence déjà dans un autre tome fait refuser le fichier.</p>" if step == "requirements"
                          else "remplacement : les STDHL des tomes concernés sont remplacés par le fichier) et s'il "
                          "<b>modifie la base</b> (import en complément : ses lignes remplacent celles des mêmes "
                          "exigences, les autres restent).</p>"))
        waived = sum(r["counts"][WAIVED] for r in results)
        if waived:
            # Les dérogations sont dites en tête du rapport : sans elles, ces fichiers seraient rejetés
            # (NXV_VERIF_REQ_013).
            out.append(f'<p class="waived-note"><b>{plural(waived, "dérogation")}</b> à une règle bloquante, '
                       f'accordée{"s" if waived > 1 else ""} par la configuration. Sans dérogation, '
                       'le fichier serait rejeté ; les lignes concernées sont en orange clair ci-dessous.</p>')
        out.append("<table><thead><tr><th>Fichier</th><th>Tomes de la base concernés</th>"
                   + (mode_head if modes else "<th>Résultat</th>")
                   + "<th>Bloquants</th><th>Dérogations</th><th>À régler</th><th>Ignorés</th><th>À vérifier</th>"
                   "<th>Informations</th></tr></thead><tbody>")
        for k, r in enumerate(results):
            cells = ("".join(f"<td>{verdict(r.get('verdicts', {}).get(m, r['verdict']))}</td>" for m in modes)
                     if modes else f"<td>{verdict(r['verdict'])}</td>")
            out.append(f'<tr><td><a href="#f{k}">{e(r["name"])}</a></td><td>{e(r["tome"] or "—")}</td>{cells}'
                       f'<td class="n">{r["counts"][BLOCKING]}</td>'
                       f'<td class="n{" waived" if r["counts"][WAIVED] else ""}">{r["counts"][WAIVED]}</td>'
                       f'<td class="n">{r["counts"][SETTLE]}</td>'
                       f'<td class="n">{r["counts"][IGNORED]}</td><td class="n">{r["counts"][CHECK]}</td>'
                       f'<td class="n">{r["counts"][INFO]}</td></tr>')
        out.append("</tbody></table>")
        if tiles:
            after_head = "".join(f"<th>Après import, s'il {e(MODE_SHORT[m])}</th>" for m in modes) or "<th>Après import</th>"
            out.append(f"<h2>Couverture avant et après import</h2><table><thead><tr><th>Étape</th><th>Avant</th>"
                       f"{after_head}</tr></thead><tbody>")
            for t in tiles:
                out.append(f'<tr class="{"changed" if t["changed"] else ""}"><td>{e(t["label"])}</td>'
                           f'<td class="n">{e(t["before"])}</td>'
                           # Après import : en vert une hausse, en orange une baisse.
                           + "".join(f'<td class="n {t["trend"].get(m, "")}">{e(v)}</td>'
                                     for m, v in t["after"].items()) + "</tr>")
            out.append("</tbody></table>")
        if between or any(between_by_mode.values()):
            out.append("<h2>Entre les fichiers</h2>")
            if between:
                out.append(self._problem_table(between, e, badge))
            for m, found in between_by_mode.items():
                if found:
                    out.append(f"<h3>{e(MODE_LABELS[m])}</h3>" + self._problem_table(found, e, badge))
        for k, r in enumerate(results):
            title = (" ".join(f'<span class="mode">s\'il {e(MODE_SHORT[m])} :</span> {verdict(r["verdicts"][m])}'
                              for m in modes) if "verdicts" in r else verdict(r["verdict"]))
            out.append(f'<h2 id="f{k}">{e(r["name"])}</h2><p class="facts">{title}</p>')
            facts = r["facts"]
            if facts:
                out.append(f'<p class="facts">{e(" · ".join(facts))}</p>')
            # Fichier d'exigences : le bilan de l'import, exigences importées (et dans quel tome) et non importées.
            outcome = r.get("outcome")
            if outcome:
                imported = outcome["imported"]
                skipped = outcome["not_imported"]
                count = sum(len(ids) for _, ids in skipped)
                out.append('<table class="outcome"><tbody>'
                           f'<tr><th>Importées dans le tome {e(outcome["tome"])} ({len(imported)})</th>'
                           f'<td>{e(listed(imported)) if imported else "aucune"}</td></tr>'
                           f'<tr><th>Non importées ({count})</th><td>'
                           + ("<br>".join(f"{e(reason)}" + (f" ({len(ids)}) : {e(listed(ids))}" if ids else "")
                                          for reason, ids in skipped) or "aucune")
                           + "</td></tr></tbody></table>")
            if modes and "by_mode" in r:
                out.append("<h3>Dans les deux cas</h3>")
            out.append(self._problem_table(r["problems"], e, badge) if r["problems"] else "<p>Aucun problème.</p>")
            for m, found in (r.get("by_mode") or {}).items():
                # Un import qui n'ajoute ni constat ni problème : rien à montrer pour lui.
                extra = r.get("mode_facts", {}).get(m)
                if not extra and not found:
                    continue
                out.append(f"<h3>{e(MODE_LABELS[m])}</h3>")
                if extra:
                    out.append(f'<p class="facts">{e(" · ".join(extra))}</p>')
                if found:
                    out.append(self._problem_table(found, e, badge))
            out.append(self._diff_html(r, e))
        out.append(company_logo_html())
        out.append("</body></html>")
        return "\n".join(out)

    @staticmethod
    def _diff_html(r, e):
        """Les différences d'un fichier d'exigences avec son tome, comme dans la fenêtre d'import : exigences ajoutées,
        modifiées (champ, avant, après, raison) et retirées (seulement s'il écrase la base) ; "" sans tome existant.
        Exigence : NXV_VERIF_REQ_009."""
        diffs = r.get("diffs") or {}
        replace, complement = diffs.get("replace"), diffs.get("complement")
        base = replace or complement or {}
        if not base:
            return ""
        removed = (replace or {}).get("removed", [])
        reasons = {**(complement or {}).get("reasons", {}), **(replace or {}).get("reasons", {})}
        rows = lambda reqs: "".join(f'<tr><td>{e(q["id"])}</td><td>{e(q.get("title", ""))}</td>'
                                    f'<td>{e(", ".join(q.get("releases") or []))}</td>'
                                    f'<td>{e(reasons.get(q["id"], ""))}</td></tr>' for q in reqs)
        head = ("<table><thead><tr><th>Exigence</th><th>Titre</th><th>Releases</th><th>Raison</th></tr></thead>"
                "<tbody>")
        out = [f"<h3>Différences avec le tome {e(r.get('diff_tome', ''))}</h3>",
               f'<p class="facts">{plural(len(base["added"]), "exigence ajoutée", "exigences ajoutées")}, '
               f'{plural(len(base["updated"]), "modifiée")} ; s\'il écrase la base, '
               f'{plural(len(removed), "retirée")}.</p>']
        if base["added"]:
            out.append(f'<p><b>Exigences ajoutées ({len(base["added"])})</b></p>{head}{rows(base["added"])}</tbody></table>')
        if base["updated"]:
            lines = "".join(f'<tr><td>{e(u["id"]) if k == 0 else ""}</td><td>{e(DIFF_LABELS.get(c["field"], c["field"]))}</td>'
                            f'<td class="old">{e(c["before"])}</td><td class="new">{e(c["after"])}</td>'
                            f'<td>{e(c.get("reason", ""))}</td></tr>'
                            for u in base["updated"] for k, c in enumerate(u["changes"]))
            out.append(f'<p><b>Exigences modifiées ({len(base["updated"])})</b></p><table><thead><tr><th>Exigence</th>'
                       f'<th>Champ</th><th>Avant</th><th>Après</th><th>Raison</th></tr></thead>'
                       f'<tbody>{lines}</tbody></table>')
        if removed:
            out.append(f'<p><b>Exigences retirées du tome, s\'il écrase la base ({len(removed)})</b></p>'
                       f'{head}{rows(removed)}</tbody></table>')
        return "".join(out)

    @staticmethod
    def _problem_table(problems, e, badge):
        """Tableau des problèmes, les plus graves d'abord ; une dérogation est en orange clair.
        Exigences : NXV_VERIF_REQ_006, NXV_VERIF_REQ_013."""
        order = {s: k for k, s in enumerate(SEVERITIES)}
        rows = sorted(problems, key=lambda x: order[x["severity"]])
        with_place = any(x["place"] for x in rows)
        head = "<th>Sévérité</th><th>Problème</th>" + ("<th>Emplacement</th>" if with_place else "") + "<th>Correction</th>"
        row = lambda x: '<tr class="waived">' if x["severity"] == WAIVED else "<tr>"
        body = "".join(f'{row(x)}<td>{badge(x["severity"])}</td><td class="text">{e(x["text"])}</td>'
                       + (f'<td>{e(x["place"])}</td>' if with_place else "") + f'<td>{e(x["correction"])}</td></tr>'
                       for x in rows)
        return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"
