#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de releves_db.py : les relevés de la page Évolution.

Exigence : NXV_CONC_REQ_033.
"""
import time

import pytest

from chain import OTHER_PLATFORMS, SYSTEM
from donnees.releves_db import RelevesDatabase

R1, R2, R3, R4, R5 = (f"SSS_COM_REQ_{k}" for k in range(1, 6))
T1, T2 = "SYS_COM_A_1", "SYS_COM_A_2"
DAY = time.strptime("2026-12-20 09:30", "%Y-%m-%d %H:%M")
NEXT_DAY = time.strptime("2026-12-21 10:00", "%Y-%m-%d %H:%M")
EMPTY = {"stdhl": True, "robot": True, "fiches": 0, "tests": 0, "test_cases": 0, "tomes": []}


@pytest.fixture
def releves(chain):
    """Les relevés de la base temporaire."""
    return RelevesDatabase(chain.sql)


def measured(chain):
    """Les chiffres du jour pour la plateforme de niveau système."""
    return RelevesDatabase.measure(chain.run(), chain.fiches.documents(), chain.robot.documents(), SYSTEM,
                                   chain.config.get("tomes"))


def test_a_statement_counts_the_system_platform(chain):
    """Par tome : exigences, à qualifier, citées par STDHL et Robot, couvertes, résultat ; une autre plateforme ne
    compte pas.
    Exigence : NXV_EVOL_REQ_001."""
    chain.add_requirements(R1, R2, R3)
    chain.add_requirements(R4, validation="qualified")
    chain.add_requirements(R5, tome="tome2", delegation=OTHER_PLATFORMS[0])
    chain.add_stdhl({T1: [R1], T2: [R2]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas 1", [R1], "PASSED"), (T2, "cas 1", [R2], "FAILED"))
    chain.add_results((T1, "cas 1", [R5], "PASSED"), platform=OTHER_PLATFORMS[0], name="autre.xml")
    figures = measured(chain)
    tome, = figures["tomes"]
    assert (tome["tome"], tome["requirements"], tome["expected"]) == ("tome1", 4, 3)
    assert (tome["stdhl"], tome["robot"]) == (2, 1)
    assert (tome["passed"], tome["partial"], tome["failed"], tome["not_run"], tome["not_covered"]) == (1, 0, 1, 0, 1)
    assert (figures["fiches"], figures["tests"]) == (1, 1)


def test_robot_sheets_and_their_cases_are_counted():
    """Les tests et les test cases viennent des fiches Robot de la plateforme, un test une seule fois.
    Exigence : NXV_EVOL_REQ_001."""
    robots = [{"platform": SYSTEM, "test": T1, "cases": "2 test cases"},
              {"platform": SYSTEM, "test": T2, "cases": "1 test case"},
              {"platform": OTHER_PLATFORMS[0], "test": "X", "cases": "9 test cases"}]
    figures = RelevesDatabase.measure({}, [], robots, SYSTEM)
    assert (figures["tests"], figures["test_cases"]) == (2, 3)


def test_a_statement_is_dated_and_read_back(chain, releves):
    """Un relevé garde sa date, sa release, sa plateforme et ses tomes ; ils viennent du plus ancien au plus récent.
    Exigence : NXV_EVOL_REQ_001."""
    chain.add_requirements(R1)
    releves.save(EMPTY, SYSTEM, "A", NEXT_DAY)
    releves.save(measured(chain), SYSTEM, "A", DAY)
    first, second = releves.to_dict()["releves"]
    assert (first["date"], first["time"], first["release"], first["platform"]) == ("2026-12-20", "09:30", "A", SYSTEM)
    assert [(t["tome"], t["requirements"], t["not_covered"]) for t in first["tomes"]] == [("tome1", 1, 1)]
    assert second["date"] == "2026-12-21" and second["tomes"] == []


def test_a_second_statement_replaces_the_one_of_the_day(releves):
    """Un second relevé le même jour remplace le premier, tomes compris.
    Exigence : NXV_EVOL_REQ_002."""
    tome = {"tome": "tome1", "requirements": 1}
    assert releves.save({**EMPTY, "tomes": [tome]}, SYSTEM, when=DAY)[1] is False
    assert releves.save({**EMPTY, "tests": 5}, SYSTEM, when=DAY)[1] is True
    kept, = releves.to_dict()["releves"]
    assert kept["tests"] == 5 and kept["tomes"] == []


def test_a_statement_can_be_removed(releves):
    """Un relevé se supprime avec ses tomes ; un relevé inconnu est refusé.
    Exigence : NXV_EVOL_REQ_008."""
    releve_id, _ = releves.save({**EMPTY, "tomes": [{"tome": "tome1"}]}, SYSTEM, when=DAY)
    assert releves.delete(releve_id) == "2026-12-20"
    assert releves.to_dict() == {"releves": []}
    assert releves.sql.scalar("SELECT COUNT(*) FROM releves_tomes") == 0
    with pytest.raises(ValueError, match="introuvable"):
        releves.delete(releve_id)
