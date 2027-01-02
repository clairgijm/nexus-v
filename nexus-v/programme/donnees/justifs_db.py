#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Justificatifs des exigences vérifiées par Analyse ou Inspection, importés d'un classeur Excel ou saisis à la main.

Table (programme/donnees/nexus-v-schema.sql) : justificatifs (requirement_id → requirements, file_id → files, tous deux
en cascade ; file_id vide : saisi à la main). Une exigence a un justificatif au plus par référence de document. Le titre
et le code IADT de l'exigence au moment de l'enregistrement sont gardés : quand ils changent, le justificatif est « à
revoir », jusqu'à ce qu'il soit enregistré de nouveau, à la main ou par un import.

Import : chaque ligne du fichier est ajoutée, ou remplace le justificatif de même exigence et de même référence, qui
appartient alors à ce fichier. Supprimer un fichier supprime ses justificatifs, même modifiés à la main depuis ; ceux
qu'un autre fichier importé donne aussi sont relus dans ce fichier (restore).

Corrections à la main (edit), comme pour les exigences : un justificatif ajouté ou modifié est marqué (manual =
« added » / « modified ») ; un justificatif venu d'un fichier et supprimé est gardé barré (deleted = 1) et laissé de
côté par la vérification jusqu'à ce qu'il soit rétabli ; un justificatif ajouté à la main et supprimé disparaît.
L'import d'un fichier qui le contient le remet tel que le fichier le donne.
"""
import re
from datetime import date, datetime
from typing import Any

from donnees.classeur import blocking, cell_text, read_table, refusal
from donnees.configuration import DEFAULT_CONFIG, fold, header_text

METHODS = {"A": "Analyse", "I": "Inspection"}   # méthode d'un justificatif : son code IADT et son libellé
CONCLUSIONS = {True: "conforme", False: "non conforme"}
FIELDS = ("requirement", "method", "reference", "conclusion", "date")


def method_of(value):
    """Le code (A ou I) d'une méthode écrite en code ou en toutes lettres, casse et accents ignorés ; None sinon.
    Exigence : NXV_JUSTIF_REQ_001."""
    text = fold(cell_text(value))
    return next((code for code, label in METHODS.items() if text in (fold(code), fold(label))), None)


def conclusion_of(value):
    """True pour « conforme », False pour « non conforme » (casse, accents et tiret ignorés), None sinon.
    Exigence : NXV_JUSTIF_REQ_001."""
    text = fold(cell_text(value)).replace("-", " ")
    return next((conform for conform, label in CONCLUSIONS.items() if text == label), None)


def date_of(value):
    """Une date en AAAA-MM-JJ : celle d'une cellule de date, ou d'un texte JJ/MM/AAAA (ou AAAA-MM-JJ, le format de la
    page) ; None quand ce n'est pas une date.
    Exigences : NXV_JUSTIF_REQ_001, NXV_GEN_REQ_017."""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = cell_text(value).strip()
    for pattern, order in ((r"(\d{1,2})/(\d{1,2})/(\d{4})", (3, 2, 1)), (r"(\d{4})-(\d{2})-(\d{2})", (1, 2, 3))):
        m = re.fullmatch(pattern, text)
        if m:
            year, month, day = (int(m[k]) for k in order)
            try:
                return date(year, month, day).isoformat()
            except ValueError:   # 31/02/2026
                return None
    return None


def key_of(requirement, reference):
    """Ce qui distingue un justificatif : son exigence et la référence de son document, casse et accents ignorés."""
    return requirement, fold(reference)


class JustificatifsDatabase:
    """Les justificatifs des exigences, dans la base SQL.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

    SLOT = "justif"   # type de ses fichiers (files.source)

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql

    # ------------------------------------------------------------------ #
    # Accès
    # ------------------------------------------------------------------ #

    def justifs(self) -> list[dict[str, Any]]:
        """Les justificatifs, par exigence puis par référence. « review » : ce qui a changé dans l'exigence depuis
        l'enregistrement ([{field, before, after}], vide : rien à revoir) ; « manual » : ajouté ou modifié à la main ;
        « deleted » : supprimé à la main (gardé barré) ; « requirement_deleted » : son exigence est supprimée à la main.
        Exigences : NXV_JUSTIF_REQ_001, NXV_JUSTIF_REQ_007, NXV_GEN_REQ_038."""
        rows = self.sql.query(
            "SELECT j.id, q.req_id, q.title, i.code AS iadt, q.deleted AS requirement_deleted, j.file_id, "
            "f.name AS file, j.method, j.reference, j.conform, j.date, j.title AS old_title, j.iadt AS old_iadt, "
            "j.manual, j.deleted "
            "FROM justificatifs j JOIN requirements q ON q.id = j.requirement_id "
            "LEFT JOIN list_iadt i ON i.id = q.iadt_id LEFT JOIN files f ON f.id = j.file_id "
            "ORDER BY q.req_id, j.reference")
        found = []
        for r in rows:
            changes = (("titre", r["old_title"], r["title"]), ("IADT", r["old_iadt"], r["iadt"] or ""))
            found.append({"id": r["id"], "requirement": r["req_id"], "deleted": bool(r["deleted"]),
                          "requirement_deleted": bool(r["requirement_deleted"]), "manual": r["manual"],
                          "method": r["method"], "reference": r["reference"], "conform": bool(r["conform"]),
                          "date": r["date"], "file_id": r["file_id"], "file": r["file"] or "",
                          "review": [{"field": label, "before": before, "after": after}
                                     for label, before, after in changes if before != after]})
        return found

    def by_requirement(self) -> dict[str, list[dict[str, Any]]]:
        """Les justificatifs de chaque exigence, sans ceux supprimés à la main ni ceux des exigences supprimées à la
        main : ce que lit la vérification.
        Exigences : NXV_TRACE_REQ_015, NXV_GEN_REQ_038."""
        found = {}
        for j in self.justifs():
            if not j["deleted"] and not j["requirement_deleted"]:
                found.setdefault(j["requirement"], []).append(j)
        return found

    def to_dict(self) -> dict[str, Any]:
        """Les justificatifs et les méthodes possibles, pour la page."""
        return {"justifs": self.justifs(), "methods": METHODS}

    # ------------------------------------------------------------------ #
    # Lecture d'un fichier
    # ------------------------------------------------------------------ #

    @staticmethod
    def read(content, config=None) -> dict[str, Any]:
        """Lit un classeur de justificatifs : {"sheet", "rows" : [{requirement, method, reference, conform, date, row}],
        "errors" : problèmes qui le font rejeter (classeur.blocking)}. Les cinq colonnes sont obligatoires, chaque
        valeur aussi. ValueError quand le classeur ou son en-tête n'est pas lisible.
        Exigences : NXV_JUSTIF_REQ_001, NXV_JUSTIF_REQ_002, NXV_CONF_REQ_011."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        headers = get("headers_justifs")
        table = read_table(content, headers)
        empty, wrong = {}, {}   # champ -> lignes où il est vide ; où il n'est pas reconnu, avec la valeur
        rows, errors, seen = [], [], {}
        for line in table["rows"]:
            number = line["row"]
            text = {field: cell_text(line[field]).strip() for field in FIELDS}
            row = {"requirement": text["requirement"], "reference": text["reference"], "row": number,
                   "method": method_of(line["method"]), "conform": conclusion_of(line["conclusion"]),
                   "date": date_of(line["date"])}
            for field in FIELDS:
                if not text[field]:
                    empty.setdefault(field, []).append(number)
            for field, value in (("method", row["method"]), ("conclusion", row["conform"]), ("date", row["date"])):
                if text[field] and value is None:
                    wrong.setdefault(field, []).append((number, text[field]))
            if row["requirement"] and row["reference"]:
                seen.setdefault(key_of(row["requirement"], row["reference"]), []).append(number)
            rows.append(row)
        for field, lines in empty.items():
            errors.append(blocking(f"colonne « {header_text(headers, field)} » vide",
                                   "renseigner chaque valeur", lines))
        expected = {"method": "Analyse ou Inspection (ou A, I)", "conclusion": "conforme ou non conforme",
                    "date": "une date JJ/MM/AAAA"}
        for field, values in wrong.items():
            errors.append(blocking(f"colonne « {header_text(headers, field)} », valeur non reconnue : "
                                   + ", ".join(dict.fromkeys(f"« {v} »" for _, v in values)),
                                   f"écrire {expected[field]}", [n for n, _ in values]))
        for (requirement, _), lines in seen.items():
            if len(lines) > 1:
                errors.append(blocking(f"{requirement} : même référence de document sur plusieurs lignes",
                                       "ne garder qu'une ligne par exigence et par document", lines))
        return {"sheet": table["sheet"], "rows": rows, "errors": errors}

    # ------------------------------------------------------------------ #
    # Enregistrement
    # ------------------------------------------------------------------ #

    @staticmethod
    def _put(db, requirement_id, row, file_id, manual=None):
        """Enregistre un justificatif (dans une transaction), avec le titre et l'IADT actuels de son exigence ; il
        remplace celui de même exigence et de même référence (sa suppression à la main comprise), et appartient alors à
        `file_id` (None : saisie). `manual` : sa marque de correction à la main (None : tel que le fichier le donne)."""
        same = [r[0] for r in db.execute("SELECT id, reference FROM justificatifs WHERE requirement_id = ?",
                                         (requirement_id,)) if fold(r[1]) == fold(row["reference"])]
        db.executemany("DELETE FROM justificatifs WHERE id = ?", [(i,) for i in same])
        return db.execute(
            "INSERT INTO justificatifs (requirement_id, file_id, method, reference, conform, date, title, iadt, "
            "manual) "
            "SELECT q.id, ?, ?, ?, ?, ?, q.title, COALESCE(i.code, ''), ? FROM requirements q "
            "LEFT JOIN list_iadt i ON i.id = q.iadt_id WHERE q.id = ?",
            (file_id, row["method"], row["reference"], int(row["conform"]), row["date"], manual,
             requirement_id)).lastrowid

    def _known(self):
        """{numéro: id} des exigences de la base, sans celles supprimées à la main (inconnues pour un import).
        Exigence : NXV_EXIG_REQ_010."""
        return {r["req_id"]: r["id"] for r in self.sql.query("SELECT id, req_id FROM requirements WHERE deleted = 0")}

    # Signature commune aux bases de fichiers : un fichier de justificatifs n'est rattaché à aucun tome.
    def load_file(self, files, requirements, content, name, tome, releases, config=None):
        """Importe un fichier de justificatifs. ValueError, rien n'étant enregistré, quand il est rejeté : problème de
        lecture (read), ou exigence absente de la base. Renvoie {file_id, rows, ids, replaced}.
        Exigences : NXV_JUSTIF_REQ_002, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_007, NXV_IMPORT_REQ_011."""
        files.check_requirements(requirements)
        data, known = self.read(content, config), self._known()
        cited = list(dict.fromkeys(r["requirement"] for r in data["rows"]))
        message = refusal(data["errors"]) or files.unknown_refusal([i for i in cited if i not in known])
        if message:
            raise ValueError(message)
        record = files.add(self.SLOT, name, content, releases=releases)
        try:
            with self.sql.transaction() as db:
                for row in data["rows"]:
                    self._put(db, known[row["requirement"]], row, record["id"])
        except Exception:
            files.remove(record["id"])
            raise
        # Après l'écriture : les justificatifs repris par ce fichier lui appartiennent déjà, ils ne partent pas avec
        # l'ancien.
        return {"file_id": record["id"], "rows": len(data["rows"]), "ids": len(cited),
                "replaced": files.remove_older(record)}

    def edit(self, action, justif_id=None, values=None):
        """Modifie (action « update »), supprime (« delete ») ou rétablit (« restore ») un justificatif importé :
        `values` {requirement, method, reference, conclusion, date}. Un justificatif ne s'ajoute pas à la main
        (« add » est refusé, NXV_JUSTIF_REQ_006). Modifié, il reste attaché à son fichier, marqué « modified » (un
        justificatif ajouté à la main par une version précédente reste « added ») ; supprimé, il est gardé barré
        (deleted, NXV_GEN_REQ_045) et doit être rétabli avant d'être modifié. L'enregistrer de nouveau, même sans
        changement, dit qu'il a été revu. Renvoie son id ; ValueError quand la saisie est refusée.
        Exigences : NXV_JUSTIF_REQ_006, NXV_JUSTIF_REQ_007, NXV_GEN_REQ_037, NXV_GEN_REQ_038, NXV_GEN_REQ_045."""
        if action not in ("add", "update", "delete", "restore"):
            raise ValueError(f"action inconnue : {action}")
        if action == "add":
            raise ValueError("un justificatif ne s'ajoute pas à la main : l'importer depuis un fichier de "
                             "justificatifs (page Accueil)")
        values = values or {}
        with self.sql.lock:
            old = (self.sql.query("SELECT id, file_id, manual, deleted FROM justificatifs WHERE id = ?",
                                  (justif_id,)) or [None])[0]
            if action != "add" and old is None:
                raise ValueError("justificatif introuvable : recharger la page")
            if action == "delete":
                with self.sql.transaction() as db:
                    db.execute("UPDATE justificatifs SET deleted = 1 WHERE id = ?", (justif_id,))
                return justif_id
            if action == "restore":
                with self.sql.transaction() as db:
                    db.execute("UPDATE justificatifs SET deleted = 0 WHERE id = ?", (justif_id,))
                return justif_id
            if old is not None and old["deleted"]:
                raise ValueError("ce justificatif est supprimé : le rétablir avant de le modifier")
            number = str(values.get("requirement") or "").strip()
            row = {"reference": cell_text(values.get("reference")).strip(), "method": method_of(values.get("method")),
                   "conform": conclusion_of(values.get("conclusion")), "date": date_of(values.get("date"))}
            requirement_id = self._known().get(number)
            if requirement_id is None:
                raise ValueError(f"exigence inconnue : « {number} »")
            for field, message in (("method", "la méthode doit être Analyse ou Inspection"),
                                   ("reference", "la référence du document est obligatoire"),
                                   ("conform", "la conclusion doit être conforme ou non conforme"),
                                   ("date", "la date est obligatoire, au format JJ/MM/AAAA")):
                if row[field] in (None, ""):
                    raise ValueError(message)
            same = [j for j in self.justifs() if j["id"] != (old or {}).get("id")
                    and key_of(j["requirement"], j["reference"]) == key_of(number, row["reference"])]
            if same:
                raise ValueError(f"{number} a déjà un justificatif de référence « {same[0]['reference']} »"
                                 + (" (supprimé : le rétablir)" if same[0]["deleted"] else ""))
            # Ajouté à la main (version précédente), il le reste ; venu d'un fichier, il devient « modifié à la main ».
            manual = "added" if old["manual"] == "added" else "modified"
            with self.sql.transaction() as db:
                if old is not None:   # l'exigence ou la référence peut avoir changé
                    db.execute("DELETE FROM justificatifs WHERE id = ?", (old["id"],))
                return self._put(db, requirement_id, row, old["file_id"] if old else None, manual)

    # ------------------------------------------------------------------ #
    # Conservation
    # ------------------------------------------------------------------ #

    @staticmethod
    def keep(db, tome):
        """Les justificatifs des exigences que l'import va réécrire (celles du tome), avec le titre et l'IADT d'alors
        et leurs marques de correction à la main ; put_back les rattache aux exigences réécrites.
        Exigences : NXV_JUSTIF_REQ_007, NXV_GEN_REQ_038."""
        return [tuple(r) for r in db.execute(
            "SELECT j.file_id, j.method, j.reference, j.conform, j.date, j.title, j.iadt, j.manual, j.deleted, "
            "q.req_id "
            "FROM justificatifs j JOIN requirements q ON q.id = j.requirement_id "
            "WHERE q.tome_id = (SELECT id FROM list_tomes WHERE name = ?)", (tome,))]

    @staticmethod
    def put_back(db, kept):
        """Rattache les justificatifs relevés par keep aux exigences de même numéro : leur titre et leur IADT d'origine
        sont gardés, un justificatif dont l'exigence a changé est donc à revoir. Ceux d'une exigence qui n'est plus dans
        la base sont perdus.
        Exigence : NXV_JUSTIF_REQ_007."""
        db.executemany("INSERT INTO justificatifs (requirement_id, file_id, method, reference, conform, date, title, "
                       "iadt, manual, deleted) SELECT id, ?, ?, ?, ?, ?, ?, ?, ?, ? FROM requirements WHERE req_id = ?",
                       kept)

    def owned(self, file_id):
        """Ce qu'un fichier emporterait s'il était supprimé : les clés (key_of) de ses justificatifs.
        Exigence : NXV_IMPORT_REQ_053."""
        return {key_of(j["requirement"], j["reference"]) for j in self.justifs() if j["file_id"] == file_id}

    def restore(self, files, config, lost=(), requirements=()):
        """Relit dans les fichiers importés les justificatifs partis avec un fichier supprimé (`lost`, voir owned) ou
        avec une exigence revenue dans la base (`requirements`, numéros) : une donnée reste tant qu'un fichier la donne.
        Le fichier le plus récent l'emporte ; un justificatif présent n'est pas touché. Renvoie le nombre relu.
        Exigence : NXV_CONC_REQ_019."""
        lost, back = set(lost), set(requirements)
        if not lost and not back:
            return 0
        known, done = self._known(), 0
        present = {key_of(j["requirement"], j["reference"]) for j in self.justifs()}
        for record in reversed(files.list(slot=self.SLOT)):
            try:
                rows = self.read(files.content(record["id"]) or b"", config)["rows"]
            except ValueError:   # copie illisible, ou en-têtes changés depuis
                continue
            with self.sql.transaction() as db:
                for row in rows:
                    key = key_of(row["requirement"], row["reference"])
                    wanted = (key in lost or row["requirement"] in back) and key not in present
                    complete = None not in (row["method"], row["conform"], row["date"])
                    if wanted and row["requirement"] in known and complete:
                        self._put(db, known[row["requirement"]], row, record["id"])
                        present.add(key)
                        done += 1
        return done
