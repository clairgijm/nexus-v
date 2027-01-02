#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de file_check.py pour les justificatifs et les faits techniques : la vérification avant import.

Exigence : NXV_CONC_REQ_033.
"""
import pytest

from documents import (fait_row, faits_file, justif_row, justifs_file, requirement_row, requirements_file, workbook)
from reports import BETWEEN, Report

BLOCKING, SETTLE, CHECK, INFO = "Bloquant", "À régler", "À vérifier", "Information"
R1, R2, R3 = (f"SSS_COM_REQ_{k}" for k in range(1, 4))


def check(chain, kind, *files):
    """Le rapport de la vérification avant import de fichiers (nom, octets), lu."""
    return Report(getattr(chain.file_check, f"check_{kind}")(list(files)))


def texts(report, severity, name="f.xlsx"):
    """Les problèmes d'une sévérité d'un fichier, en un texte."""
    return "\n".join(text for found, text, _ in report.problems(name) if found == severity)


def justif(chain, number, reference="DOC-1"):
    """Enregistre un justificatif conforme."""
    return chain.add_justif(number, reference=reference)


def test_a_good_file_of_justifications(chain):
    """Un fichier sans problème est importable, et la couverture après import en tient compte ; rien n'est enregistré.
    Exigences : NXV_JUSTIF_REQ_002, NXV_VERIF_REQ_001, NXV_VERIF_REQ_005."""
    chain.add_requirements(R1, iadt="A")
    chain.run()   # les couleurs des tomes sont tirées une fois pour toutes
    before = chain.sql.dump()
    report = check(chain, "justifs", ("f.xlsx", justifs_file(justif_row(R1))))
    assert report.verdicts() == [("f.xlsx", ["Importable"])] and report.problems("f.xlsx") == []
    assert (report.coverage(1)["Résultats"], report.coverage()["Résultats"]) == ("0 / 0 (0 %)", "1 / 1 (100 %)")
    assert chain.sql.dump() == before


def test_the_check_and_the_import_reject_the_same_files(chain):
    """Ce qui rejette le fichier à l'import est Bloquant dans la vérification, avec ses lignes.
    Exigences : NXV_VERIF_REQ_001, NXV_IMPORT_REQ_005."""
    chain.add_requirements(R1, iadt="A")
    report = check(chain, "justifs", ("f.xlsx", justifs_file(justif_row(R1, date="x"), justif_row("SSS_COM_REQ_9"))),
                   ("g.xlsx", workbook(("F", [("ID",), (R1,)]))))
    assert [severity for severity, _, _ in report.problems("f.xlsx")] == [BLOCKING, BLOCKING]
    assert "<td>ligne 2</td>" in report.part("f.xlsx") and "<td>ligne 3</td>" in report.part("f.xlsx")
    assert "colonnes manquantes" in texts(report, BLOCKING, "g.xlsx")
    report = check(chain, "faits", ("f.xlsx", faits_file(fait_row("FT-1"), fait_row("ft-1"), fait_row("", "T", R3))))
    assert [severity for severity, _, _ in report.problems("f.xlsx")].count(BLOCKING) == 3


def test_nothing_can_be_checked_without_requirements(chain):
    """Sans aucune exigence dans la base, le fichier serait rejeté.
    Exigence : NXV_IMPORT_REQ_006."""
    assert "aucune exigence" in texts(check(chain, "faits", ("f.xlsx", faits_file(fait_row("FT-1")))), BLOCKING)


def test_what_to_look_at_in_justifications(chain):
    """À vérifier : exigence par Test, méthode différente, justificatif remplacé ; information : exigence qualifiée, non
    conforme.
    Exigences : NXV_JUSTIF_REQ_002, NXV_VERIF_REQ_006."""
    chain.add_requirements(R1, iadt="T")
    chain.add_requirements(R2, iadt="I")
    chain.add_requirements(R3, iadt="A", validation="qualified")
    justif(chain, R3)
    report = check(chain, "justifs", ("f.xlsx", justifs_file(justif_row(R1), justif_row(R2),
                                                             justif_row(R3, conclusion="non conforme"))))
    found = texts(report, CHECK)
    assert "par Test ou Démonstration" in found and "n'a pas la méthode" in found and "saisi à la main" in found
    assert "qualifiée" in texts(report, INFO) and "non conforme" in texts(report, INFO)


def test_the_same_file_twice_and_a_new_version(chain):
    """Le même fichier choisi deux fois est à régler ; un fichier de même nom déjà importé sera remplacé.
    Exigences : NXV_VERIF_REQ_005, NXV_IMPORT_REQ_007."""
    chain.add_requirements(R1, iadt="A")
    content = justifs_file(justif_row(R1))
    chain.justifs.load_file(chain.files, chain.requirements, content, "f.xlsx", None, ["A"], chain.config)
    report = check(chain, "justifs", ("f.xlsx", content), ("f.xlsx", content))
    assert [severity for severity, _, _ in report.problems(BETWEEN)] == [SETTLE]
    assert "sera remplacé" in texts(report, INFO)


def test_a_file_of_facts(chain):
    """Nouveaux faits, description ou sévérité modifiées, fait sans exigence, exigences qui passent hors scope.
    Exigences : NXV_FT_REQ_001, NXV_FT_REQ_006, NXV_FT_REQ_009."""
    chain.add_requirements(R1, R2)
    chain.faits.edit("add", number="FT-1", description="Ancien", severity="majeur")
    content = faits_file(fait_row("ft-1", "Nouveau", R1, "Bloquant"), fait_row("FT-2"))
    report = check(chain, "faits", ("f.xlsx", content))
    found = texts(report, CHECK)
    assert "description modifiée : FT-1 (« Ancien » → « Nouveau »)" in found and "(Majeur → Bloquant)" in found
    information = texts(report, INFO)
    assert "sans exigence : FT-2" in information and "1 exigence à qualifier, hors scope" in information
    assert chain.requirements.requirements()[0]["facts"] == 0


def test_the_corrections_a_file_of_facts_replaces_are_to_check(chain):
    """Les corrections faites à la main que le classeur remplace (fait modifié, supprimé ou ajouté qu'il contient) sont
    à vérifier.
    Exigence : NXV_GEN_REQ_046."""
    chain.add_requirements(R1)
    content = faits_file(fait_row("FT-1", "Un"), fait_row("FT-2", "Deux"))
    chain.faits.load_file(chain.files, chain.requirements, content, "a.xlsx", None, ["A"], chain.config)
    facts = {f["number"]: f["id"] for f in chain.faits.to_dict()["faits"]}
    chain.faits.edit("update", facts["FT-1"], "FT-1", "Corrigé", "Majeur")
    chain.faits.edit("delete", facts["FT-2"])
    chain.faits.edit("add", number="FT-3", description="Saisi", severity="Mineur")
    report = check(chain, "faits", ("f.xlsx", faits_file(fait_row("FT-1", "Un"), fait_row("FT-2", "Deux"),
                                                          fait_row("FT-3", "Trois"))))
    assert "3 corrections faites à la main, remplacées par le classeur : FT-1 (modifié), FT-2 (supprimé), " \
           "FT-3 (ajouté)" in texts(report, CHECK)


def test_a_file_of_facts_replaces_the_list(chain):
    """Le classeur remplace la liste : les faits importés absents sont supprimés, ceux saisis à la main sont à régler,
    une exigence qui n'a plus de fait redevient à qualifier ; un classeur rejeté ne compte pas.
    Exigence : NXV_FT_REQ_008."""
    chain.add_requirements(R1, R2)
    content = faits_file(fait_row("FT-1", "Un", R1), fait_row("FT-2", "Deux", R2))
    chain.faits.load_file(chain.files, chain.requirements, content, "a.xlsx", None, ["A"], chain.config)
    chain.faits.assign(R2, [chain.faits.edit("add", number="FT-9", description="À la main", severity="mineur")]
                       + chain.faits.to_dict()["by_requirement"][R2])
    report = check(chain, "faits", ("f.xlsx", faits_file(fait_row("FT-1", "Un"))))
    information = texts(report, INFO)
    assert "absent du classeur, supprimé à l'import avec ses associations : FT-2" in information
    assert "remplace la liste des faits techniques importée de a.xlsx" in information
    assert "hors scope par fait technique, de nouveau à qualifier après l'import (plus aucun fait technique) : " \
           f"{R1}" in information
    assert "ajouté à la main et absent du classeur : FT-9" in texts(report, SETTLE)
    assert "description modifiée" not in texts(report, CHECK)
    rejected = check(chain, "faits", ("f.xlsx", faits_file(fait_row("FT-1", severity="Grave"))))
    assert "« Grave »" in texts(rejected, BLOCKING) and "supprimé à l'import" in texts(rejected, INFO)
    assert "de nouveau à qualifier" not in texts(rejected, INFO)


def test_what_the_import_of_a_tome_does_to_its_links(chain):
    """Le rapport d'un fichier d'exigences annonce les justificatifs à revoir ou perdus et les faits techniques sans
    plus aucune exigence.
    Exigences : NXV_JUSTIF_REQ_007, NXV_EXIG_REQ_008."""
    chain.add_requirements(R1, R2, iadt="A", moc="MOC2")
    for number in (R1, R2):
        justif(chain, number)
    chain.faits.assign(R2, [chain.faits.edit("add", number="FT-1", description="Panne", severity="majeur")])
    content = requirements_file(requirement_row(R1, "Autre titre", iadt="A", moc="MOC2"))
    result = chain.file_check.check_requirements([("f.xlsx", content, "", "tome1")])
    html = result["html"]
    assert "seront à revoir" in html and "seront perdus" in html and "1 fait technique sans plus aucune" in html
    run = chain.file_check._requirements_run([("f.xlsx", content, "", "tome1")])
    found = " ".join(p["text"] for p in run["results"][0]["problems"])
    assert "FT-1" in found and "perdus" in found
