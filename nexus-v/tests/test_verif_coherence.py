#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de verif_coherence.py : la vérification en ligne de commande donne le même résultat que la page.

Exigence : NXV_CONC_REQ_033.
"""
import sys

import pytest

import verif_coherence
from chain import SYSTEM
from documents import (plan_file, plan_row, requirement_row, requirements_file, results_file, robot_file,
                       stdhl_file)


def launch(monkeypatch, *options):
    """Lance la commande avec ces options ; renvoie son code de sortie."""
    monkeypatch.setattr(sys, "argv", ["verif_coherence.py", *map(str, options)])
    with pytest.raises(SystemExit) as end:
        verif_coherence.main()
    return end.value.code


@pytest.mark.parametrize("cited, code", [(("EXI_1", "EXI_2"), 0), (("EXI_1",), 1)])
def test_base_avec_fiches_robot(chain, tmp_path, monkeypatch, capsys, cited, code):
    """Les fiches Robot de la base comptent : même verdict que la page, et une exigence qu'elles oublient est perdue.
    Exigences : NXV_TRACE_REQ_007, NXV_TRACE_REQ_016."""
    numbers = ("EXI_1", "EXI_2")
    chain.add_requirements(*numbers)
    chain.add_plan(*numbers)
    chain.add_stdhl({"TEST_1": numbers})
    chain.add_robot("TEST_1", *cited)
    chain.add_results(("TEST_1", "1", list(numbers), "PASSED"))
    assert launch(monkeypatch, "--base", tmp_path / "base") == code
    shown = capsys.readouterr().out
    assert chain.run()["verdict"]["text"] in shown
    assert f"Robot : {len(cited)}/2 présentes et correctes" in shown


@pytest.mark.parametrize("with_robot", [True, False])
def test_fichiers_avec_fiches_robot(chain, tmp_path, monkeypatch, capsys, with_robot):
    """--robot donne les fiches Robot à vérifier avec les autres fichiers ; sans elles, l'étape reste à importer. La
    base n'est pas modifiée.
    Exigence : NXV_TRACE_REQ_007."""
    number = "SSS_FCT1_REQ_001"
    contents = {"exigences.xlsx": requirements_file(requirement_row(number, delegation=SYSTEM)),
                "resultats.xml": results_file(("TEST_1", "1", [number], ["PASSED"])),
                "plan.docx": plan_file(plan_row(number, delegation=SYSTEM)),
                "stdhl.docx": stdhl_file({"TEST_1": [number]}), "TEST_1.robot": robot_file({"Cas 1": number})}
    paths = {name: tmp_path / name for name in contents}
    for name, content in contents.items():
        paths[name].write_bytes(content)
    options = [paths["exigences.xlsx"], paths["resultats.xml"], "--plan", paths["plan.docx"], "--stdhl",
               paths["stdhl.docx"], "--base", tmp_path / "base"]
    code = launch(monkeypatch, *options, *(["--robot", paths["TEST_1.robot"]] if with_robot else []))
    shown = capsys.readouterr().out
    assert ("Robot : 1/1 présentes et correctes" if with_robot else "Robot : à importer") in shown
    assert code == (0 if with_robot else 1), shown
    assert not chain.files.list()
