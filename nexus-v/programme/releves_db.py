#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Relevés des statistiques de NEXUS-V : l'état de la plateforme de niveau système à une date, pour suivre son évolution
dans le temps (page Évolution).

Un relevé est enregistré par le bouton « Enregistrer les statistiques » de la page d'accueil, d'après la vérification
de toute la base (Verification.run) et les fiches d'essai chargées. Il y en a un par jour au plus : un nouveau relevé
du même jour remplace le précédent.

Tables (programme/nexus-v-schema.sql) : releves (date, heure, release, plateforme, STDHL retenu, nombre de fichiers XML de fiches
(gardé, non montré), de fiches d'essai — une fiche est un test — et de test cases de la plateforme) et releves_tomes (une ligne par tome : exigences déléguées à la plateforme,
dont à qualifier, citées par un STDHL, couvertes par les fiches, puis le résultat de leurs tests par les fiches de la
plateforme, comme l'onglet Couverture des statistiques : PASSED, PARTIALLY PASSED, FAILED, NOT RUN, non couverte ;
en cascade).

Pour la page (to_dict), les relevés du plus ancien au plus récent :

    {"releves": [{"id", "date", "time", "release", "platform", "stdhl", "robot", "fiches", "tests", "test_cases",
                  "tomes": [{"tome", "requirements", "expected", "stdhl", "robot", "fiches",
                             "passed", "partial", "failed", "not_run", "not_covered"}]}]}
    (résultats à None pour un relevé enregistré avant qu'ils soient relevés)
"""
import time
from typing import Any

from configuration import fold
from verification import FAILED, NOT_COVERED, NOT_RUN, OK, PARTIAL, PASSED, STAGE_FICHES, STAGE_ROBOT, STAGE_STDHL

# Validations des exigences qui ne sont attendues ni dans les STDHL ni dans les fiches.
ENDED = ("qualified", "out_of_scope")
# Résultat des tests d'une exigence (Verification) -> colonne de releves_tomes.
RESULT_COLUMNS = {PASSED: "passed", PARTIAL: "partial", FAILED: "failed", NOT_RUN: "not_run", NOT_COVERED: "not_covered"}
COLUMNS = ("tome", "requirements", "expected", "stdhl", "robot", "fiches", *RESULT_COLUMNS.values())


class RelevesDatabase:
    """Les relevés des statistiques de la plateforme de niveau système, dans la base SQL."""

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
    def measure(result, fiches, platform, tomes_order=()):
        """Les chiffres d'un relevé d'après le résultat de Verification.run (`result`, toute la base) et les fichiers de
        fiches (FichesDatabase.documents) : {stdhl, fiches, tests, test_cases, tomes: [...]} pour la plateforme
        `platform`. Les tomes suivent `tomes_order` (le référentiel), puis les autres par nom ; un tome sans exigence
        déléguée à la plateforme n'a pas de ligne."""
        names = result.get("names") or []
        at = {name: k for k, name in enumerate(names)}
        by_tome = {}
        for r in result.get("rows") or []:
            if fold(r.get("delegation") or "") == fold(platform):
                by_tome.setdefault(r["tome"], []).append(r)
        order = [t for t in tomes_order if t in by_tome] + sorted(t for t in by_tome if t not in tomes_order)
        ok_at = lambda req, stage: stage in at and req["statuses"][at[stage]] == OK
        tomes = []
        for tome in order:
            rows = by_tome[tome]
            expected = [r for r in rows if r.get("validation") not in ENDED]
            # Résultat de chaque exigence par les fiches de la plateforme : non couverte sans fiche qui la couvre.
            results = [(r.get("results_by") or {}).get(platform, NOT_COVERED) for r in expected]
            tomes.append({"tome": tome, "requirements": len(rows), "expected": len(expected),
                          "stdhl": sum(1 for r in expected if ok_at(r, STAGE_STDHL)),
                          "robot": sum(1 for r in expected if ok_at(r, STAGE_ROBOT)),
                          "fiches": sum(1 for r in expected if ok_at(r, STAGE_FICHES)),
                          **{column: results.count(state) for state, column in RESULT_COLUMNS.items()}})
        # Fichiers de fiches de la plateforme ; un test est compté une fois par nom, un test case une fois par test.
        own = [x for x in fiches if fold(x.get("platform") or "") == fold(platform)]
        tests = {c["test"] for x in own for c in x["rows"]}
        cases = {(c["test"], c["test_case"]) for x in own for c in x["rows"] if c["test_case"]}
        return {"stdhl": STAGE_STDHL in at, "robot": STAGE_ROBOT in at, "fiches": len(own), "tests": len(tests), "test_cases": len(cases),
                "tomes": tomes}

    def save(self, figures, platform, release="", when=None):
        """Enregistre un relevé (chiffres de measure) à la date de `when` (time.struct_time, maintenant par défaut),
        en remplaçant celui du même jour. Renvoie (id du relevé, True si un relevé du jour a été remplacé)."""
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
        """Supprime un relevé et ses tomes. Renvoie sa date ; ValueError s'il n'existe pas."""
        with self.sql.transaction() as db:
            row = db.execute("SELECT date FROM releves WHERE id = ?", (releve_id,)).fetchone()
            if row is None:
                raise ValueError(f"relevé introuvable : {releve_id}")
            db.execute("DELETE FROM releves WHERE id = ?", (releve_id,))
        return row[0]
