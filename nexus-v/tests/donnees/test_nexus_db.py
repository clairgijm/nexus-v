#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests unitaires de nexus_db.py : la base, ses transactions, ses référentiels et l'accès direct aux tables.

Exigence : NXV_CONC_REQ_033.
"""
import sqlite3

import pytest

from chain import SYSTEM
from metier.couleurs import DEFAULT_PALETTES
from donnees.nexus_db import SCHEMA_VERSION, NexusDatabase, version_key

R1, R2 = "SSS_COM_REQ_1", "SSS_COM_REQ_2"
T1, T2 = "SYS_COM_A_1", "SYS_COM_A_2"


def insert_file(db, source="plan"):
    """Ajoute une ligne de fichier."""
    return db.execute("INSERT INTO files (source, name, stored_name) VALUES (?, 'f', 'f')", (source,)).lastrowid


# ------------------------------------------------------------------------------------------------- version de la base

def test_a_new_base_carries_the_version_of_the_program(chain):
    """Une base neuve porte la version du programme.
    Exigence : NXV_CONC_REQ_023."""
    assert chain.sql.meta("schema_version") == SCHEMA_VERSION


def test_the_schema_of_a_base_1_8(chain):
    """Une base neuve est en version 1.8 : les faits techniques et les justificatifs ont une marque « modifié à la
    main » (vide) et une marque « supprimé » (non) ; une ligne STDHL a une marque « modifiée à la main » (non) ; un
    relevé a les nombres de faits techniques bloquants, majeurs et mineurs, vides par défaut.
    Exigences : NXV_CONC_REQ_023, NXV_GEN_REQ_038, NXV_EVOL_REQ_009."""
    assert SCHEMA_VERSION == "1.8" == chain.sql.meta("schema_version")
    db = chain.sql.db
    with db:
        tome = db.execute("INSERT INTO list_tomes (name) VALUES ('T1')").lastrowid
        req = db.execute("INSERT INTO requirements (req_id, tome_id) VALUES (?, ?)", (R1, tome)).lastrowid
        fait = db.execute("INSERT INTO faits_techniques (number, description, severity) "
                          "VALUES ('FT-1', 'panne', 'majeur')").lastrowid
        justif = db.execute("INSERT INTO justificatifs (requirement_id, method, reference, conform, date) "
                            "VALUES (?, 'A', 'DOC-1', 1, '2027-01-01')", (req,)).lastrowid
        test = db.execute("INSERT INTO fe_tests (name) VALUES (?)", (T1,)).lastrowid
        line = db.execute("INSERT INTO stdhl_exi (file_id, requirement_id, test_id) VALUES (?, ?, ?)",
                          (insert_file(db, "stdhl"), req, test)).lastrowid
        releve = db.execute("INSERT INTO releves (date, platform) VALUES ('2027-01-01', ?)", (SYSTEM,)).lastrowid
    assert tuple(db.execute("SELECT manual, deleted FROM faits_techniques WHERE id = ?", (fait,)).fetchone()) \
        == (None, 0)
    assert tuple(db.execute("SELECT manual, deleted FROM justificatifs WHERE id = ?", (justif,)).fetchone()) \
        == (None, 0)
    assert db.execute("SELECT modified FROM stdhl_exi WHERE id = ?", (line,)).fetchone()[0] == 0
    assert tuple(db.execute("SELECT ft_bloquant, ft_majeur, ft_mineur FROM releves WHERE id = ?",
                            (releve,)).fetchone()) == (None, None, None)
    for table in ("faits_techniques", "justificatifs"):
        with pytest.raises(sqlite3.IntegrityError):
            db.execute(f"UPDATE {table} SET manual = 'autre'")


@pytest.mark.parametrize("version, hint", [("1.0", "migrer"), ("99.0", "programme plus récent")])
def test_a_base_of_another_version_is_refused_untouched(tmp_path, version, hint):
    """Une base d'une autre version est refusée, sans être changée, en disant quoi lancer.
    Exigences : NXV_CONC_REQ_023, NXV_CONF_REQ_026."""
    path = tmp_path / "nexus-v.db"
    NexusDatabase(path).close()
    db = sqlite3.connect(path)
    db.execute("UPDATE meta SET value = ? WHERE key = 'schema_version'", (version,))
    db.commit()
    db.close()
    with pytest.raises(ValueError, match=hint) as refused:
        NexusDatabase(path)
    assert version in str(refused.value)
    db = sqlite3.connect(path)
    assert db.execute("SELECT value FROM meta WHERE key = 'schema_version'").fetchone()[0] == version
    db.close()


def test_versions_are_compared_as_numbers():
    """1.10 vient après 1.4."""
    assert version_key("1.4") < version_key("1.10") < version_key("2.0")


# ------------------------------------------------------------------------------------------------------- transactions

def test_a_failed_transaction_writes_nothing(chain):
    """Une erreur annule toute la transaction, même la partie imbriquée déjà finie.
    Exigence : NXV_CONC_REQ_013."""
    with pytest.raises(RuntimeError):
        with chain.sql.transaction() as db:
            insert_file(db)
            with chain.sql.transaction() as inner:
                insert_file(inner)
            raise RuntimeError("panne")
    assert chain.sql.scalar("SELECT COUNT(*) FROM files") == 0


def test_file_actions_wait_for_the_end_of_the_transaction(chain):
    """Ce qui touche au disque attend la fin : fait à la validation, jamais après une annulation.
    Exigences : NXV_CONC_REQ_013, NXV_IMPORT_REQ_060, NXV_IMPORT_REQ_062."""
    done = []
    with chain.sql.transaction():
        chain.sql.on_commit(lambda: done.append("validée"))
        chain.sql.on_rollback(lambda: done.append("jamais"))
        assert done == []
    assert done == ["validée"]
    with pytest.raises(RuntimeError):
        with chain.sql.transaction():
            chain.sql.on_commit(lambda: done.append("jamais"))
            chain.sql.on_rollback(lambda: done.append("annulée"))
            raise RuntimeError("panne")
    assert done == ["validée", "annulée"]


# ------------------------------------------------------------------------------------------------- règles des tables

def test_links_are_checked_by_the_base(chain):
    """Une ligne ne peut pas citer une ligne qui n'existe pas.
    Exigence : NXV_CONC_REQ_017."""
    with pytest.raises(ValueError, match="contrainte"):
        with chain.sql.transaction() as db:
            db.execute("INSERT INTO requirements (req_id, tome_id) VALUES ('X', 999)")


def test_every_link_column_is_a_foreign_key(chain):
    """Toute colonne <...>_id est une clé étrangère.
    Exigence : NXV_CONC_REQ_017."""
    loose = [f"{t['name']}.{c['name']}" for t in chain.sql.schema()["tables"] for c in t["columns"]
             if c["name"].endswith("_id") and c["name"] != "req_id" and not c["ref"]]
    assert loose == []


@pytest.mark.parametrize("statement", [
    "INSERT INTO files (source, name, stored_name) VALUES ('autre', 'f', 'f')",
    f"UPDATE requirements SET validation = 'autre' WHERE req_id = '{R1}'",
    f"UPDATE requirements SET manual = 'autre' WHERE req_id = '{R1}'",
    "UPDATE fiches_essai SET result = 'SKIPPED'",
])
def test_enumerated_columns_refuse_other_values(chain, statement):
    """Un type de fichier, une validation, une marque ou un résultat hors de sa liste est refusé.
    Exigence : NXV_CONC_REQ_022."""
    chain.add_requirements(R1)
    chain.add_results((T1, "cas 1", [R1], "PASSED"))
    with pytest.raises(ValueError, match="contrainte"):
        with chain.sql.transaction() as db:
            db.execute(statement)


@pytest.mark.parametrize("table, column", [("list_tomes", "name"), ("list_plateformes", "name"), ("list_iadt", "code"),
                                           ("list_moc", "code")])
def test_referential_names_are_unique_whatever_their_case(chain, table, column):
    """Deux noms qui ne diffèrent que par la casse sont refusés.
    Exigence : NXV_CONC_REQ_021."""
    with pytest.raises(ValueError, match="contrainte"):
        with chain.sql.transaction() as db:
            db.execute(f"INSERT INTO {table} ({column}) VALUES ('Neuf')")
            db.execute(f"INSERT INTO {table} ({column}) VALUES ('NEUF')")


def test_a_shared_test_leaves_with_its_last_file(chain):
    """Un test cité par plusieurs fichiers reste tant qu'un fichier le cite, puis disparaît avec le dernier.
    Exigences : NXV_CONC_REQ_018, NXV_CONC_REQ_019."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas 1", [R1], "PASSED"))
    for left, source in enumerate(("stdhl", "robot", "xml")):
        assert chain.sql.query("SELECT name FROM fe_tests") == [{"name": T1}], left
        chain.files.remove(chain.files.list(source)[0]["id"])
    for table in ("fe_tests", "fe_test_case", "stdhl_exi", "robot_exi", "fiches_essai"):
        assert chain.sql.scalar(f"SELECT COUNT(*) FROM {table}") == 0, table


def test_a_table_gives_its_rows_and_its_count(chain):
    """Le nombre de lignes d'une table et une ligne par son rowid, pour la configuration et la page Tables de la base ;
    une table inconnue est refusée.
    Exigences : NXV_BASE_REQ_001, NXV_CONC_REQ_014."""
    assert chain.sql.row_count("requirements") == 0
    chain.add_requirements(R1)
    assert chain.sql.row_count("requirements") == 1
    rowid = chain.sql.scalar("SELECT rowid FROM requirements")
    assert R1 in chain.sql.get_row("requirements", rowid).values()
    assert chain.sql.get_row("requirements", rowid + 1) is None
    for call in (lambda: chain.sql.row_count("inconnue"), lambda: chain.sql.get_row("inconnue", 1),
                 lambda: chain.sql.row_count("requirements; DROP TABLE files")):
        with pytest.raises(KeyError):
            call()


# ----------------------------------------------------------------------------------------------------- référentiels

def test_a_used_value_cannot_be_removed(chain):
    """Une valeur utilisée est gardée et le message la nomme ; une valeur libre part.
    Exigence : NXV_CONC_REQ_020."""
    chain.add_requirements(R1)
    for kind, value in (("tomes", "tome1"), ("platforms", SYSTEM), ("iadt", "T"), ("mocs", "MOC4")):
        before = chain.sql.get(kind)
        with pytest.raises(ValueError, match=f"« {value} »"):
            chain.sql.set(kind, [v for v in before if v != value] if isinstance(before, list) else
                          {k: v for k, v in before.items() if k != value})
        assert chain.sql.get(kind) == before
    chain.sql.set("platforms", [SYSTEM])
    assert chain.sql.get("platforms") == [SYSTEM]


def test_a_refused_value_blocks_the_whole_update(chain):
    """Plusieurs référentiels changés ensemble : un refus laisse les autres inchangés.
    Exigence : NXV_CONC_REQ_020."""
    chain.add_requirements(R1)
    with pytest.raises(ValueError):
        chain.sql.set_many({"platforms": [SYSTEM, "NEUVE"], "tomes": []})
    assert "NEUVE" not in chain.sql.get("platforms")


def test_renaming_a_value_keeps_its_links(chain):
    """Une plateforme renommée reste celle de ses exigences ; un nom pris est refusé.
    Exigences : NXV_CONC_REQ_016, NXV_CONC_REQ_025."""
    chain.add_requirements(R1)
    chain.sql.rename({"platforms": {SYSTEM: "TOP2"}})
    assert chain.requirements.requirements()[0]["delegation"] == "TOP2"
    with pytest.raises(ValueError, match="existe déjà"):
        chain.sql.rename({"platforms": {"TOP2": "plt1"}})
    with pytest.raises(ValueError, match="inconnue"):
        chain.sql.rename({"platforms": {"ABSENTE": "X"}})


def test_a_value_without_colour_gets_one_and_keeps_it(chain):
    """Une valeur ajoutée reçoit une couleur, la même à chaque lecture ; une couleur choisie est gardée.
    Exigences : NXV_CONF_REQ_009, NXV_CONC_REQ_025, NXV_CONF_REQ_046."""
    first = chain.sql.colors("platforms")
    assert chain.sql.colors("platforms") == first
    assert len(set(first.values())) == 3
    chain.sql.set_colors({"platforms": {SYSTEM: "#123456"}})
    assert chain.sql.colors("platforms") == {**first, SYSTEM: "#123456"}


def test_an_added_value_takes_the_first_free_colour(chain):
    """Les valeurs ajoutées prennent les couleurs de la palette dans l'ordre, en comblant d'abord une couleur libérée, et
    en reprenant à la première après la quinzième.
    Exigences : NXV_CONF_REQ_009, NXV_CONF_REQ_046."""
    palette = DEFAULT_PALETTES["normal"]
    names = [f"P{i}" for i in range(17)]
    chain.sql.set("platforms", names)
    assert list(chain.sql.colors("platforms").values()) == [*palette, *palette[:2]]
    chain.sql.set("platforms", names[:2] + names[3:15])
    assert "P2" not in chain.sql.colors("platforms")
    chain.sql.set("platforms", names[:2] + names[3:15] + ["neuve"])
    assert chain.sql.colors("platforms")["neuve"] == palette[2]


def test_labels_and_descriptions_live_in_the_base(chain):
    """Libellé d'une plateforme, description d'un tome : enregistrés dans la base.
    Exigences : NXV_CONC_REQ_025, NXV_CONF_REQ_007."""
    chain.add_requirements(R1)
    chain.sql.set_platform_labels({SYSTEM: " Banc système "})
    chain.sql.set_tome_descriptions({"tome1": "Communication"})
    assert chain.sql.platform_labels()[SYSTEM] == "Banc système"
    assert chain.sql.tome_descriptions() == {"tome1": "Communication"}


def test_renaming_a_test_changes_every_document(chain):
    """Un test renommé l'est dans le STDHL, la fiche Robot et les résultats ;
    un nom vide, pris ou inconnu est refusé."""
    chain.add_requirements(R1)
    chain.add_stdhl({T1: [R1], T2: [R1]})
    chain.add_robot(T1, R1)
    chain.add_results((T1, "cas 1", [R1], "PASSED"))
    for old, new, message in ((T1, " ", "vide"), (T1, T2, "existe déjà"), ("ABSENT", "X", "test inconnu")):
        with pytest.raises(ValueError, match=message):
            chain.sql.rename_test(old, new)
    chain.sql.rename_test(T1, "SYS_COM_A_9")
    assert [r["test"] for r in chain.stdhl.documents()[0]["rows"]] == ["SYS_COM_A_9", T2]
    assert chain.robot.documents()[0]["test"] == "SYS_COM_A_9"
    assert chain.fiches.documents()[0]["tests"][0]["test"] == "SYS_COM_A_9"


# --------------------------------------------------------------------------------------------- page Tables de la base

def test_table_list_counts_the_rows_of_every_table(chain):
    """Toutes les tables sont listées, avec leur nombre de lignes.
    Exigence : NXV_BASE_REQ_001."""
    chain.add_requirements(R1, R2)
    listed = {t["name"]: t["rows"] for t in chain.sql.table_list()}
    assert set(listed) == set(chain.sql.tables)
    assert listed["requirements"] == 2 and listed["list_plateformes"] == 3


def test_rows_can_be_added_changed_and_removed(chain):
    """Une ligne s'ajoute, se change et se retire ; un nombre attendu est contrôlé.
    Exigences : NXV_BASE_REQ_001, NXV_BASE_REQ_010."""
    chain.sql.insert_row("list_tomes", {"name": "Neuf"})
    row = chain.sql.table("list_tomes")["rows"][0]
    chain.sql.update_row("list_tomes", row["rowid"], {"description": "Texte"})
    assert chain.sql.table("list_tomes")["rows"][0]["values"]["description"] == "Texte"
    with pytest.raises(ValueError, match="nombre entier"):
        chain.sql.update_row("list_tomes", row["rowid"], {"id": "abc"})
    with pytest.raises(ValueError, match="colonne inconnue"):
        chain.sql.update_row("list_tomes", row["rowid"], {"absente": "1"})
    chain.sql.delete_row("list_tomes", row["rowid"])
    assert chain.sql.table("list_tomes")["rows"] == []


def test_linked_and_listed_columns_are_marked(chain):
    """Une colonne liée à une autre table ou à une liste fixe est marquée listed (filtre par valeurs dans la page),
    les autres non.
    Exigences : NXV_BASE_REQ_001, NXV_GEN_REQ_033."""
    listed = {c["name"]: c["listed"] for c in chain.sql.table("faits_techniques")["columns"]}
    assert listed["severity"] and listed["file_id"] and listed["manual"]
    assert not listed["number"] and not listed["description"] and not listed["deleted"]


def test_direct_access_refuses_what_would_break_the_base(chain):
    """Une ligne encore utilisée, une ligne vide, un fichier sans copie ou une table inconnue sont refusés.
    Exigences : NXV_BASE_REQ_001, NXV_BASE_REQ_010."""
    chain.add_requirements(R1)
    with pytest.raises(ValueError, match="contrainte"):
        chain.sql.delete_row("list_tomes", chain.sql.table("list_tomes")["rows"][0]["rowid"])
    with pytest.raises(ValueError, match="ligne vide"):
        chain.sql.insert_row("list_tomes", {"name": ""})
    with pytest.raises(ValueError, match="copie"):
        chain.sql.insert_row("files", {"name": "x"})
    with pytest.raises(KeyError):
        chain.sql.table("sqlite_master")


def test_schema_gives_every_table_and_its_links(chain):
    """Le schéma montre chaque table, une table à droite de celles qu'elle cite.
    Exigence : NXV_BASE_REQ_002."""
    tables = {t["name"]: t for t in chain.sql.schema()["tables"]}
    assert set(tables) == set(chain.sql.tables)
    for table in tables.values():
        for column in table["columns"]:
            if column["ref"]:
                assert tables[column["ref"]["table"]]["level"] < table["level"], table["name"]


def test_dump_rebuilds_the_whole_base(chain):
    """La sauvegarde en SQL, relue, redonne les mêmes lignes.
    Exigence : NXV_BASE_REQ_003."""
    chain.add_requirements(R1, title="L'essai d'été")
    copy = sqlite3.connect(":memory:")
    copy.executescript(chain.sql.dump())
    assert copy.execute("SELECT req_id, title FROM requirements").fetchall() == [(R1, "L'essai d'été")]
    copy.close()
