#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Une chaîne de traçabilité complète sur une base temporaire, pour les tests unitaires.

Les documents sont écrits dans la base par les classes du programme, sans fichier Word, Excel ou XML : un test de la
vérification ne dépend pas de la lecture des documents, testée à part. Ni le serveur ni le navigateur ne sont utilisés,
et la base de l'utilisateur n'est jamais ouverte.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from donnees.configuration import Configuration
from donnees.faits_db import FaitsTechniquesDatabase
from donnees.fiches_db import FichesDatabase
from metier.file_check import FileCheck
from donnees.file_database import FileDatabase
from donnees.justifs_db import JustificatifsDatabase
from donnees.nexus_db import NexusDatabase
from donnees.plans_db import PlansDatabase
from donnees.requirements_db import RequirementsDatabase
from donnees.robot_db import RobotDatabase
from donnees.stdhl_db import StdhlDatabase
from metier.verification import Verification

SYSTEM = "TOP"   # la plateforme de niveau système
OTHER_PLATFORMS = ("PLT1", "PLT2")


def planned_gap(lot, requirements, reason):
    """Marque d'un test qui échoue parce que le programme ne suit pas encore la spécification, écart prévu dans un lot.
    La marque est stricte (pytest.ini) : quand l'écart est corrigé, le test le signale et la marque est à retirer."""
    return pytest.mark.xfail(raises=AssertionError, reason=f"lot {lot}, {requirements} : {reason}")


# noinspection PyProtectedMember
class Chain:
    """Les classes de NEXUS-V sur une base temporaire, avec de quoi y mettre des exigences et des documents. Les
    exigences sont à ajouter avant les documents : réécrire un tome retire les lignes des documents qui le citent."""

    def __init__(self, folder):
        self.sql = NexusDatabase(folder / "base" / "nexus-v.db")
        self.config = Configuration(folder / "base" / "config.json", database=self.sql)
        self.config.update({"release": "A", "platforms": [SYSTEM, *OTHER_PLATFORMS], "system_platform": SYSTEM,
                            "process_plan": True, "process_stdhl": True, "process_robot": True})
        self.files = FileDatabase(folder, self.sql, self.config)
        self.requirements = RequirementsDatabase(self.sql)
        self.plans = PlansDatabase(self.sql)
        self.stdhl = StdhlDatabase(self.sql)
        self.robot = RobotDatabase(self.sql)
        self.fiches = FichesDatabase(self.sql)
        self.faits = FaitsTechniquesDatabase(self.sql)
        self.justifs = JustificatifsDatabase(self.sql)
        self.verification = Verification(self.config, self.requirements, self.plans, self.stdhl, self.fiches,
                                         self.robot, self.justifs)
        self.file_check = FileCheck(self.config, self.requirements, self.plans, self.stdhl, self.fiches, self.files,
                                    self.robot, self.justifs, self.faits)

    def close(self):
        """Ferme la base temporaire."""
        self.sql.close()

    def add_requirements(self, *numbers, tome="tome1", **fields):
        """Ajoute des exigences à un tome : à qualifier par Test sur la plateforme de niveau système, sauf `fields`.
        Les autres exigences du tome restent telles quelles, avec leurs corrections à la main ; une exigence de même ID
        est remplacée."""
        values = {"title": "Titre", "iadt": "T", "moc": "MOC4", "delegation": SYSTEM,
                  "validation": "to_qualify", **fields}
        with self.sql.transaction() as db:
            self.sql.ensure("tomes", [tome], db)
            tome_id = db.execute("SELECT id FROM list_tomes WHERE name = ?", (tome,)).fetchone()[0]
            for n in numbers:
                r = RequirementsDatabase._clean({"id": n, **values}, None)
                db.execute("DELETE FROM requirements WHERE tome_id = ? AND req_id = ?", (tome_id, n))
                db.execute("INSERT INTO requirements (req_id, tome_id, title, iadt_id, moc_id, delegation_id, "
                           "validation, is_key, is_special) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                           (r["id"], tome_id, r["title"], *RequirementsDatabase._reference_ids(db, r),
                            r["validation"], int(r["is_key"]), int(r["is_special"])))

    def add_justif(self, number, conform=True, reference="DOC-1", method="A", date="2026-12-01"):
        """Enregistre un justificatif d'une exigence, comme un import (la page ne permet pas d'en ajouter un à la
        main : NXV_JUSTIF_REQ_006)."""
        from donnees.justifs_db import JustificatifsDatabase
        row = {"reference": reference, "method": method, "conform": conform, "date": date}
        with self.sql.transaction() as db:
            requirement_id = db.execute("SELECT id FROM requirements WHERE req_id = ?", (number,)).fetchone()[0]
            return JustificatifsDatabase._put(db, requirement_id, row, None)

    @staticmethod
    def _add_file(db, source, name, tome=None, platform=None):
        """Enregistre un fichier importé (sans copie sur le disque) ; renvoie son numéro."""
        return db.execute(
            "INSERT INTO files (source, name, stored_name, tome_id, platform_id) VALUES (?, ?, ?, "
            "(SELECT id FROM list_tomes WHERE name = ?), (SELECT id FROM list_plateformes WHERE name = ?))",
            (source, name, name, tome, platform)).lastrowid

    def add_plan(self, *numbers, tome="tome1", stale=False):
        """Importe un plan d'acceptation qui cite ces exigences ; `stale` : les exigences du tome ont changé depuis."""
        with self.sql.transaction() as db:
            file_id = self._add_file(db, "plan", f"plan-{tome}.docx", tome)
            entries = [{"requirement": n, "places": [[1, k]]} for k, n in enumerate(numbers, 2)]
            self.plans._write(db, file_id, entries, tome)
        if stale:
            self.plans.mark_stale([tome])

    def add_stdhl(self, tests, name="stdhl.docx"):
        """Importe un STDHL : {test demandé: [exigences]}."""
        with self.sql.transaction() as db:
            rows = [{"fiche": test, "requirements": list(numbers)} for test, numbers in tests.items()]
            self.stdhl._write(db, self._add_file(db, "stdhl", name), {"rows": rows, "issues": []})

    def add_robot(self, test, *numbers):
        """Importe la fiche Robot d'un test, qui cite ces exigences."""
        with self.sql.transaction() as db:
            rows = [{"requirements": [n], "test_cases": "1"} for n in numbers]
            data = {"test": test, "rows": rows, "cases": [], "issues": []}
            self.robot._write(db, self._add_file(db, "robot", f"{test}.robot"), data, SYSTEM)

    def add_results(self, *cases, platform=SYSTEM, name="resultats.xml"):
        """Importe un fichier de résultats : (test, test case, [exigences], résultat)."""
        with self.sql.transaction() as db:
            self.fiches.store_tests(db, self._add_file(db, "xml", name, platform=platform), cases)

    def run(self):
        """Le résultat du contrôle de traçabilité."""
        return self.verification.run()

    def row(self, number):
        """La ligne d'une exigence dans le résultat du contrôle de traçabilité."""
        return next(r for r in self.run()["rows"] if r["id"] == number)

    def status(self, number, stage):
        """Le statut d'une exigence à une étape."""
        result = self.run()
        row = next(r for r in result["rows"] if r["id"] == number)
        return row["statuses"][result["names"].index(stage)]
