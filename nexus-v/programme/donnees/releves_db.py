#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Relevés des statistiques de NEXUS-V : l'état de la plateforme de niveau système à une date, pour suivre son évolution
dans le temps (page Évolution).

Un relevé est enregistré par le bouton « Enregistrer les statistiques » de la page d'accueil, d'après la vérification
de toute la base (Verification.run), les fiches Robot et les fichiers de résultats importés. Il y en a un par jour au
plus : un nouveau relevé du même jour remplace le précédent.

Les fiches Robot sont la référence de la couverture : les nombres de tests (une fiche Robot est un test) et de test
cases sont ceux des fiches Robot de la plateforme, les fichiers de résultats XML (les mêmes tests, exécutés) ne donnant
que les résultats PASSED, FAILED...

Tables (programme/donnees/nexus-v-schema.sql) : releves (date, heure, release, plateforme, STDHL et Robot retenus,
nombre de fichiers XML de fiches (gardé, non montré), de tests et de test cases des fiches Robot de la plateforme ; pour
un relevé enregistré avant, ceux des fichiers de résultats) et releves_tomes (une ligne par tome : exigences déléguées à
la plateforme, dont à qualifier, citées par un STDHL, couvertes par les fiches, puis le résultat de leurs tests par les
fiches de la plateforme, comme l'onglet Couverture des statistiques : PASSED, PARTIALLY PASSED, FAILED, NOT RUN, non
couverte ; en cascade).

Pour la page (to_dict), les relevés du plus ancien au plus récent :

    {"releves": [{"id", "date", "time", "release", "platform", "stdhl", "robot", "fiches", "tests", "test_cases",
                  "tomes": [{"tome", "requirements", "expected", "stdhl", "robot", "fiches",
                             "passed", "partial", "failed", "not_run", "not_covered"}]}]}
    (résultats à None pour un relevé enregistré avant qu'ils soient relevés)
"""
import re
import time
from typing import Any

from donnees.configuration import fold
from donnees.nexus_db import natural_key
from metier.verification import (FAILED, NOT_COVERED, NOT_RUN, OK, PARTIAL, PASSED, STAGE_FICHES, STAGE_ROBOT,
                                 STAGE_STDHL)

# Résultat des tests d'une exigence (Verification) -> colonne de releves_tomes.
RESULT_COLUMNS = {PASSED: "passed", PARTIAL: "partial", FAILED: "failed", NOT_RUN: "not_run", NOT_COVERED: "not_covered"}
COLUMNS = ("tome", "requirements", "expected", "stdhl", "robot", "fiches", *RESULT_COLUMNS.values())


class RelevesDatabase:
    """Les relevés des statistiques de la plateforme de niveau système, dans la base SQL.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql

    # ------------------------------------------------------------------ #
    # Lecture
    # ------------------------------------------------------------------ #

    def to_dict(self) -> dict[str, Any]:
        """Tous les relevés, du plus ancien au plus récent, chacun avec ses tomes."""
        tomes = {}
        for t in self.sql.query(f"SELECT releve_id, {', '.join(COLUMNS)} FROM releves_tomes ORDER BY id"):
            tomes.setdefault(t.pop("releve_id"), []).append(t)
        releves = self.sql.query("SELECT id, date, time, release, platform, stdhl, robot, fiches, tests, test_cases "
                                 "FROM releves ORDER BY date")
        for r in releves:
            r["stdhl"] = bool(r["stdhl"])
            r["robot"] = bool(r["robot"])
            r["tomes"] = tomes.get(r["id"], [])
        return {"releves": releves}

    # ------------------------------------------------------------------ #
    # Enregistrement
    # ------------------------------------------------------------------ #

    @staticmethod
    def measure(result, fiches, robots, platform, tomes_order=()):
        """Les chiffres d'un relevé d'après le résultat de Verification.run (`result`, toute la base), les fichiers de
        fiches (FichesDatabase.documents) et les fiches Robot (RobotDatabase.documents) : {stdhl, robot, fiches, tests,
        test_cases, tomes: [...]} pour la plateforme `platform`. Les tomes suivent `tomes_order` (le référentiel),
        puis les autres par nom ; un tome sans exigence déléguée à la plateforme n'a pas de ligne.
        Exigence : NXV_EVOL_REQ_001, NXV_STAT_REQ_009."""
        names = result.get("names") or []
        at = {name: k for k, name in enumerate(names)}
        by_tome = {}
        for r in result.get("rows") or []:
            if fold(r.get("delegation") or "") == fold(platform):
                by_tome.setdefault(r["tome"], []).append(r)
        order = [t for t in tomes_order if t in by_tome] + sorted((t for t in by_tome if t not in tomes_order),
                                                                  key=natural_key)
        ok_at = lambda req, stage: stage in at and req["statuses"][at[stage]] == OK
        tomes = []
        for tome in order:
            rows = by_tome[tome]
            # Attendues : à qualifier par Test ou Démonstration, comme les tuiles de l'accueil (NXV_STAT_REQ_009).
            expected = [r for r in rows if r["mandatory"]]
            # Résultat de chaque exigence par les fiches de la plateforme : non couverte sans fiche qui la couvre.
            results = [(r.get("results_by") or {}).get(platform, NOT_COVERED) for r in expected]
            tomes.append({"tome": tome, "requirements": len(rows), "expected": len(expected),
                          "stdhl": sum(1 for r in expected if ok_at(r, STAGE_STDHL)),
                          "robot": sum(1 for r in expected if ok_at(r, STAGE_ROBOT)),
                          "fiches": sum(1 for r in expected if ok_at(r, STAGE_FICHES)),
                          **{column: results.count(state) for state, column in RESULT_COLUMNS.items()}})
        # Fichiers XML de fiches de la plateforme (leur nombre est gardé, non montré).
        own = [x for x in fiches if fold(x.get("platform") or "") == fold(platform)]
        # Tests et test cases : ceux des fiches Robot de la plateforme, la référence de la couverture ; un test est
        # compté une fois par nom, avec les test cases de sa fiche (la dernière importée s'il y en a plusieurs) ; le
        # nombre de test cases d'une fiche est enregistré en texte (« 11 test cases »).
        cases = {}
        for x in robots:
            if fold(x.get("platform") or "") == fold(platform) and x.get("test"):
                number = re.match(r"\s*(\d+)", str(x.get("cases") or ""))
                cases[x["test"]] = int(number.group(1)) if number else 0
        return {"stdhl": STAGE_STDHL in at, "robot": STAGE_ROBOT in at, "fiches": len(own), "tests": len(cases),
                "test_cases": sum(cases.values()), "tomes": tomes}

    def save(self, figures, platform, release="", when=None):
        """Enregistre un relevé (chiffres de measure) à la date de `when` (time.struct_time, maintenant par défaut),
        en remplaçant celui du même jour. Renvoie (id du relevé, True si un relevé du jour a été remplacé).
        Exigences : NXV_EVOL_REQ_001, NXV_EVOL_REQ_002."""
        when = when or time.localtime()
        day, hour = time.strftime("%Y-%m-%d", when), time.strftime("%H:%M", when)
        with self.sql.transaction() as db:
            replaced = db.execute("DELETE FROM releves WHERE date = ?", (day,)).rowcount > 0   # ses tomes : en cascade
            cursor = db.execute("INSERT INTO releves (date, time, release, platform, stdhl, robot, fiches, tests, "
                                "test_cases) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                (day, hour, release or "", platform, int(bool(figures["stdhl"])),
                                 int(bool(figures.get("robot"))), figures["fiches"], figures["tests"],
                                 figures["test_cases"]))
            releve_id = cursor.lastrowid
            db.executemany(f"INSERT INTO releves_tomes (releve_id, {', '.join(COLUMNS)}) "
                           f"VALUES (?{', ?' * len(COLUMNS)})",
                           [(releve_id, *(t.get(c, 0) for c in COLUMNS)) for t in figures["tomes"]])
        return releve_id, replaced

    def delete(self, releve_id):
        """Supprime un relevé et ses tomes. Renvoie sa date ; ValueError s'il n'existe pas.
        Exigence : NXV_EVOL_REQ_008."""
        with self.sql.transaction() as db:
            row = db.execute("SELECT date FROM releves WHERE id = ?", (releve_id,)).fetchone()
            if row is None:
                raise ValueError(f"relevé introuvable : {releve_id}")
            db.execute("DELETE FROM releves WHERE id = ?", (releve_id,))
        return row[0]
