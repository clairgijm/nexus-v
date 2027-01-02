#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de file_database.py : la lecture d'un document Word, les copies des fichiers importés, leurs rapports,
leur suppression et leur fichier d'origine (MD5 et chemin).

Exigences : NXV_CONC_REQ_033, NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_072.
"""
import hashlib
import os

import pytest

from chain import OTHER_PLATFORMS, SYSTEM
from documents import Item, requirement_row, requirements_file, word
from donnees.file_database import FileDatabase, WordDocument

R1, R2 = "SSS_COM_REQ_1", "SSS_COM_REQ_2"


def copies(chain, slot):
    """Les noms des copies d'un type de fichier sur le disque."""
    folder = chain.files.folder(slot)
    return sorted(p.name for p in folder.iterdir()) if folder.is_dir() else []


# ---------------------------------------------------------------------------------------------------- document Word

def test_word_document_is_read_in_order():
    """Paragraphes et tableaux viennent dans l'ordre ; le texte d'un tableau ne compte pas comme paragraphe."""
    document = WordDocument(word("avant", [["a", "b"], ["c", "d"]], Item("élément")))
    assert list(document.blocks()) == [("p", None, "avant"), ("tbl", 1, [["a", "b"], ["c", "d"]]),
                                       ("p", None, "élément")]
    assert document.paragraphs() == [("", "avant", False), ("", "élément", True)]
    assert document.tables() == [(1, [["a", "b"], ["c", "d"]])]
    assert document.text().split("\n") == ["avant", "a", "b", "c", "d", "élément"]


def test_special_spaces_and_hyphens_are_replaced():
    """Les espaces et les tirets insécables de Word deviennent ordinaires, pour reconnaître les ID."""
    assert WordDocument.normalize("A\u00a0B\u2011C\u00ad") == "A B-C"


@pytest.mark.parametrize("content, message", [(b"", "fichier vide"), (b"pas un document", ".docx attendu")], ids=repr)
def test_an_unreadable_document_is_refused(content, message):
    """Un fichier vide est refusé en le disant ; un fichier qui n'est pas un .docx, en disant le format attendu.
    Exigences : NXV_IMPORT_REQ_058, NXV_IMPORT_REQ_059."""
    with pytest.raises(ValueError, match=message):
        WordDocument(content)


# ----------------------------------------------------------------------------------------------------------- copies

def test_a_loaded_file_is_copied_in_the_folder_of_its_type(chain):
    """La copie est dans le sous-dossier du type, identique au fichier, sous un numéro jamais repris.
    Exigence : NXV_IMPORT_REQ_007."""
    first = chain.files.add("plan", "plan.docx", b"contenu")
    assert copies(chain, "plan") == [first["stored_name"]]
    assert chain.files.content(first["id"]) == b"contenu"
    chain.files.remove(first["id"])
    assert chain.files.add("plan", "plan.docx", b"x")["id"] > first["id"]


@pytest.mark.parametrize("name, expected", [("C:\\dossier\\plan.docx", "plan.docx"), ("../../plan.docx", "plan.docx"),
                                            ('a<b>:"c".docx', "a_b___c_.docx"), ("..", "fichier")])
def test_the_name_of_a_copy_is_safe(name, expected):
    """Ni dossier ni caractère interdit par Windows dans le nom d'une copie."""
    assert FileDatabase.safe_name(name) == expected


def test_an_unknown_type_or_field_is_refused(chain):
    """Un type de fichier inconnu et un champ non modifiable sont refusés."""
    with pytest.raises(ValueError, match="type de fichier inconnu"):
        chain.files.add("autre", "f", b"")
    record = chain.files.add("plan", "f", b"")
    with pytest.raises(ValueError, match="non modifiables"):
        chain.files.set(record["id"], tome="tome1")
    assert chain.files.set(record["id"], name="g")["name"] == "g"
    assert chain.files.set(999, name="g") is None


def test_a_cancelled_import_leaves_no_copy(chain):
    """Une transaction annulée efface la copie qu'elle avait écrite.
    Exigence : NXV_IMPORT_REQ_062."""
    with pytest.raises(RuntimeError):
        with chain.sql.transaction():
            chain.files.add("plan", "plan.docx", b"x")
            assert len(copies(chain, "plan")) == 1
            raise RuntimeError("panne")
    assert copies(chain, "plan") == [] and chain.files.list() == []


def test_a_cancelled_removal_keeps_the_copy(chain):
    """Une suppression annulée garde le fichier, sa copie et son rapport.
    Exigence : NXV_IMPORT_REQ_060."""
    record = chain.files.add("plan", "plan.docx", b"x")
    chain.files.save_report(record["id"], "rapport")
    with pytest.raises(RuntimeError):
        with chain.sql.transaction():
            chain.files.remove(record["id"])
            raise RuntimeError("panne")
    assert chain.files.content(record["id"]) == b"x"
    assert chain.files.report(record["id"]) == "rapport"


def test_a_file_replaces_the_one_of_the_same_name(chain):
    """Même type et même nom : remplacé ; un plan du même nom dans un autre tome reste.
    Exigences : NXV_IMPORT_REQ_007, NXV_IMPORT_REQ_060."""
    old, other = chain.files.add("stdhl", "a.docx", b"1"), chain.files.add("stdhl", "b.docx", b"2")
    assert chain.files.remove_older(chain.files.add("stdhl", "a.docx", b"3")) == [old["id"]]
    assert chain.files.get(other["id"]) and len(copies(chain, "stdhl")) == 2
    chain.files.add("plan", "p.docx", b"1", tome="tome1")
    assert chain.files.remove_older(chain.files.add("plan", "p.docx", b"2", tome="tome2")) == []


def test_a_file_already_imported_is_known_by_its_type_and_name(chain):
    """Un fichier déjà importé est reconnu par son type et son nom, pour la vérification avant import.
    Exigences : NXV_IMPORT_REQ_007, NXV_CONC_REQ_014."""
    chain.files.add("stdhl", "a.docx", b"1")
    assert chain.files.is_imported("stdhl", "a.docx")
    assert not chain.files.is_imported("stdhl", "b.docx") and not chain.files.is_imported("plan", "a.docx")


# --------------------------------------------------------------------------------------------------------- rapports

def test_the_report_leaves_with_its_file(chain):
    """Le rapport d'import est gardé avec le fichier et supprimé avec lui.
    Exigences : NXV_IMPORT_REQ_009, NXV_IMPORT_REQ_010, NXV_IMPORT_REQ_053."""
    record = chain.files.add("plan", "plan.docx", b"x")
    assert record["report"] is False and chain.files.report(record["id"]) is None
    chain.files.save_report(record["id"], "<p>été</p>")
    assert chain.files.get(record["id"])["report"] is True
    assert chain.files.report(record["id"]) == "<p>été</p>"
    path = chain.files.report_path(record["id"])
    assert chain.files.remove(record["id"]) is True
    assert not path.exists() and copies(chain, "plan") == []
    assert chain.files.remove(record["id"]) is False


def test_only_the_last_rejection_of_a_type_is_kept(chain):
    """Un seul rapport de rejet par type, sans rien dans la base, effacé au prochain import accepté du type.
    Exigence : NXV_IMPORT_REQ_063."""
    chain.files.save_reject("plans", "premier")
    chain.files.save_reject("plans", "second")
    chain.files.save_reject("stdhl", "autre")
    assert chain.files.reject("plans") == "second" and chain.files.list() == []
    chain.files.remove_reject("plans")
    assert chain.files.reject("plans") is None and chain.files.reject("stdhl") == "autre"


def test_orphan_reports_are_pruned(chain):
    """Les rapports de fichiers disparus partent ; les derniers rejets partent quand il n'y a plus d'exigence.
    Exigence : NXV_IMPORT_REQ_010."""
    assert chain.files.prune_reports(["tome1"]) == 0
    record = chain.files.add("plan", "plan.docx", b"x")
    chain.files.save_report(record["id"], "gardé")
    chain.files.save_report(999, "orphelin")
    chain.files.save_reject("plans", "rejet")
    assert chain.files.prune_reports(["tome1"]) == 1
    assert chain.files.report(record["id"]) and chain.files.reject("plans")
    assert chain.files.prune_reports([]) == 1 and chain.files.reject("plans") is None


# ------------------------------------------------------------------------------------------------------ suppression

def test_the_files_of_a_tome_leave_together(chain):
    """Les fichiers d'exigences d'un tome forment un groupe (une base qui a connu le mode complément, supprimé dans la
    1.8.0, peut en garder plusieurs) ; un plan est seul.
    Exigence : NXV_IMPORT_REQ_053."""
    load = lambda name, number, tome: chain.requirements.import_file(
        chain.files, requirements_file(requirement_row(number)), name, tome, config=chain.config)["file_id"]
    first = load("a.xlsx", R1, "tome1")
    more = chain.files.add("requirements", "b.xlsx", b"x", tome="tome1")["id"]   # un ancien complément
    load("c.xlsx", "SSS_COM_REQ_3", "tome2")
    plan = chain.files.add("plan", "plan.docx", b"x", tome="tome1")["id"]
    assert chain.files.group(first) == chain.files.group(more) == [first, more]
    assert chain.files.group(plan) == [plan]


def test_removing_a_file_removes_what_came_from_it(chain):
    """Les exigences d'un fichier partent avec lui, et les lignes des documents qui les citent.
    Exigences : NXV_CONC_REQ_018, NXV_IMPORT_REQ_053."""
    content = requirements_file(requirement_row(R1))
    file_id = chain.requirements.import_file(chain.files, content, "a.xlsx", "tome1", config=chain.config)["file_id"]
    chain.add_stdhl({"SYS_COM_A_1": [R1]})
    chain.files.remove(file_id)
    assert chain.requirements.requirements() == []
    assert chain.stdhl.documents()[0]["rows"] == []


# ------------------------------------------------------------------------------------------------- exigences citées

def test_requirements_come_first(chain):
    """Un document qui cite des exigences est refusé tant qu'aucune n'est importée.
    Exigence : NXV_IMPORT_REQ_006."""
    with pytest.raises(ValueError, match="importer d'abord les Exigences"):
        FileDatabase.check_requirements(chain.requirements)
    chain.add_requirements(R1)
    FileDatabase.check_requirements(chain.requirements)


def test_unknown_numbers_are_named():
    """Le refus nomme chaque ID inconnu ; sans ID inconnu, pas de refus.
    Exigence : NXV_IMPORT_REQ_005."""
    assert FileDatabase.unknown_refusal([]) is None
    message = FileDatabase.unknown_refusal([R1, R2])
    assert R1 in message and R2 in message and "fichier non importé" in message


def test_unknown_numbers_are_tolerated_on_other_platforms_only(chain):
    """Un résultat d'une autre plateforme ignore les ID inconnus ; jamais celui de la plateforme de niveau système.
    Exigences : NXV_IMPORT_REQ_005, NXV_CONF_REQ_018."""
    assert FileDatabase.skip_unknown(chain.config, OTHER_PLATFORMS[0]) is True
    assert FileDatabase.skip_unknown(chain.config, SYSTEM.lower()) is False


# ---------------------------------------------------------------------------------------- fichier d'origine (MD5)

def imported_from(chain, folder, name, content):
    """Écrit un fichier d'origine dans `folder`, puis l'importe depuis son chemin. Renvoie (enregistrement, chemin)."""
    path = folder / name
    path.write_bytes(content)
    with chain.files.importing_from(path):
        record = chain.files.add("plan", name, content)
    return record, path


def test_the_md5_and_the_path_are_recorded_at_import(chain, tmp_path):
    """À l'import, le MD5 du fichier est enregistré avec le chemin complet de son fichier d'origine ; un fichier dont le
    chemin n'est pas connu est enregistré sans chemin.
    Exigence : NXV_IMPORT_REQ_070."""
    record, path = imported_from(chain, tmp_path, "plan.docx", b"contenu")
    assert record["md5"] == hashlib.md5(b"contenu").hexdigest()
    assert record["source_path"] == str(path) and record["source_state"] == "ok"
    other = chain.files.add("plan", "autre.docx", b"x")
    assert other["md5"] == hashlib.md5(b"x").hexdigest()
    assert other["source_path"] == "" and other["source_state"] == "nopath"
    assert chain.files.pending_source == ""   # le chemin ne vaut que pour l'import en cours


def test_every_imported_file_is_checked_at_its_path(chain, tmp_path):
    """Tous les fichiers importés sont contrôlés : MD5 recalculé à leur chemin, comparé à celui de l'import ; un fichier
    changé est « modifié depuis son import », un fichier absent « introuvable ».
    Exigence : NXV_IMPORT_REQ_072."""
    same, _ = imported_from(chain, tmp_path, "a.docx", b"a")
    changed, changed_path = imported_from(chain, tmp_path, "b.docx", b"b")
    gone, gone_path = imported_from(chain, tmp_path, "c.docx", b"c")
    changed_path.write_bytes(b"b modifie")
    gone_path.unlink()
    assert chain.files.check_sources() == {"modified": [changed["id"]], "missing": [gone["id"]]}
    assert {r["id"]: r["source_state"] for r in chain.files.list()} == {
        same["id"]: "ok", changed["id"]: "modified", gone["id"]: "missing"}
    # Réimporté depuis son chemin, le fichier modifié redevient à jour.
    changed_path.write_bytes(b"b modifie")
    record, _ = imported_from(chain, tmp_path, "b.docx", b"b modifie")
    assert record["source_state"] == "ok"


def test_the_date_of_the_file_is_not_a_criterion(chain, tmp_path):
    """Un fichier d'origine dont seule la date a changé reste à jour.
    Exigence : NXV_IMPORT_REQ_072."""
    record, path = imported_from(chain, tmp_path, "plan.docx", b"contenu")
    os.utime(path, (1_000_000_000, 1_000_000_000))
    assert chain.files.check_sources() == {"modified": [], "missing": []}
    assert chain.files.get(record["id"])["source_state"] == "ok"


def test_a_forgotten_path_is_no_longer_checked(chain, tmp_path):
    """Un fichier introuvable dont on oublie le chemin garde ses données, n'est plus contrôlé et passe « sans chemin ».
    Exigences : NXV_IMPORT_REQ_081, NXV_IMPORT_REQ_075."""
    record, path = imported_from(chain, tmp_path, "plan.docx", b"contenu")
    path.unlink()
    assert chain.files.check_sources()["missing"] == [record["id"]]
    assert chain.files.forget_source(record["id"])
    assert chain.files.get(record["id"])["source_state"] == "nopath"
    assert chain.files.check_sources() == {"modified": [], "missing": []}
    assert chain.files.content(record["id"]) == b"contenu"   # la copie et le fichier restent
    assert not chain.files.forget_source(9999)


def test_only_the_paths_of_imported_files_are_known(chain, tmp_path):
    """Seul le chemin du fichier d'origine d'un fichier importé est connu, pour le réimporter depuis son chemin.
    Exigence : NXV_IMPORT_REQ_080."""
    _, path = imported_from(chain, tmp_path, "plan.docx", b"contenu")
    assert chain.files.known_source(path)
    assert not chain.files.known_source(tmp_path / "autre.docx")
    assert not chain.files.known_source("")
