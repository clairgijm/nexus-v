#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Vérification de la traçabilité de NEXUS-V : toute la chaîne, des exigences aux fiches d'essai, et son rapport.

Pour chaque exigence, run() donne un statut à chaque étape (plan d'acceptation, STDHL, fiches), l'étape où elle est
perdue et sa couverture, puis le verdict, les tuiles et les camemberts que la page montre tels quels. report() écrit
le même résultat dans un classeur Excel. Les cas douteux sont réglés à l'import des fichiers : il n'y a pas ici de
liste d'anomalies.

Règles :

  - un plan d'acceptation n'est chargé que s'il est identique aux exigences de son tome (plans_db.py) : un tome qui a
    un plan a toutes ses exigences à l'étape Plan ; un plan dont les exigences ont changé depuis est à recharger
    (PLAN À RECHARGER) ;
  - un STDHL ou un fichier de fiches couvre une exigence de son tome, ou de tous les tomes quand il n'appartient à
    aucun ;
  - une exigence qualifiée ou hors scope (champ validation, d'après « Validation releases ») n'est attendue ni dans
    les STDHL ni dans les fiches (QUALIFIÉE, HORS SCOPE) ;
  - seules les exigences déléguées à la plateforme de niveau système (configuration system_platform) sont spécifiées
    dans un STDHL : pour les autres, l'étape STDHL ne s'applique pas (AUTRE PLATEFORME) ;
  - une exigence est couverte par une fiche de la plateforme à laquelle elle est déléguée ; pour la plateforme de
    niveau système, chaque test que le STDHL lui associe doit la citer dans les fiches (sinon PARTIEL) ;
  - une fiche Robot (étape Robot, entre le STDHL et les fiches) couvre les exigences de la plateforme de niveau
    système qu'elle cite ; avec le STDHL, chaque test qu'il demande pour une exigence doit avoir sa fiche Robot qui la
    cite (sinon PARTIEL) ;
  - une étape sans aucun fichier chargé est à charger : ce n'est pas un défaut ;
  - seules les étapes du processus retenu pour la release sont vérifiées (configuration process_plan, process_stdhl,
    process_robot : Plan d'acceptation, STDHL et Robot facultatifs) ; sans STDHL, les fiches ne sont pas comparées aux tests demandés.

Exigences : NXV_CONC_REQ_008, NXV_TRACE_REQ_001.
"""
import io
import re
import time
from typing import Any

import openpyxl
from openpyxl.styles import PatternFill

from configuration import fold, plural, uses_moc
from requirements_db import effective_validation, write_sheet

SOURCE_NAME = "Exigences"
STAGE_PLAN, STAGE_STDHL, STAGE_ROBOT, STAGE_FICHES = "Plan d'acceptation", "STDHL", "Robot", "Fiches d'Essai"
STAGES = [STAGE_PLAN, STAGE_STDHL, STAGE_ROBOT, STAGE_FICHES]

# Statuts d'une exigence à une étape ; les codes sont aussi les noms de styles de la page.
OK, MISSING, NO_DOC, ERROR, PENDING = "ok", "ko", "nodoc", "err", "wait"
QUALIFIED, OUT_OF_SCOPE = "qualified", "scope"   # étapes STDHL et fiches : non attendue (champ validation)
NOT_EXPECTED = (QUALIFIED, OUT_OF_SCOPE)
OTHER = "other"   # étapes STDHL et Robot d'une exigence d'une autre plateforme que celle de niveau système
TEST_MISSING = "test"   # étapes Robot et Fiches : couverte, mais pas par chaque test demandé par le STDHL
STALE = "stale"   # étape Plan : le plan du tome a été chargé avant le dernier changement de ses exigences
# Exigences : NXV_TRACE_REQ_002, NXV_TRACE_REQ_010.
STATUS_LABELS = {OK: "OK", MISSING: "MANQUANT", NO_DOC: "DOC NON CHARGÉ", ERROR: "ERREUR", PENDING: "À CHARGER",
                 QUALIFIED: "QUALIFIÉE", OUT_OF_SCOPE: "HORS SCOPE", OTHER: "AUTRE PLATEFORME",
                 TEST_MISSING: "PARTIEL", STALE: "PLAN À RECHARGER"}

# Camembert de couverture des Fiches d'essai, par rapport à la délégation des exigences : les exigences couvertes par
# les fiches de leur plateforme de délégation, et les autres (NOT RUN, voir plus bas). Libellés courts (les aides des
# camemberts les expliquent).
NO_PLAN = "Absent"
# Couleurs réservées (styles de la page), les mêmes dans tous les camemberts : rouge vif pour absent des plans et les
# tests FAILED ; vert pour la part couverte ; gris pour NOT RUN. Aucune plateforme ne les prend.
COVERED_COLOR = "var(--ok)"
COVERED = "Couvert"
# Résultats des fiches XML : vert passé, rouge échoué, gris non exécuté (ou autre valeur).
# NOT RUN : un test non exécuté, ou (couverture par les fiches) une exigence qu'aucune fiche de sa plateforme ne couvre
# encore ; en gris, le rouge est réservé aux tests FAILED.
PASSED, FAILED, NOT_RUN = "PASSED", "FAILED", "NOT RUN"
# Exigence de la plateforme de niveau système à laquelle manque un test demandé par le STDHL (PARTIEL), mais dont
# tous les tests trouvés dans les fiches sont passés : en vert clair, ni PASSED ni FAILED.
PARTIAL = "PARTIALLY PASSED"
# Couverture d'une plateforme par tome (page Statistiques, onglet Couverture) : une exigence qu'aucune fiche de la
# plateforme ne couvre encore, à distinguer de NOT RUN (couverte, aucun test exécuté).
NOT_COVERED = "Non couverte"
NEUTRAL = (NO_PLAN, NOT_RUN, NOT_COVERED)   # parts « rien trouvé » des camemberts
# Parts des exigences qualifiées ou hors scope (champ validation) dans les statistiques et les camemberts : la
# qualifiée en début de barre, la hors scope en fin ; leurs couleurs sont réglées dans Configuration > Exigences
# (qualified_color, out_of_scope_color), voir Verification._reserved_color.
ENDED_QUALIFIED, ENDED_OUT = "Qualifiée", "Hors scope"
ENDED_PARTS = {"qualified": ENDED_QUALIFIED, "out_of_scope": ENDED_OUT}
# Exigence : NXV_STAT_REQ_006.
RESERVED = {NO_PLAN: "var(--not-covered)", COVERED: COVERED_COLOR,
            PASSED: "var(--ok)", PARTIAL: "var(--partial)", FAILED: "var(--not-covered)", NOT_RUN: "var(--muted)",
            NOT_COVERED: "var(--state-fiches)", ENDED_QUALIFIED: "", ENDED_OUT: ""}
REPORT_COLOURS = {OK: "C6EFCE", MISSING: "FFC7CE", STALE: "FFC7CE", NO_DOC: "FFEB9C", TEST_MISSING: "FFD8B0"}   # cellules de statut du rapport (PARTIEL en orange)
RESULT_COLOURS = {PASSED: "C6EFCE", PARTIAL: "E4F4D2", FAILED: "FFC7CE"}   # résultat des tests dans le rapport (NOT RUN sans couleur)


def unique(values):
    """Valeurs non vides sans doublon, dans leur ordre."""
    return list(dict.fromkeys(v for v in values if v))


def by_name(text):
    """Clé de tri d'un libellé : accents et casse ignorés, nombres dans leur ordre numérique.
    Exigence : NXV_GEN_REQ_008."""
    return [int(p) if i % 2 else p for i, p in enumerate(re.split(r"(\d+)", fold(text)))]


def result_parts(reqs):
    """Parts d'exigences à qualifier selon le résultat de leurs fiches : PASSED, PARTIALLY PASSED, FAILED, puis NOT RUN
    (aucun test exécuté, ou aucune fiche ne les couvre)."""
    return [(PASSED, [r for r in reqs if r.get("fiche_result") == PASSED]),
            (PARTIAL, [r for r in reqs if r.get("fiche_result") == PARTIAL]),
            (FAILED, [r for r in reqs if r.get("fiche_result") == FAILED]),
            (NOT_RUN, [r for r in reqs if r.get("fiche_result") not in (PASSED, PARTIAL, FAILED)])]


def percent(part, total):
    """Pourcentage entier, une moitié étant arrondie au-dessus."""
    return (200 * part + total) // (2 * total) if total else 0


class Verification:
    """Vérification de toute la chaîne, d'après les données des classes de documents."""

    def __init__(self, config, requirements, plans, stdhl, fiches, robot=None):
        """robot : la RobotDatabase (aucune : pas de fiche Robot)."""
        self.config = config
        self.requirements = requirements
        self.plans = plans
        self.stdhl = stdhl
        self.fiches = fiches
        self.robot = robot

    def _robot_documents(self):
        """Les fiches Robot enregistrées (aucune sans RobotDatabase)."""
        return self.robot.documents() if self.robot is not None else []

    # ------------------------------------------------------------------ #
    # Portée des documents
    # ------------------------------------------------------------------ #

    @staticmethod
    def _in_release(doc, requirement, selected):
        """Le document s'applique à l'une des releases de l'exigence (limitées à la sélection, s'il y en a une)."""
        # Sans sélection, chaque release de l'exigence compte ; avec une sélection, seules les releases sélectionnées
        # qu'elle a.
        wanted = [r for r in requirement["releases"] if r in selected] if selected else requirement["releases"]
        return any(r in wanted for r in doc["releases"])

    @staticmethod
    def _of_tome(docs, tome):
        """Fichiers STDHL ou de fiches qui s'appliquent à un tome : ceux qui lui sont rattachés, et ceux sans tome
        (tous les tomes)."""
        return [d for d in docs if d["tome"] is None or d["tome"] == tome]

    # ------------------------------------------------------------------ #
    # Vérification
    # ------------------------------------------------------------------ #

    def run(self, releases=()) -> dict[str, Any]:
        """Résultat de la vérification pour les releases sélectionnées (celles non déclarées sont laissées de côté),
        pour la page. Quand il n'y a rien à vérifier : {"message": pourquoi, vide sans aucune exigence}.
        Exigences : NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_004, NXV_TRACE_REQ_001."""
        # Seules les releases déclarées peuvent être sélectionnées (une release pour la base : la sélection est cette
        # release ou rien).
        declared = self.config.get("releases")
        releases = [r for r in releases if r in declared]
        selected = set(releases)
        tomes = self.requirements.to_dict()["tomes"]
        # Chaque exigence de la base, mise à plat avec son tome ; celles supprimées à la main ne sont pas vérifiées.
        # La validation qui compte : une exigence à qualifier associée à un fait technique est hors scope.
        every = [{**r, "validation": effective_validation(r), "tome": tome}
                 for tome, t in tomes.items() for r in t["requirements"] if not r["deleted"]]
        if not every:
            return {"message": ""}
        # Les exigences vérifiées : celles des releases sélectionnées (toutes sans sélection).
        requirements = [r for r in every if not selected or selected & set(r["releases"])]
        if not requirements:
            return {"message": f"Aucune exigence pour {'les releases' if len(releases) > 1 else 'la release'} "
                               f"{', '.join(releases)}."}

        # Contenu de chaque document, lu une fois dans la base ; chaque ligne y cherche ensuite son exigence.
        plans = self.plans.plans(config=self.config)
        stdhl = self.stdhl.documents()
        # Fiches d'essai : les XML et les Excel, chacune de la plateforme choisie à son import.
        fiches = self.fiches.documents()
        rows = self._rows(requirements, plans, stdhl, fiches, selected, self._robot_documents())
        # Étapes qui n'ont encore aucun fichier : nommées dans le verdict, et leurs tuiles disent « à charger ».
        stages = self.stages()
        waiting = [name for k, name in enumerate(stages) if any(r["statuses"][k] == PENDING for r in rows)]
        return {"names": stages, "rows": rows, "releases": releases, "waiting": waiting,
                "status_labels": STATUS_LABELS, "defects": sum(1 for r in rows if r["lost_at"]),
                "lost": [[name, sum(1 for r in rows if r["lost_at"] == name)] for name in stages],
                "verdict": self._verdict(rows, waiting, releases), "tiles": self._tiles(rows, waiting, releases),
                "charts": self._charts(rows, fiches), "tome_charts": self._tome_charts(rows, fiches),
                "platform_charts": self._platform_charts(rows, fiches),
                "result_charts": self._result_charts(rows, fiches),
                "result_tome_charts": self._result_tome_charts(rows, fiches),
                "platform_tome_charts": self._platform_tome_charts(rows, fiches)}

    def trace(self, req_id) -> dict[str, Any]:
        """La traçabilité d'une exigence, pour le schéma de la page : l'exigence et ses statuts (les mêmes que la
        vérification), les lignes des STDHL qui la citent (document, test demandé), les test cases des fiches qui la
        citent (test, test case, résultat, plateforme, fichier) et les liens entre eux :

            {"requirement": {...}, "statuses": [{stage, status, label}], "plans": [{key, document, places, stale}],
             "stdhl": [{key, document, test, found}], "cases": [{key, test, test_case, result, platform, file,
             delegated}], "links": [[clé, clé]], "use_plan": bool, "use_stdhl": bool}

        Le plan d'acceptation (traçabilité plan_exi) suit l'exigence : les lignes de STDHL, et les test cases qu'aucun
        STDHL ne demande, partent du plan quand il y en a un, de l'exigence sinon. Un test demandé par un STDHL est
        relié aux test cases de ce test (found faux : aucun dans les fiches). ValueError pour une exigence inconnue.
        Exigences : NXV_TRACE_REQ_020, NXV_SCHEMA_REQ_002."""
        tomes = self.requirements.to_dict()["tomes"]
        r = next(({**x, "validation": effective_validation(x), "tome": tome}
                  for tome, t in tomes.items() for x in t["requirements"] if x["id"] == req_id), None)
        if r is None:
            raise ValueError(f"exigence inconnue : « {req_id} »")
        stdhl = self.stdhl.documents()
        fiches = self.fiches.documents()
        robots = self._robot_documents()
        row = self._rows([r], self.plans.plans(config=self.config), stdhl, fiches, set(), robots)[0]
        stages = self.stages()
        # Le STDHL ne spécifie que les exigences de la plateforme de niveau système : pour une exigence déléguée à une
        # autre plateforme, ni colonne STDHL ni statut STDHL dans le schéma.
        system = (self.config.get("system_platform") or "").casefold()
        use_stdhl = STAGE_STDHL in stages and bool(system) and (r.get("delegation") or "").casefold() == system
        use_plan = STAGE_PLAN in stages
        # Les fiches Robot, comme le STDHL, ne concernent que les exigences de la plateforme de niveau système.
        use_robot = STAGE_ROBOT in stages and bool(system) and (r.get("delegation") or "").casefold() == system
        plans = [{"key": f"p{k}", "document": p["name"], "places": p["places"], "stale": p["stale"]}
                 for k, p in enumerate(self.plans.traces(req_id))] if use_plan else []
        origins = [p["key"] for p in plans] or ["req"]   # d'où partent les STDHL et les test cases
        asked = []
        for doc in self._of_tome(stdhl, r["tome"]) if use_stdhl else []:
            if self._in_release(doc, r, set()):
                for line in doc["rows"]:
                    if req_id in line["requirements"]:
                        asked.append({"key": f"s{len(asked)}", "document": doc["name"], "test": line.get("test", "")})
        cases = []
        for sheet in self._sheets(fiches, r, set()):
            if req_id not in sheet["ids"]:
                continue
            for test in sheet.get("tests", []):
                for case in test["cases"]:
                    if req_id in case["requirements"]:
                        cases.append({"key": f"c{len(cases)}", "test": test["test"], "test_case": case["test_case"],
                                      "result": case["result"],
                                      "platform": sheet["platform"], "file": sheet["name"],
                                      # Seule une fiche de la plateforme de délégation couvre l'exigence.
                                      "delegated": sheet["platform"] == r.get("delegation")})
        # Fiches Robot qui citent l'exigence : une par fichier (son test et ses test cases).
        coded = []
        for doc in robots if use_robot else []:
            for line in doc["rows"]:
                if req_id in line["requirements"]:
                    coded.append({"key": f"r{len(coded)}", "document": doc["name"], "test": doc["test"],
                                  "test_cases": line.get("test_cases", "")})
        # Un test demandé par le STDHL sans fiche Robot qui cite l'exigence (PARTIEL ou MANQUANT à l'étape
        # Robot) : un nœud « aucune fiche Robot » à sa place, pour que le lien du STDHL aux test cases passe par lui.
        if use_robot:
            for test in unique(line["test"] for line in asked if line["test"]):
                if not any(x["test"] == test for x in coded):
                    coded.append({"key": f"r{len(coded)}", "document": "", "test": test, "test_cases": "",
                                  "absent": True})
        links = [["req", p["key"]] for p in plans]
        # Un test demandé par le STDHL est relié à sa fiche Robot (ou à son nœud « aucune fiche Robot »), puis aux
        # test cases des fiches de ce test ; sans l'étape Robot, directement aux test cases.
        for line in asked:
            matches = [c for c in cases if line["test"] and c["test"] == line["test"]]
            codes = [x for x in coded if line["test"] and x["test"] == line["test"]]
            line["found"] = bool(matches)
            line["coded"] = bool(codes)
            links += [[o, line["key"]] for o in origins]
            links += [[line["key"], x["key"]] for x in codes] if codes else [[line["key"], c["key"]] for c in matches]
        asked_tests = {line["test"] for line in asked if line["test"]}
        for x in coded:
            x["found"] = any(c["test"] == x["test"] for c in cases)
            links += [[o, x["key"]] for o in origins] if x["test"] not in asked_tests else []
            links += [[x["key"], c["key"]] for c in cases if c["test"] == x["test"]]
        coded_tests = {x["test"] for x in coded}
        links += [[o, c["key"]] for c in cases if c["test"] not in asked_tests | coded_tests for o in origins]
        return {"requirement": {k: r.get(k) for k in ("id", "title", "tome", "iadt", "moc", "delegation", "validation",
                                                  "is_key", "is_special")},
                "statuses": [{"stage": s, "status": code, "label": STATUS_LABELS[code]}
                             for s, code in zip(stages, row["statuses"])
                             if (use_stdhl or s != STAGE_STDHL) and (use_robot or s != STAGE_ROBOT)],
                "plans": plans, "stdhl": asked, "robot": coded, "cases": cases, "links": links, "use_plan": use_plan,
                "use_stdhl": use_stdhl, "use_robot": use_robot}

    @staticmethod
    def tome_steps(result, loaded=None):
        """Étapes validées de chaque tome d'après le résultat de run() : {tome: [étapes]}, parmi plan, stdhl, robot
        et fiches (celles du processus retenu). Chaque étape est jugée seule, d'après les exigences du tome : plan quand
        toutes sont dans un plan à jour, stdhl quand toutes celles de la plateforme de niveau système sont citées par
        un STDHL (les autres ne sont pas attendues), fiches quand toutes celles à qualifier sont couvertes par les
        fiches. Une étape n'attend pas la précédente. `loaded` : les étapes qui ont au moins un fichier chargé (None :
        toutes) ; une étape sans fichier n'est jamais validée, même quand aucune exigence du tome n'y est attendue
        (plateforme de niveau système non réglée, exigences toutes qualifiées ou hors scope).
        Exigences : NXV_TRACE_REQ_021, NXV_TRACE_REQ_023, NXV_TRACE_REQ_024."""
        names = result.get("names") or STAGES   # les étapes du processus retenu, dans l'ordre
        passed = {STAGE_PLAN: (OK,), STAGE_STDHL: (OK, *NOT_EXPECTED, OTHER), STAGE_ROBOT: (OK, *NOT_EXPECTED, OTHER),
                  STAGE_FICHES: (OK, *NOT_EXPECTED)}
        keys = {STAGE_PLAN: "plan", STAGE_STDHL: "stdhl", STAGE_ROBOT: "robot", STAGE_FICHES: "fiches"}
        by_tome = {}
        for r in result.get("rows") or []:
            by_tome.setdefault(r["tome"], []).append(dict(zip(names, r["statuses"])))
        return {tome: [keys[name] for name in names if all(s[name] in passed[name] for s in rows)
                       and (loaded is None or keys[name] in loaded)]
                for tome, rows in by_tome.items()}

    def stages(self):
        """Étapes du processus retenu pour la release, dans l'ordre : Plan d'acceptation, STDHL et Robot quand ils
        sont retenus (configuration process_plan, process_stdhl, process_robot), puis Fiches d'essai.
        Exigences : NXV_PROCESS_REQ_001, NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_004."""
        return ([STAGE_PLAN] if self.config.get("process_plan") else []) \
            + ([STAGE_STDHL] if self.config.get("process_stdhl") else []) \
            + ([STAGE_ROBOT] if self.config.get("process_robot") else []) + [STAGE_FICHES]

    def _sheets(self, fiches, requirement, selected):
        """Fichiers de fiches qui peuvent couvrir une exigence : l'une de ses releases, et son tome (ou aucun tome)."""
        return [x for x in self._of_tome(fiches, requirement["tome"]) if self._in_release(x, requirement, selected)]

    def _rows(self, requirements, plans, stdhl, fiches, selected, robots=()):
        """Une ligne par exigence : ses statuts à chaque étape et sa couverture. robots : les fiches Robot.
        Exigences : NXV_IMPORT_REQ_040, NXV_TRACE_REQ_002, NXV_TRACE_REQ_003, NXV_TRACE_REQ_004, NXV_TRACE_REQ_005,
        NXV_TRACE_REQ_006, NXV_TRACE_REQ_007, NXV_TRACE_REQ_008, NXV_TRACE_REQ_009, NXV_TRACE_REQ_011,
        NXV_TRACE_REQ_012, NXV_TRACE_REQ_016."""
        # Plans chargés de chaque tome : un plan chargé est identique aux exigences de son tome ; il est à recharger
        # quand elles ont changé depuis (stale).
        plans_of = {}
        for plan in plans:
            plans_of.setdefault(plan["tome"], []).append(plan)
        # Index des lignes de STDHL par fichier puis par numéro d'exigence : une exigence ne regarde que les STDHL qui
        # s'appliquent à son tome.
        stdhl_hits = {}
        for doc in stdhl:
            for row in doc["rows"]:
                for req in row["requirements"]:
                    stdhl_hits.setdefault(doc["file_id"], {}).setdefault(req, []).append(row)
        # Tests des fiches Robot qui citent chaque exigence.
        robot_tests = {}
        for doc in robots:
            for row in doc["rows"]:
                for req in row["requirements"]:
                    robot_tests.setdefault(req, []).append(doc["test"])
        rows = []
        stages = self.stages()
        use_stdhl = STAGE_STDHL in stages   # sans STDHL, les fiches ne sont pas comparées aux tests qu'il demande
        for r in requirements:
            req_id = r["id"]
            # Plans de son tome : à jour, ou seulement à recharger.
            own_plans = plans_of.get(r["tome"], [])
            planned = any(not p["stale"] for p in own_plans)
            # STDHL qui s'appliquent à l'exigence (son tome, ou aucun tome) et fichiers de fiches qui la citent.
            docs = [d for d in self._of_tome(stdhl, r["tome"]) if self._in_release(d, r, selected)] if use_stdhl else []
            sheets = [x for x in self._sheets(fiches, r, selected) if req_id in x["ids"]]
            # Plateforme à laquelle l'exigence est déléguée (sa référence) ; une fiche de cette plateforme la couvre.
            platforms = {r["delegation"]} if r.get("delegation") else set()
            # Lignes de ces STDHL qui citent l'exigence, chacune avec le test (fiche SYS_) qu'elle demande.
            found = [row for d in docs for row in stdhl_hits.get(d["file_id"], {}).get(req_id, [])]
            # Qualifiée ou hors scope (champ validation) : attendue ni dans les STDHL ni dans les fiches.
            ended = {"qualified": QUALIFIED, "out_of_scope": OUT_OF_SCOPE}.get(r.get("validation"))
            # Seules les exigences déléguées à la plateforme de niveau système (leur référence) sont spécifiées dans un
            # STDHL.
            system_platform = self.config.get("system_platform")
            other = not ended and fold(r.get("delegation") or "") != fold(system_platform)
            # Tests demandés par le STDHL pour l'exigence, et tests des fiches de la plateforme de niveau système qui la
            # couvrent : chaque test demandé doit y être (davantage de tests dans les fiches ne gêne pas).
            default = system_platform
            asked = unique(row.get("test", "") for row in found)
            tested = unique(c["test"] for x in sheets if x["platform"] == default for c in x["rows"]
                            if req_id in c["requirements"])
            absent = [t for t in asked if t not in tested]
            # Fiches Robot qui citent l'exigence (leur test) ; avec le STDHL, chaque test demandé doit y être.
            coded = unique(robot_tests.get(req_id, []))
            uncoded = [t for t in asked if t not in coded]
            # La couverture est jugée par rapport à la délégation de l'exigence : seules les fiches d'une plateforme de
            # délégation comptent, et celles de la plateforme de niveau système seulement avec chaque test demandé par
            # le STDHL.
            covering = unique(x["platform"] for x in sheets if x["platform"] in platforms
                              and not (x["platform"] == default and absent))
            own = bool(covering)
            # Couverte par des fiches de la plateforme de niveau système, mais pas par chaque test demandé par le STDHL
            # : PARTIEL, pas MANQUANT.
            partial = not own and default in platforms and bool(tested) and bool(absent)
            # Un statut par étape, dans l'ordre de STAGES. Plan : à charger, manquant, à recharger, ou OK. STDHL
            # : qualifiée ou hors scope, autre plateforme, non demandé, à charger, trouvée, manquante dans les STDHL de
            # son tome, ou aucun STDHL chargé pour son tome. Fiches : qualifiée ou hors scope, à charger, couverte, un
            # test manquant, ou manquante.
            every = {
                STAGE_PLAN: PENDING if not plans else OK if planned else STALE if own_plans else MISSING,
                STAGE_STDHL: ended if ended else OTHER if other else PENDING if not stdhl
                else OK if found else MISSING if docs
                else NO_DOC,
                STAGE_ROBOT: ended if ended else OTHER if other else PENDING if not robots
                else TEST_MISSING if coded and uncoded else OK if coded else MISSING,
                STAGE_FICHES: ended if ended else PENDING if not fiches else OK if own else TEST_MISSING if partial
                else MISSING,
            }
            # Seules les étapes du processus retenu.
            statuses = [every[name] for name in stages]
            # L'étape où l'exigence est perdue : la première qui est un défaut (OK, à charger, qualifiée, hors scope,
            # autre plateforme et non demandé ne sont pas des défauts).
            lost = next((name for name, s in zip(stages, statuses)
                         if s not in (OK, PENDING, *NOT_EXPECTED, OTHER)), "")
            # Résultat des tests de l'exigence, par plateforme qui la couvre : FAILED si l'un a échoué, PASSED si tous
            # sont passés, NOT RUN sinon (les fichiers Excel des autres plateformes n'ont pas de résultat).
            # Exigences : NXV_TRACE_REQ_018, NXV_TRACE_REQ_019.
            def result_of(outcomes):
                return FAILED if "FAILED" in outcomes else PASSED if outcomes and all(v == "PASSED" for v in outcomes) \
                    else NOT_RUN
            results = {p: result_of([c.get("result") for x in sheets if x["platform"] == p for c in x["rows"]
                                     if req_id in c["requirements"]]) for p in ([] if ended else covering)}
            # PARTIEL : les tests trouvés de la plateforme de niveau système donnent quand même un résultat ;
            # tous passés, l'exigence n'est que partiellement passée (PARTIALLY PASSED), puisqu'un test demandé manque.
            if partial and not ended:
                run = result_of([c.get("result") for x in sheets if x["platform"] == default for c in x["rows"]
                                 if req_id in c["requirements"]])
                results[default] = PARTIAL if run == PASSED else run
            # Toutes plateformes : FAILED dès qu'une a échoué, PASSED si toutes sont passées, PARTIALLY PASSED si
            # toutes le sont au moins partiellement, NOT RUN sinon.
            values = list(results.values())
            fiche_result = (None if not values else FAILED if FAILED in values
                            else PASSED if all(v == PASSED for v in values)
                            else PARTIAL if all(v in (PASSED, PARTIAL) for v in values) else NOT_RUN)
            rows.append({**r, "statuses": statuses, "lost_at": lost, "fiche_result": fiche_result,
                         "results_by": results,
                         # Plateformes de délégation dont les fiches couvrent l'exigence (None : qualifiée ou hors
                         # scope).
                         "covered_by": None if ended else covering, "delegated_to": sorted(platforms),
                         # Tests demandés par le STDHL, trouvés dans les fiches (plateforme de niveau système), demandés
                         # mais pas trouvés.
                         "tests_asked": asked, "tests_found": tested, "tests_absent": absent,
                         # Tests des fiches Robot qui la citent, et tests demandés par le STDHL sans fiche Robot.
                         "tests_coded": coded, "tests_uncoded": uncoded})
        return rows

    # ------------------------------------------------------------------ #
    # Chiffres pour la page
    # ------------------------------------------------------------------ #

    @staticmethod
    def _scope(releases):
        """Releases sélectionnées, telles qu'affichées après un titre."""
        return f" (release{'s' if len(releases) > 1 else ''} {', '.join(releases)})" if releases else ""

    def _verdict(self, rows, waiting, releases):
        """{kind: style du verdict, text}.
        Exigences : NXV_STAT_REQ_001, NXV_STAT_REQ_008."""
        # Trois cas : des défauts (rouge), rien de faux pour l'instant mais des fichiers à charger (attente), tout est
        # cohérent (vert).
        total, defects, scope = len(rows), sum(1 for r in rows if r["lost_at"]), self._scope(releases)
        to_load = f" Reste à charger : {', '.join(waiting)}." if waiting else ""
        if defects:
            return {"kind": "ko", "text": f"Incohérences détectées{scope} : {plural(defects, 'exigence')} sur {total} "
                                          f"en défaut.{to_load}"}
        if waiting:
            return {"kind": "wait", "text": f"Vérification partielle{scope} : {plural(total, 'exigence')}, "
                                            f"aucun défaut pour l'instant.{to_load}"}
        return {"kind": "ok", "text": f"Cohérent{scope} : les {total} {SOURCE_NAME} sont présentes et correctes dans "
                                      f"tous les documents."}

    def _tiles(self, rows, waiting, releases):
        """Nombre d'exigences, puis OK / attendues pour chaque étape ; les exigences qualifiées ou hors scope ne sont
        pas attendues, ni, dans les STDHL, celles déléguées à une autre plateforme.
        Exigences : NXV_STAT_REQ_002, NXV_STAT_REQ_009."""
        tiles = [{"label": f"{SOURCE_NAME}{self._scope(releases)}", "value": len(rows)}]
        for k, name in enumerate(self.stages()):
            if name in waiting:
                tiles.append({"label": name, "waiting": True})
                continue
            # OK sur les exigences attendues à cette étape : celles qualifiées ou hors scope, d'une autre plateforme à
            # l'étape STDHL et celles sans STDHL demandé ne sont pas attendues.
            done = sum(1 for r in rows if r["statuses"][k] == OK)
            expected = sum(1 for r in rows if r["statuses"][k] not in (*NOT_EXPECTED, OTHER))
            tiles.append({"label": name, "value": done, "expected": expected, "percent": percent(done, expected)})
        return tiles

    def _reserved_color(self, label):
        """Couleur d'une part réservée : celle de la configuration pour les exigences qualifiées et hors scope, la
        couleur fixe sinon (RESERVED) ; "" pour une autre part.
        Exigences : NXV_STAT_REQ_006, NXV_STAT_REQ_013."""
        return {ENDED_QUALIFIED: self.config.get("qualified_color"),
                ENDED_OUT: self.config.get("out_of_scope_color")}.get(label) or RESERVED.get(label, "")

    def _chart(self, title, hint, parts, by_platform=False, colors=None, names=None):
        """Un camembert d'après [(libellé, [lignes d'exigence])] : les parts présentes (chacune avec les numéros de
        ses exigences, listés quand la part est cliquée), les plus petites regroupées dans « Autres » au-delà de
        chart_max_parts (configuration), ou de chart_max_parts_platforms pour un camembert à une part par plateforme.
        Les parts réservées (NOT RUN, Absent) sont toujours montrées et ne comptent pas dans le maximum.
        Exigences : NXV_STAT_REQ_003, NXV_STAT_REQ_010, NXV_CONF_REQ_019."""
        # Un camembert par plateforme peut montrer jusqu'à chart_max_parts_platforms parts (une par plateforme), les
        # autres chart_max_parts.
        maximum = self.config.get("chart_max_parts_platforms" if by_platform else "chart_max_parts")
        # Chaque part garde les numéros de ses exigences (`ids`) : la page les liste quand la part est cliquée. Les
        # parts vides sont laissées de côté.
        shown = [(label, [r["id"] for r in rs]) for label, rs in parts if rs]
        # Au-delà du maximum, les plus grandes parts sont gardées (une place laissée pour « Autres ») et les plus
        # petites sont regroupées dans « Autres » ; les parts réservées (NOT RUN, Absent, Couvert) ne sont jamais
        # regroupées.
        categories = [(label, ids) for label, ids in shown if label not in RESERVED]
        if len(categories) > maximum:
            kept = {label for label, _ in sorted(categories, key=lambda p: -len(p[1]))[:maximum - 1]}
            rest = [i for label, ids in categories if label not in kept for i in ids]
            shown = [(label, ids) for label, ids in shown if label in kept or label in RESERVED]
            # « Autres » avant les parts réservées.
            at = next((i for i, (label, _) in enumerate(shown) if label in RESERVED), len(shown))
            shown.insert(at, ("Autres", rest))
        # Parts (et légende) de la plus grande à la plus petite.
        shown.sort(key=lambda p: -len(p[1]))
        total = sum(len(ids) for _, ids in shown)
        # Une part qui porte le nom d'une plateforme a la couleur de cette plateforme, la même dans tous les camemberts.
        # Une part qui porte le nom d'une valeur d'un référentiel (plateforme, IADT) a sa couleur, la même dans tous les
        # camemberts.
        colors = self.config.get("colors").get("platforms" if by_platform else colors, {}) if by_platform or colors \
            else {}
        return {"title": title, "hint": hint,
                # `names` : libellé montré pour un code (IADT : sa signification), la couleur restant celle du code.
                "parts": [{"label": label if label in RESERVED else (names or {}).get(label) or label,
                           "count": len(ids), "percent": percent(len(ids), total), "neutral": label in NEUTRAL,
                           "ids": ids,
                           **({"color": self._reserved_color(label) or colors[label]} if label in RESERVED or label in colors
                              else {})} for label, ids in shown]}

    def _expected_platforms(self, rows):
        """Les exigences à qualifier (les qualifiées et les hors scope, covered_by None, ne sont attendues dans aucune
        fiche) et les plateformes de leur délégation : celles de la configuration d'abord, dans son ordre, puis les
        autres.
        Exigence : NXV_STAT_REQ_009."""
        expected = [r for r in rows if r["covered_by"] is not None]
        known = list(self.config.get("platforms"))
        return expected, known + sorted({p for r in expected for p in r["delegated_to"]} - set(known), key=by_name)

    def _platform_charts(self, rows, fiches):
        """Un camembert par plateforme à laquelle des exigences sont déléguées : couvertes par ses
        fiches ou non (page Fiches d'Essai). Les exigences qualifiées ou hors scope ne comptent pas.
        Exigence : NXV_STAT_REQ_003."""
        if not fiches:
            return []
        expected, platforms = self._expected_platforms(rows)
        charts = []
        for platform in platforms:
            delegated = [r for r in expected if platform in r["delegated_to"]]
            if delegated:
                chart = self._chart(
                    f"Plateforme {platform}", f"Exigences déléguées à {platform}.",
                    [(COVERED, [r for r in delegated if platform in r["covered_by"]]),
                     (NOT_RUN, [r for r in delegated if platform not in r["covered_by"]])])
                for part in chart["parts"]:   # la part couverte en vert (couleur réservée), NOT RUN en gris
                    if part["label"] != NOT_RUN:
                        part["color"] = COVERED_COLOR
                # Sa plateforme : la liste d'une part montre le résultat des tests de cette plateforme.
                charts.append({**chart, "platform": platform})
        return charts

    def _tome_charts(self, rows, fiches):
        """Une barre par tome (page Statistiques, onglet Fiches) : toutes les exigences du tome ; celles à qualifier
        couvertes par les fiches de chaque plateforme (celle à laquelle elles sont déléguées), à la couleur de la
        plateforme, puis NOT RUN ; les exigences qualifiées en début de barre et les hors scope en fin, qui ne sont
        pas attendues.
        Exigence : NXV_STAT_REQ_011."""
        if not fiches:
            return []
        tomes = list(self.config.get("tomes"))
        tomes += sorted({r["tome"] for r in rows} - set(tomes), key=by_name)
        known = list(self.config.get("platforms"))
        platforms = known + sorted({p for r in rows for p in r["covered_by"] or []} - set(known), key=by_name)
        tail = (NOT_RUN, ENDED_OUT)
        charts = []
        for tome in tomes:
            own = [r for r in rows if r["tome"] == tome]
            expected = [r for r in own if r["covered_by"] is not None]
            if own:
                chart = self._chart(
                    f"Tome {tome}", f"Exigences du tome {tome} : les qualifiées, puis celles à qualifier par plateforme "
                                    "dont les fiches les couvrent, ou NOT RUN, puis les hors scope.",
                    [(p, [r for r in expected if p in r["covered_by"]]) for p in platforms]
                    + [(NOT_RUN, [r for r in expected if not r["covered_by"]])]
                    + self._ended_parts(own), by_platform=True, names=self.config.get("platform_labels"))
                # Les qualifiées en début de barre ; NOT RUN puis les hors scope en bout de barre.
                chart["parts"].sort(key=lambda part: -1 if part["label"] == ENDED_QUALIFIED
                                    else tail.index(part["label"]) + 1 if part["label"] in tail else 0)
                charts.append(chart)
        return charts

    @staticmethod
    def _ended_parts(rows):
        """Les parts des exigences qualifiées et hors scope (champ validation) de `rows`.
        Exigence : NXV_STAT_REQ_013."""
        return [(label, [r for r in rows if r.get("validation") == state]) for state, label in ENDED_PARTS.items()]

    def _result_tome_charts(self, rows, fiches):
        """Une barre par tome (page Statistiques, onglet Résultats) : toutes les exigences du tome ; d'abord les
        exigences qualifiées, en vert clair ; puis celles à qualifier, toutes plateformes, PASSED, PARTIALLY PASSED (un
        test demandé par le STDHL manque, les autres sont passés), FAILED, NOT RUN (aucun
        test exécuté, ou pas encore couverte par une fiche de sa plateforme), comme le camembert des résultats de la page
        d'accueil ; enfin les hors scope. Les qualifiées et les hors scope ne sont pas attendues.
        Exigence : NXV_STAT_REQ_011."""
        if not fiches:
            return []
        tomes = list(self.config.get("tomes"))
        tomes += sorted({r["tome"] for r in rows} - set(tomes), key=by_name)
        order = (ENDED_QUALIFIED, PASSED, PARTIAL, FAILED, NOT_RUN, ENDED_OUT)
        charts = []
        for tome in tomes:
            own = [r for r in rows if r["tome"] == tome]
            expected = [r for r in own if r["covered_by"] is not None]
            if own:
                chart = self._chart(
                    f"Tome {tome}", f"Exigences du tome {tome} : état des tests de celles à qualifier, puis les "
                                    "qualifiées et les hors scope.",
                    result_parts(expected) + self._ended_parts(own))
                # Toujours dans le même ordre : les barres des tomes se comparent.
                chart["parts"].sort(key=lambda part: order.index(part["label"]))
                charts.append(chart)
        return charts

    def _platform_tome_charts(self, rows, fiches):
        """Une barre par plateforme et par tome (page Statistiques, onglet Couverture, une plateforme choisie) : les
        exigences du tome déléguées à la plateforme ; d'abord les qualifiées, puis celles à qualifier selon les tests des
        fiches de la plateforme, PASSED, PARTIALLY PASSED (un test demandé par le STDHL manque, les autres sont passés),
        FAILED, NOT RUN (couverte, aucun test exécuté), non couverte (aucune fiche de
        la plateforme ne la couvre encore) ; enfin les hors scope. Une liste plate, chaque barre avec sa plateforme
        (« platform ») : la page garde son rang pour lister les exigences d'une part.
        Exigence : NXV_STAT_REQ_011."""
        if not fiches:
            return []
        known = list(self.config.get("platforms"))
        platforms = known + sorted({p for r in rows for p in r["delegated_to"]} - set(known), key=by_name)
        tomes = list(self.config.get("tomes"))
        tomes += sorted({r["tome"] for r in rows} - set(tomes), key=by_name)
        order = (ENDED_QUALIFIED, PASSED, PARTIAL, FAILED, NOT_RUN, NOT_COVERED, ENDED_OUT)
        charts = []
        for platform in platforms:
            state = lambda r: (r.get("results_by") or {}).get(platform, NOT_COVERED)
            for tome in tomes:
                own = [r for r in rows if r["tome"] == tome and platform in r["delegated_to"]]
                if not own:
                    continue
                expected = [r for r in own if r["covered_by"] is not None]   # à qualifier
                chart = self._chart(
                    f"Tome {tome}", f"Exigences du tome {tome} déléguées à {platform} : état de leurs tests par les "
                                    f"fiches de {platform}, puis les qualifiées et les hors scope.",
                    [(label, [r for r in expected if state(r) == label])
                     for label in (PASSED, PARTIAL, FAILED, NOT_RUN, NOT_COVERED)] + self._ended_parts(own))
                # Toujours dans le même ordre : les barres des tomes se comparent.
                chart["parts"].sort(key=lambda part: order.index(part["label"]))
                charts.append({**chart, "platform": platform})
        return charts

    def _result_charts(self, rows, fiches):
        """Une barre par plateforme à laquelle des exigences à qualifier sont déléguées (page Statistiques, onglet
        Résultats) : l'état des tests de ces exigences par les fiches de la plateforme, PASSED, FAILED, puis NOT RUN
        (aucun test exécuté, ou pas encore couverte par une fiche de la plateforme). Toutes les plateformes y sont,
        même celles dont aucune fiche n'est encore chargée.
        Exigence : NXV_STAT_REQ_011."""
        if not fiches:
            return []
        expected, platforms = self._expected_platforms(rows)
        order = (PASSED, PARTIAL, FAILED, NOT_RUN)
        charts = []
        for platform in platforms:
            delegated = [r for r in expected if platform in r["delegated_to"]]
            if not delegated:
                continue
            state = lambda r: (r.get("results_by") or {}).get(platform, NOT_RUN)
            chart = self._chart(
                f"Plateforme {platform}", f"Exigences à qualifier déléguées à {platform} : état de leurs tests.",
                [(PASSED, [r for r in delegated if state(r) == PASSED]),
                 (PARTIAL, [r for r in delegated if state(r) == PARTIAL]),
                 (FAILED, [r for r in delegated if state(r) == FAILED]),
                 (NOT_RUN, [r for r in delegated if state(r) not in (PASSED, PARTIAL, FAILED)])])
            # Toujours dans l'ordre PASSED, PARTIALLY PASSED, FAILED, NOT RUN : les barres des plateformes se comparent.
            chart["parts"].sort(key=lambda part: order.index(part["label"]))
            # Sa plateforme : la liste d'une part montre le résultat des tests de cette plateforme.
            charts.append({**chart, "platform": platform})
        return charts

    def _charts(self, rows, fiches):
        """Exigences par plateforme, par IADT et par MOC (leur référence, dans les exigences), puis leur couverture.
        Une exigence a une valeur de chaque : elle compte dans une part. Ordre des parts : de la plus grande à la
        plus petite (voir _chart).
        Exigence : NXV_STAT_REQ_003."""

        def split(field, configured):
            """Parts par valeur d'un champ de la référence : les valeurs de la configuration, puis les autres
            rencontrées."""
            labels = configured + sorted({r[field] for r in rows if r[field]} - set(configured), key=by_name)
            return [(label, [r for r in rows if r[field] == label]) for label in labels]

        # Chaque camembert peut être masqué (interrupteurs de la page d'accueil, show_*_chart) : (réglage, camembert),
        # ceux masqués retirés à la fin.
        charts = []
        if rows:
            charts.append(("show_platform_chart", self._chart("Exis par plateforme", "Toutes les exigences, par plateforme de délégation "
                                      "(fichier d'exigences).", split("delegation", list(self.config.get("platforms"))),
                                      by_platform=True, names=self.config.get("platform_labels"))))
            # IADT : les exigences qualifiées et hors scope en parts à elles, comme les vues IADT des statistiques.
            to_qualify = [r for r in rows if r.get("validation") not in ENDED_PARTS]
            iadt_codes = list(self.config.get("iadt"))
            iadt_codes += sorted({r["iadt"] for r in to_qualify if r["iadt"]} - set(iadt_codes), key=by_name)
            charts.append(("show_iadt_chart", {**self._chart(
                "Exis par IADT", "Toutes les exigences : les qualifiées, celles à qualifier par IADT (fichier "
                "d'exigences), les hors scope.",
                [(code, [r for r in to_qualify if r["iadt"] == code]) for code in iadt_codes] + self._ended_parts(rows),
                colors="iadt", names=self.config.get("iadt")), "column": "reference"}))
            # Sans MOC utilisé, pas de camembert des MOC.
            if uses_moc(self.config):
                # Sa propre colonne, entre l'IADT et la couverture par les fiches.
                charts.append(("show_moc_chart", self._chart("Exis par MOC", "Toutes les exigences, par MOC (fichier d'exigences).",
                                          split("moc", list(self.config.get("mocs"))), colors="mocs",
                                          names=self.config.get("mocs"))))
        # Couverture par les fiches : couvertes (vert) ou non (rouge), les exigences qualifiées ou hors scope laissées
        # de côté. Une exigence est couverte par une fiche de la plateforme à laquelle elle est déléguée.
        tested = [r for r in rows if r["covered_by"] is not None]
        # Le camembert de couverture n'a de sens qu'une fois des fiches chargées et des exigences à tester.
        if fiches and tested:
            # Une part par plateforme (ses exigences couvertes par ses fiches, à sa couleur), puis NOT RUN.
            known = list(self.config.get("platforms"))
            covering = known + sorted({p for r in tested for p in r["covered_by"]} - set(known), key=by_name)
            charts.append(("show_coverage_chart", self._chart(
                "Couverture fiches",
                "Exigences à qualifier, par plateforme dont les fiches les couvrent (celle à laquelle elles sont "
                "déléguées ; une fiche d'une autre plateforme ne compte pas), ou NOT RUN : aucune fiche de leur "
                "plateforme ne les couvre encore.",
                [(p, [r for r in tested if p in r["covered_by"]]) for p in covering]
                + [(NOT_RUN, [r for r in tested if not r["covered_by"]])], by_platform=True, names=self.config.get("platform_labels"))))
        # Résultats des fiches : toutes les exigences à qualifier, de toutes les plateformes ; une exigence qu'aucune
        # fiche de sa plateforme ne couvre encore, ou dont aucun test n'est exécuté, est NOT RUN.
        if fiches and tested:
            charts.append(("show_results_chart", self._chart(
                "Résultats globaux",
                "Exigences à qualifier, toutes plateformes : PASSED si tous leurs tests sont passés, PARTIALLY PASSED "
                "s'il manque un test demandé par le STDHL et que les autres sont passés, FAILED si l'un a échoué, NOT "
                "RUN si aucun n'est exécuté ou si aucune fiche de leur plateforme ne les couvre.",
                result_parts(tested))))
            # Résultats de la plateforme de niveau système seule, comme la page Évolution et l'onglet Couverture des
            # statistiques : le résultat par ses fiches (results_by), et Non couverte quand aucune ne cite l'exigence.
            system = self.config.get("system_platform")
            own = [r for r in tested if system and fold(r.get("delegation") or "") == fold(system)]
            if own:
                state = lambda r: (r.get("results_by") or {}).get(system, NOT_COVERED)
                charts.append(("show_system_results_chart", self._chart(
                    f"Résultats {system}",
                    f"Exigences à qualifier de la plateforme de niveau système ({system}) : PASSED si tous leurs tests "
                    "sont passés, PARTIALLY PASSED s'il manque un test demandé par le STDHL et que les autres sont "
                    "passés, FAILED si l'un a échoué, NOT RUN si une fiche les cite sans test exécuté, Non couverte si "
                    "aucune fiche de la plateforme ne les cite.",
                    [(name, [r for r in own if state(r) == name]) for name in (PASSED, PARTIAL, FAILED, NOT_RUN,
                                                                               NOT_COVERED)])))
        return [chart for name, chart in charts if self.config.get(name)]

    # ------------------------------------------------------------------ #
    # Rapport Excel
    # ------------------------------------------------------------------ #

    def report(self, releases=()):
        """(nom de fichier, octets) du rapport complet : une ligne par exigence avec ses statuts et ses tests.
        ValueError quand il n'y a rien à rapporter.
        Exigences : NXV_EXPORT_REQ_001, NXV_EXPORT_REQ_003, NXV_EXPORT_REQ_007."""
        result = self.run(releases)
        if "rows" not in result:
            raise ValueError(result["message"] or "aucune exigence à vérifier")
        workbook = openpyxl.Workbook()
        if (active := workbook.active) is not None:   # la feuille vide du classeur neuf
            workbook.remove(active)

        labels = result["status_labels"]
        moc = uses_moc(self.config)   # sans MOC utilisé, pas de colonne MOC
        # Avec le plan d'acceptation dans le processus : le plan de chaque exigence et ses lignes (plan_exi).
        use_plan = STAGE_PLAN in result["names"]
        use_robot = STAGE_ROBOT in result["names"]   # avec l'étape Robot : les tests des fiches Robot
        in_plan = {}
        for t in self.plans.traces() if use_plan else []:
            in_plan.setdefault(t["requirement"], []).append(
                f"{t['name']} ({t['places']})" + (" — à recharger" if t["stale"] else ""))
        write_sheet(workbook, "Traçabilité", [
            ["Exigence", "Titre", "Tome", "Releases", "IADT", *(["MOC"] if moc else []), "Délégation",
             *result["names"], "Perdue à l'étape", "Résultat des tests", "Résultat par plateforme",
             *(["Plan d'acceptation (lignes)"] if use_plan else []),
             "Tests demandés (STDHL)", *(["Tests Robot", "Tests sans fiche Robot"] if use_robot else []),
             "Tests des fiches", "Tests manquants"],
            *([r["id"], r["title"], r["tome"], ", ".join(r["releases"]), r["iadt"], *([r["moc"]] if moc else []),
               r["delegation"], *(labels[s] for s in r["statuses"]), r["lost_at"],
               # Résultat des fiches (comme la page d'accueil) : FAILED dès qu'un test a échoué ; vide sans fiche.
               r.get("fiche_result") or "",
               ", ".join(f"{p} : {v}" for p, v in (r.get("results_by") or {}).items()),
               *(["; ".join(in_plan.get(r["id"], []))] if use_plan else []), ", ".join(r["tests_asked"]),
               *([", ".join(r["tests_coded"]), ", ".join(r["tests_uncoded"])] if use_robot else []),
               ", ".join(r["tests_found"]), ", ".join(r["tests_absent"])] for r in result["rows"])])
        # Cellules de statut colorées comme les badges de la page : vert OK, rouge manquant ou erreur, jaune document
        # non chargé ; le résultat des tests en vert (PASSED), vert clair (PARTIALLY PASSED) ou rouge (FAILED).
        first = 8 if moc else 7   # première colonne des statuts
        outcome = first + len(result["names"]) + 1   # colonne « Résultat des tests »
        for line, r in enumerate(result["rows"], 2):
            for k, status in enumerate(r["statuses"]):
                if status in REPORT_COLOURS:
                    workbook["Traçabilité"].cell(line, first + k).fill = PatternFill("solid", fgColor=REPORT_COLOURS[status])
            if r.get("fiche_result") in RESULT_COLOURS:
                workbook["Traçabilité"].cell(line, outcome).fill = PatternFill("solid",
                                                                              fgColor=RESULT_COLOURS[r["fiche_result"]])
        # Filtre automatique sur la ligne d'en-tête : les exigences FAILED se trouvent par la colonne « Résultat des
        # tests », celles perdues par « Perdue à l'étape ».
        workbook["Traçabilité"].auto_filter.ref = workbook["Traçabilité"].dimensions
        buffer = io.BytesIO()
        workbook.save(buffer)
        return f"NEXUS-V_rapport_{time.strftime('%Y-%m-%d')}.xlsx", buffer.getvalue()
