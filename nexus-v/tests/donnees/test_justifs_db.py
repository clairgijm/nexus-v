#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de justifs_db.py et de la lecture des classeurs (classeur.py) : les justificatifs des exigences.

Exigence : NXV_CONC_REQ_033.
"""
import datetime

import pytest

from documents import justif_row, justifs_file, workbook
from donnees.justifs_db import JustificatifsDatabase, conclusion_of, date_of, method_of

R1, R2, R3 = (f"SSS_COM_REQ_{k}" for k in range(1, 4))


def load(chain, content, name="justificatifs.xlsx"):
    """Importe un fichier de justificatifs."""
    return chain.justifs.load_file(chain.files, chain.requirements, content, name, None, ["A"], chain.config)


def content_of(chain):
    """Les justificatifs de la base : [(exigence, référence, conforme)]."""
    return [(j["requirement"], j["reference"], j["conform"]) for j in chain.justifs.justifs()]


def values(requirement=R1, method="A", reference="DOC-1", conclusion="conforme", date="2026-12-01"):
    """Une saisie à la main."""
    return {"requirement": requirement, "method": method, "reference": reference, "conclusion": conclusion,
            "date": date}


@pytest.mark.parametrize("function, value, expected", [
    (method_of, "Analyse", "A"), (method_of, " inspection ", "I"), (method_of, "i", "I"), (method_of, "Test", None),
    (conclusion_of, "Conforme", True), (conclusion_of, "Non-conforme", False), (conclusion_of, "NON CONFORME", False),
    (conclusion_of, "oui", None),
    (date_of, datetime.datetime(2026, 12, 1), "2026-12-01"), (date_of, "1/12/2026", "2026-12-01"),
    (date_of, "2026-12-01", "2026-12-01"), (date_of, "31/02/2026", None), (date_of, "12/2026", None)])
def test_values_of_a_file(function, value, expected):
    """Méthode, conclusion et date se lisent sous leurs formes permises, et seulement elles.
    Exigence : NXV_JUSTIF_REQ_001."""
    assert function(value) == expected


def test_a_file_is_imported(chain):
    """Chaque ligne donne son exigence, sa méthode, sa référence, sa conclusion et sa date ; les colonnes sont trouvées
    dans n'importe quel ordre, une colonne en trop et une ligne vide sont ignorées.
    Exigences : NXV_JUSTIF_REQ_001, NXV_JUSTIF_REQ_002."""
    chain.add_requirements(R1, iadt="A")
    content = workbook(("Notes", [("rien",)]), ("Justificatifs", [
        ("Date", "Remarque", "Conclusion", "ID", "Référence", "Méthode"),
        ("01/12/2026", "x", "non conforme", R1, "DOC-1", "Analyse"), (None,) * 6]))
    result = load(chain, content)
    assert (result["rows"], result["ids"], result["replaced"]) == (1, 1, [])
    found = chain.justifs.justifs()[0]
    assert {k: found[k] for k in ("requirement", "method", "reference", "conform", "date", "file", "review")} == {
        "requirement": R1, "method": "A", "reference": "DOC-1", "conform": False, "date": "2026-12-01",
        "file": "justificatifs.xlsx", "review": []}


@pytest.mark.parametrize("row, message", [
    (justif_row(R1, reference=""), "Référence.*vide.*ligne 2"), (justif_row(R1, date=None), "Date.*vide"),
    (justif_row(R1, method="Test"), "Méthode.*Test"), (justif_row(R1, conclusion="oui"), "Conclusion.*oui"),
    (justif_row(R1, date="32/01/2026"), "Date.*32/01/2026"), (justif_row("SSS_COM_REQ_99"), "SSS_COM_REQ_99")])
def test_a_wrong_file_is_rejected(chain, row, message):
    """Une valeur vide ou non reconnue, ou une exigence inconnue, rejette le fichier : rien n'est enregistré.
    Exigences : NXV_JUSTIF_REQ_002, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_011."""
    chain.add_requirements(R1, iadt="A")
    with pytest.raises(ValueError, match=message):
        load(chain, justifs_file(row))
    assert chain.files.list() == [] and content_of(chain) == []


def test_other_reasons_of_a_rejection(chain):
    """Colonne absente, aucune ligne, deux feuilles possibles, même document deux fois, exigence supprimée à la main.
    Exigences : NXV_JUSTIF_REQ_002, NXV_EXIG_REQ_010."""
    with pytest.raises(ValueError, match="importer d'abord"):
        load(chain, justifs_file(justif_row(R1)))
    chain.add_requirements(R1, R2, iadt="A")
    chain.requirements.edit("tome1", "delete", R2)
    header = ("ID", "Méthode", "Référence", "Conclusion", "Date")
    for content, message in ((workbook(("F", [header[:4], (R1, "A", "D", "conforme")])), "manquante : « Date »"),
                             (justifs_file(), "aucune ligne"),
                             (workbook(*((n, [header, justif_row(R1)]) for n in ("A", "B"))), "n'en garder qu'une"),
                             (justifs_file(justif_row(R1, reference="Été"), justif_row(R1, reference="ETE")),
                              "lignes 2, 3"),
                             (justifs_file(justif_row(R2)), R2), (b"rien", "illisible")):
        with pytest.raises(ValueError, match=message):
            load(chain, content)
    assert chain.files.list() == []


def test_a_new_version_replaces_the_file(chain):
    """Un fichier de même nom remplace le précédent : un justificatif qui n'y est plus part, les autres changent.
    Exigence : NXV_IMPORT_REQ_007."""
    chain.add_requirements(R1, R2, iadt="A")
    load(chain, justifs_file(justif_row(R1), justif_row(R2)))
    assert len(load(chain, justifs_file(justif_row(R1, conclusion="non conforme")))["replaced"]) == 1
    assert content_of(chain) == [(R1, "DOC-1", False)] and len(chain.files.list()) == 1


def test_a_justification_is_corrected_by_hand(chain):
    """Un justificatif ne s'ajoute pas à la main ; un justificatif importé se modifie (exigence et référence comprises),
    reste attaché à son fichier, marqué « modifié », et sa suppression le garde barré.
    Exigences : NXV_JUSTIF_REQ_006, NXV_GEN_REQ_037, NXV_GEN_REQ_045."""
    chain.add_requirements(R1, R2, iadt="A")
    with pytest.raises(ValueError, match="ne s'ajoute pas à la main"):
        chain.justifs.edit("add", values=values())
    file_id = load(chain, justifs_file(justif_row(R1)))["file_id"]
    first = chain.justifs.justifs()[0]["id"]
    second = chain.justifs.edit("update", first, values(R2, "Inspection", "DOC-2", "non conforme", "02/12/2026"))
    found = chain.justifs.justifs()
    assert [(j["requirement"], j["method"], j["reference"], j["conform"], j["date"], j["file_id"]) for j in found] == \
        [(R2, "I", "DOC-2", False, "2026-12-02", file_id)]
    assert found[0]["manual"] == "modified"
    assert chain.justifs.edit("delete", second) == second
    assert chain.justifs.justifs()[0]["deleted"] and chain.justifs.by_requirement() == {}


def test_a_justification_from_a_file_is_kept_struck_out(chain):
    """Un justificatif venu d'un fichier et modifié est marqué « modifié » ; supprimé, il est gardé barré, laissé de
    côté par la vérification, ne peut pas être modifié, et se rétablit ; ses marques survivent au réimport du tome ;
    l'import suivant du fichier le remet tel que le fichier le donne.
    Exigences : NXV_JUSTIF_REQ_006, NXV_GEN_REQ_037, NXV_GEN_REQ_038, NXV_GEN_REQ_045."""
    fields = {"title": "Titre", "iadt": "A", "moc": "MOC2", "delegation": "TOP", "validation": "to_qualify"}
    chain.add_requirements(R1, iadt="A", moc="MOC2")
    load(chain, justifs_file(justif_row(R1)))
    first = chain.justifs.justifs()[0]["id"]
    second = chain.justifs.edit("update", first, values(conclusion="non conforme"))
    assert chain.justifs.justifs()[0]["manual"] == "modified"
    assert chain.justifs.edit("delete", second) == second
    assert chain.justifs.justifs()[0]["deleted"] and chain.justifs.by_requirement() == {}
    with pytest.raises(ValueError, match="rétablir"):
        chain.justifs.edit("update", second, values())
    chain.requirements.import_requirements("tome1", [{"id": R1, **fields}])
    found = chain.justifs.justifs()[0]
    assert (found["manual"], found["deleted"]) == ("modified", True)
    chain.justifs.edit("restore", found["id"])
    assert list(chain.justifs.by_requirement()) == [R1]
    chain.justifs.edit("delete", found["id"])
    load(chain, justifs_file(justif_row(R1)))
    assert [(j["conform"], j["manual"], j["deleted"]) for j in chain.justifs.justifs()] == [(True, None, False)]


@pytest.mark.parametrize("wrong, message", [
    ({"requirement": "X"}, "exigence inconnue"), ({"method": "T"}, "méthode"), ({"reference": " "}, "référence"),
    ({"conclusion": ""}, "conclusion"), ({"date": ""}, "date"), ({"reference": "doc-1"}, "a déjà un justificatif")])
def test_a_wrong_entry_is_refused(chain, wrong, message):
    """Une correction incomplète, ou qui fait un double, est refusée sans rien changer.
    Exigence : NXV_JUSTIF_REQ_006."""
    chain.add_requirements(R1, iadt="A")
    load(chain, justifs_file(justif_row(R1), justif_row(R1, reference="DOC-2")))
    second = [j["id"] for j in chain.justifs.justifs() if j["reference"] == "DOC-2"][0]
    with pytest.raises(ValueError, match=message):
        chain.justifs.edit("update", second, {**values(reference="DOC-2"), **wrong})
    with pytest.raises(ValueError, match="introuvable"):
        chain.justifs.edit("delete", 99)
    with pytest.raises(ValueError, match="action inconnue"):
        chain.justifs.edit("autre")
    assert len(chain.justifs.justifs()) == 2 and not any(j["manual"] for j in chain.justifs.justifs())


@pytest.mark.parametrize("change, field", [({"title": "Autre"}, "titre"), ({"iadt": "I", "moc": "MOC7"}, "IADT")])
def test_justifications_survive_a_new_import_of_the_tome(chain, change, field):
    """Le réimport du tome garde les justificatifs ; celui d'une exigence au titre ou à l'IADT changé est à revoir,
    jusqu'à ce qu'il soit enregistré de nouveau ; celui d'une exigence retirée est perdu.
    Exigence : NXV_JUSTIF_REQ_007."""
    fields = {"title": "Titre", "iadt": "A", "moc": "MOC2", "delegation": "TOP", "validation": "to_qualify"}
    chain.add_requirements(R1, R2, R3, iadt="A", moc="MOC2")
    for number in (R1, R2, R3):
        chain.add_justif(number)
    chain.requirements.import_requirements("tome1", [{"id": R1, **fields}, {"id": R2, **fields, **change}])
    found = {j["requirement"]: j for j in chain.justifs.justifs()}
    assert sorted(found) == [R1, R2]
    assert found[R1]["review"] == [] and [c["field"] for c in found[R2]["review"]] == [field]
    assert chain.justifs.by_requirement()[R2][0]["review"]
    chain.justifs.edit("update", found[R2]["id"], values(R2))
    assert not any(j["review"] for j in chain.justifs.justifs())


def remove(chain, file_id):
    """Supprime un fichier comme le serveur : ce qu'il emporte et qu'un autre fichier donne est relu."""
    lost = chain.justifs.owned(file_id)
    chain.files.remove(file_id)
    return chain.justifs.restore(chain.files, chain.config, lost)


def test_removing_a_file_removes_its_justifications(chain):
    """Les justificatifs d'un fichier partent avec lui, même modifiés à la main depuis.
    Exigence : NXV_IMPORT_REQ_053."""
    chain.add_requirements(R1, R2, iadt="A")
    file_id = load(chain, justifs_file(justif_row(R1)))["file_id"]
    chain.justifs.edit("update", chain.justifs.justifs()[0]["id"], values(reference="DOC-9"))
    assert remove(chain, file_id) == 0
    assert content_of(chain) == []


def test_a_justification_given_by_two_files_stays(chain):
    """Donné par deux fichiers, un justificatif suit le dernier importé, et reste quand ce fichier est supprimé.
    Exigence : NXV_CONC_REQ_019."""
    chain.add_requirements(R1, R2, iadt="A")
    load(chain, justifs_file(justif_row(R1), justif_row(R2)), "a.xlsx")
    last = load(chain, justifs_file(justif_row(R1, conclusion="non conforme")), "b.xlsx")["file_id"]
    assert content_of(chain) == [(R1, "DOC-1", False), (R2, "DOC-1", True)]
    assert remove(chain, last) == 1
    assert content_of(chain) == [(R1, "DOC-1", True), (R2, "DOC-1", True)]


def test_a_requirement_back_in_the_base_gets_its_justifications(chain):
    """Une exigence qui revient dans la base retrouve les justificatifs des fichiers importés.
    Exigence : NXV_CONC_REQ_019."""
    chain.add_requirements(R1, iadt="A")
    chain.add_requirements(R2, tome="tome2", iadt="A")
    load(chain, justifs_file(justif_row(R1), justif_row(R2)))
    chain.requirements.remove_tome("tome2")
    assert content_of(chain) == [(R1, "DOC-1", True)]
    chain.add_requirements(R2, tome="tome2", iadt="A")
    assert chain.justifs.restore(chain.files, chain.config, requirements=[R2]) == 1
    assert chain.justifs.restore(chain.files, chain.config) == 0
    assert len(content_of(chain)) == 2


def test_headers_are_configurable(chain):
    """Les en-têtes attendus viennent de la configuration, l'exemple de la page donne les valeurs par défaut.
    Exigence : NXV_CONF_REQ_011."""
    headers = chain.config.get("headers_justifs")
    assert JustificatifsDatabase.read(justifs_file(justif_row(R1)))["errors"] == []
    chain.config.update({"headers_justifs": {("Exigence" if f == "requirement" else t): f for t, f in headers.items()}})
    with pytest.raises(ValueError, match="« Exigence »"):
        JustificatifsDatabase.read(justifs_file(justif_row(R1)), chain.config)
    assert chain.justifs.to_dict() == {"justifs": [], "methods": {"A": "Analyse", "I": "Inspection"}}
