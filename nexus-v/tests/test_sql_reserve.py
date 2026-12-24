#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Le SQL est réservé aux classes d'accès aux données : ni les règles métier, ni le serveur, ni le lanceur n'en
écrivent. Contrôle du texte du code, d'après les couches de la mesure de couverture (couverture_code.LAYERS).
Exigence : NXV_CONC_REQ_014."""
import re

import pytest

from couverture_code import ROOT, layer_of

# Les appels à la base et les mots du SQL (en majuscules, comme dans tout le code de NEXUS-V).
SQL = re.compile(r"\.(?:execute|executemany|executescript|query|scalar)\(|\b(?:SELECT|INSERT INTO|DELETE FROM|PRAGMA)\b"
                 r"|\bUPDATE \w+ SET\b|\bCREATE (?:TABLE|INDEX|TRIGGER)\b")
OTHERS = sorted(p for p in [ROOT / "nexus-v.py", *(ROOT / "programme").rglob("*.py")]
                if "__pycache__" not in p.parts and "_avast_" not in p.parts
                and layer_of(p.relative_to(ROOT).as_posix())[0] != "data_access")


@pytest.mark.parametrize("path", OTHERS, ids=lambda p: p.name)
def test_only_the_data_access_writes_sql(path):
    """Aucun SQL hors des classes d'accès aux données. Exigence : NXV_CONC_REQ_014."""
    found = [f"ligne {n} : {line.strip()}" for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
             if SQL.search(line)]
    assert not found, "\n".join(found)


def test_the_control_sees_sql():
    """Le contrôle reconnaît les écritures du SQL. Exigence : NXV_CONC_REQ_014."""
    assert all(SQL.search(text) for text in ('sql.scalar("SELECT 1 FROM files")', "db.execute(x)",
                                             "UPDATE files SET name = ?", "DELETE FROM files"))
    assert not SQL.search("une sélection des fichiers ; mise à jour")
