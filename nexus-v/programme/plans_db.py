#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Plans d'acceptation de NEXUS-V : vérifiés par rapport aux exigences, sans contenu enregistré (table files).

La référence de chaque exigence (IADT, MOC, délégation, validation) est le fichier d'exigences. Un plan d'acceptation
est seulement vérifié : chaque exigence de son tome doit y être, avec les mêmes valeurs. Toute différence refuse le
plan (Bloquant) : une exigence du tome absente du plan, un numéro qui n'est pas une exigence du tome, un IADT, un MOC,
une délégation ou une validation différents de ceux de l'exigence (plusieurs valeurs dans une cellule comprises).

Un plan accepté garde son fichier et le rapport de son import (FileDatabase) ; il remplace les autres plans de son
tome. Il ne garde aucune ligne : le tome est alors au moins à l'étape « plan d'acceptation vérifié ». Quand les
exigences du tome changent (import, modification à la main, fichier retiré), ses plans sont marqués à recharger
(files.stale) : le tome revient à l'étape des exigences jusqu'au chargement d'un plan cohérent.

Lecture du document Word (read_docx) : les tableaux dont l'en-tête correspond au réglage headers_plan (Exigence,
IADT, MOC, Délégation, Validation) ; plusieurs lignes pour une exigence sont réunies (entries). La cellule Validation
prend l'une des valeurs réglées dans la configuration (plan_validation_to_qualify, plan_validation_qualified,
plan_validation_out_of_scope : à qualifier, déjà qualifiée, hors scope), casse et accents ignorés.

La comparaison (differences) sert à l'import (load_file) et à la vérification avant import (FileCheck) : le même
code, pour que les deux ne divergent pas.
"""
import re
from typing import Any, Optional

from configuration import DEFAULT_CONFIG, fold, header_column, header_text, headers_in_use, match_header, plural, table_left_out, uses_moc
from file_database import WordDocument

# Champs d'un tableau de plan (leurs textes d'en-tête attendus sont dans la configuration : headers_plan).
PLAN_COLUMNS = ("exigence", "iadt", "moc", "delegation", "validation")
# Champs comparés à la référence de l'exigence, avec leur libellé dans les messages.
COMPARED = (("iadt", "IADT"), ("moc", "MOC"), ("delegation", "délégation"), ("validation", "validation"))
# Validation d'une exigence -> réglage de la configuration qui donne son texte dans un plan.
VALIDATION_SETTINGS = {"to_qualify": "plan_validation_to_qualify", "qualified": "plan_validation_qualified",
                       "out_of_scope": "plan_validation_out_of_scope"}


def natural_key(text):
    """Clé de tri qui met VS2 avant VS10.
    Exigence : NXV_GEN_REQ_008."""
    return [int(t) if t.isdigit() else t.casefold() for t in re.split(r"(\d+)", str(text))]


def unique(values):
    """Valeurs non vides sans doublon, dans leur ordre."""
    return list(dict.fromkeys(v for v in values if v))


class PlansDatabase:
    """Plans d'acceptation : lecture, comparaison avec les exigences, fichiers chargés.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql
        self.path = sql.path

    # ------------------------------------------------------------------ #
    # Accès
    # ------------------------------------------------------------------ #

    # Signature commune avec FileCheck (simulation d'import) : config et with_deleted ne servent pas ici.
    def plans(self, tome=None, file_id=None, config=None, with_deleted=False) -> list[dict[str, Any]]:
        """Plans chargés, éventuellement ceux d'un tome ou d'un fichier : [{file_id, name, tome, releases, stale}] ;
        `stale` : les exigences du tome ont changé depuis le chargement (plan à recharger)."""
        conditions, params = ["f.source = 'plan'"], []
        if tome is not None:
            conditions.append("tm.name = ?")
            params.append(tome)
        if file_id is not None:
            conditions.append("f.id = ?")
            params.append(file_id)
        releases = self.sql.file_releases()
        return [{"file_id": r["file_id"], "name": r["name"], "tome": r["tome"], "stale": bool(r["stale"]),
                 "releases": releases.get(r["file_id"], [])}
                for r in self.sql.query(f"""SELECT f.id AS file_id, f.name, f.stale, tm.name AS tome FROM files f
                                            LEFT JOIN list_tomes tm ON tm.id = f.tome_id
                                            WHERE {" AND ".join(conditions)} ORDER BY f.id""", params)]

    def traces(self, req_id=None) -> list[dict[str, Any]]:
        """Traçabilité des plans (table plan_exi) : [{requirement, file_id, name, places, stale}], d'une exigence ou de
        toutes, dans l'ordre des plans.
        Exigence : NXV_IMPORT_REQ_032."""
        where, params = ("WHERE q.req_id = ?", (req_id,)) if req_id is not None else ("", ())
        return [{"requirement": r["req_id"], "file_id": r["file_id"], "name": r["name"], "places": r["places"],
                 "stale": bool(r["stale"])}
                for r in self.sql.query(f"""SELECT q.req_id, x.file_id, f.name, x.places, f.stale FROM plan_exi x
                                            JOIN requirements q ON q.id = x.requirement_id
                                            JOIN files f ON f.id = x.file_id {where} ORDER BY x.file_id, x.id""",
                                        params)]

    def get(self, file_id):
        """Le plan d'un fichier, ou None."""
        found = self.plans(file_id=file_id)
        return found[0] if found else None

    # Signature commune aux bases de fichiers : config ne sert pas pour les plans.
    def to_dict(self, config=None) -> dict[str, Any]:
        """Les plans par numéro de fichier, pour la page."""
        return {"plans": {str(p["file_id"]): p for p in self.plans()}}

    def mark_stale(self, tomes):
        """Les plans des tomes donnés sont à recharger : leurs exigences ont changé.
        Exigences : NXV_IMPORT_REQ_012, NXV_IMPORT_REQ_036."""
        tomes = [t for t in tomes if t]
        if tomes:
            with self.sql.transaction() as db:
                db.execute(f"""UPDATE files SET stale = 1 WHERE source = 'plan' AND tome_id IN
                               (SELECT id FROM list_tomes WHERE name IN ({",".join("?" * len(tomes))}))""", tomes)

    # ------------------------------------------------------------------ #
    # Lecture d'un document de plan
    # ------------------------------------------------------------------ #

    @staticmethod
    def _settings(config):
        """En-têtes attendus et format des numéros d'exigence, d'après une configuration (valeurs par défaut sans
        elle)."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        # Sans MOC utilisé, la colonne MOC n'est ni recherchée ni lue.
        return headers_in_use(get("headers_plan"), config), re.compile(get("requirement_regex"))

    @staticmethod
    def _row(table, row, cells, regex, separator):
        """Une ligne de plan : les numéros d'exigence de la cellule Exigence (pas le titre), les codes IADT et MOC
        (en majuscules, séparés par « , » quel que soit le séparateur du document), la délégation et la validation
        telles qu'écrites."""
        codes = lambda cell: ", ".join(c for c in re.split(separator, cell.upper()) if c)
        return {"table": table, "row": row, "requirements": [n for n in regex.findall(cells["exigence"]) if n],
                "iadt": codes(cells["iadt"]), "moc": codes(cells["moc"]), "delegation": cells["delegation"].strip(),
                "validation": cells["validation"].strip()}

    @staticmethod
    def _find_header(grid, headers) -> Optional[tuple[dict[str, int], list[str]]]:
        """({champ: index de colonne}, [textes attendus manquants]) de l'en-tête d'un tableau, toujours sa première
        ligne, ou None. Un tableau de plan est reconnu à l'en-tête de sa colonne exigence et d'au moins une autre
        colonne lue (configuration headers_plan) ; chaque en-tête attendu doit alors être là."""
        exigence = header_text(headers, "exigence")
        # Les autres colonnes lues : sans MOC utilisé, la colonne MOC n'en fait pas partie.
        others = [header_text(headers, field) for field in PLAN_COLUMNS if field != "exigence" and field in headers.values()]
        cells = grid[0] if grid else []
        if header_column(cells, exigence) is not None and any(header_column(cells, t) is not None for t in others):
            return match_header(cells, headers)
        return None

    @classmethod
    def read_docx(cls, content, config=None) -> dict[str, Any]:
        """Lit un plan d'acceptation (octets .docx). Renvoie {"rows" : [lignes], "platforms" : plateformes nommées
        dans les délégations, "skipped" : tableaux de plan laissés de côté parce qu'il manque une colonne attendue à
        leur en-tête}. Un tel tableau n'arrête pas la lecture. Les numéros de tableau et de ligne commencent à 1, la
        ligne d'en-tête comprise.
        Exigence : NXV_IMPORT_REQ_034."""
        headers, regex = cls._settings(config)
        separator = (config.get if config is not None else DEFAULT_CONFIG.get)("code_separator_regex")
        document = WordDocument(content)
        rows, skipped = [], []
        for t_index, grid in document.tables():
            header = cls._find_header(grid, headers)
            if header is None:
                continue
            cols, missing = header
            if missing:
                skipped.append(table_left_out(t_index, missing))
                continue
            # Chaque ligne après l'en-tête, numérotée comme dans Word (l'en-tête est la ligne 1).
            for r_index, line in enumerate(grid[1:], 2):
                cells = {f: (line[cols[f]] if cols.get(f) is not None and cols[f] < len(line) else "")
                         for f in PLAN_COLUMNS}
                # Saute les lignes vides et les lignes d'en-tête répétées dans le tableau.
                if not any(line) or (header_column([cells["exigence"]], header_text(headers, "exigence")) is not None
                                     and header_column([cells["iadt"]], header_text(headers, "iadt")) is not None):
                    continue
                rows.append(cls._row(t_index, r_index, cells, regex, separator))
        return {"rows": rows, "platforms": unique([r["delegation"] for r in rows]), "skipped": skipped}

    @classmethod
    def readable(cls, content, config=None) -> dict[str, Any]:
        """Contenu d'un plan lisible : refusé (ValueError) seulement quand aucun tableau de plan valide n'est trouvé ;
        les tableaux à l'en-tête incomplet sont sautés.
        Exigences : NXV_IMPORT_REQ_034, NXV_IMPORT_REQ_059."""
        headers, _ = cls._settings(config)
        data = cls.read_docx(content, config)
        if not data["rows"]:
            columns = "IADT, MOC, Délégation et Validation" if "moc" in headers.values() else "IADT, Délégation et Validation"
            raise ValueError(f"aucun tableau de plan trouvé (en-têtes « {header_text(headers, 'exigence')} », {columns}, "
                             "voir Configuration > Plan d'acceptation)")
        return data

    @staticmethod
    def split_codes(value):
        """Codes d'une valeur IADT ou MOC lue."""
        return [c for c in (value or "").split(", ") if c]

    @classmethod
    def entries(cls, rows):
        """Les lignes d'un document de plan, par exigence : une entrée par numéro, ses valeurs réunies quand elle est
        sur plusieurs lignes (ou qu'une ligne en cite plusieurs), et les emplacements de ses lignes."""
        found = {}
        for r in rows:
            for number in r["requirements"]:
                e = found.setdefault(number, {"requirement": number, "iadt": [], "moc": [], "delegation": [],
                                              "validation": [], "places": []})
                e["iadt"] += cls.split_codes(r["iadt"])
                e["moc"] += cls.split_codes(r["moc"])
                for field in ("delegation", "validation"):
                    if r[field]:
                        e[field].append(r[field])
                e["places"].append([r["table"], r["row"]])
        return [{**e, **{f: unique(e[f] if f in ("iadt", "moc") else [v for v in e[f]]) for f in
                         ("iadt", "moc", "delegation", "validation")}} for e in found.values()]

    # ------------------------------------------------------------------ #
    # Comparaison avec les exigences
    # ------------------------------------------------------------------ #

    @staticmethod
    def validation_of(text, config):
        """Validation (to_qualify, qualified, out_of_scope) écrite dans une cellule Validation d'un plan, d'après les
        valeurs de la configuration (casse et accents ignorés) ; None pour une valeur inconnue.
        Exigence : NXV_IMPORT_REQ_034."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        return next((state for state, name in VALIDATION_SETTINGS.items() if fold(get(name)) == fold(text)), None)

    @classmethod
    def differences(cls, entries, requirements: list[dict[str, Any]], config) -> list[dict[str, Any]]:
        """Différences entre les entrées d'un plan (entries) et les exigences de son tome ([{id, iadt, moc,
        delegation, validation}], celles supprimées à la main laissées de côté) : [{"kind", "requirement",
        "field", "plan", "expected", "places"}]. kind « unknown » : numéro qui n'est pas une exigence du tome ;
        « missing » : exigence du tome absente du plan ; « duplicate » : exigence citée plus d'une fois (plusieurs
        lignes, ou deux fois dans une cellule), quelles que soient ses valeurs ; « field » : un champ différent
        (plusieurs valeurs comprises). Chaque différence refuse le plan.
        Exigences : NXV_IMPORT_REQ_034, NXV_FT_REQ_007."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        reference = {r["id"]: r for r in requirements}
        found, cited = [], set()
        for e in entries:
            number = e["requirement"]
            cited.add(number)
            # Une exigence n'est citée qu'une fois dans un plan.
            if len(e["places"]) > 1:
                found.append({"kind": "duplicate", "requirement": number, "field": "", "plan": str(len(e["places"])),
                              "expected": "", "places": e["places"]})
            r = reference.get(number)
            if r is None:
                found.append({"kind": "unknown", "requirement": number, "field": "", "plan": "", "expected": "",
                              "places": e["places"]})
                continue
            for field, _ in COMPARED:
                if field == "moc" and not uses_moc(config):   # le MOC n'est pas comparé
                    continue
                values = e[field]
                if field == "validation":
                    states = [cls.validation_of(v, config) for v in values]
                    same = len(values) == 1 and states[0] == r["validation"]
                    expected = get(VALIDATION_SETTINGS.get(r["validation"], "")) if r["validation"] in VALIDATION_SETTINGS else ""
                elif field == "delegation":
                    same = len(values) == 1 and fold(values[0]) == fold(r["delegation"])
                    expected = r["delegation"]
                else:
                    same = len(values) == 1 and values[0] == (r[field] or "").upper()
                    expected = r[field]
                if not same:
                    found.append({"kind": "field", "requirement": number, "field": field,
                                  "plan": ", ".join(values) or "vide", "expected": expected or "vide",
                                  "places": e["places"]})
        for r in requirements:
            if r["id"] not in cited:
                found.append({"kind": "missing", "requirement": r["id"], "field": "", "plan": "", "expected": "",
                              "places": []})
        return found

    @staticmethod
    def difference_text(d):
        """Une différence en clair : « SSS_X_001 : MOC MOC2 dans le plan, MOC3 attendu »."""
        if d["kind"] == "unknown":
            return f"{d['requirement']} : pas une exigence de la base"
        if d["kind"] == "other_tome":
            return f"{d['requirement']} : exigence du tome {d['expected']}, un plan ne couvre qu'un tome"
        if d["kind"] == "missing":
            return f"{d['requirement']} : exigence du tome absente du plan"
        if d["kind"] == "duplicate":
            return (f"{d['requirement']} : citée {d['plan']} fois dans le plan ("
                    + PlansDatabase.places_text(d["places"]) + "), une seule est admise")
        label = dict(COMPARED)[d["field"]]
        return f"{d['requirement']} : {label} « {d['plan']} » dans le plan, « {d['expected']} » attendu"

    def tome_requirements(self, tome) -> list[dict[str, Any]]:
        """Exigences (non supprimées) d'un tome, avec leur référence : [{id, iadt, moc, delegation, validation}]."""
        return [{"id": r["req_id"], "iadt": r["iadt"] or "", "moc": r["moc"] or "", "delegation": r["delegation"] or "",
                 "validation": r["validation"]} for r in self.sql.query(
            """SELECT q.req_id, i.code AS iadt, m.code AS moc, p.name AS delegation, q.validation
               FROM requirements q JOIN list_tomes t ON t.id = q.tome_id
               LEFT JOIN list_iadt i ON i.id = q.iadt_id LEFT JOIN list_moc m ON m.id = q.moc_id
               LEFT JOIN list_plateformes p ON p.id = q.delegation_id
               WHERE t.name = ? AND q.deleted = 0 ORDER BY q.id""", (tome,))]

    # ------------------------------------------------------------------ #
    # Chargement d'un fichier de plan
    # ------------------------------------------------------------------ #

    @staticmethod
    def other_tomes(diffs, tome_of):
        """Les différences d'un plan, un numéro d'un autre tome distingué d'un numéro inconnu de la base : un plan a
        toutes les exigences d'un tome et uniquement de ce tome, une exigence d'un autre tome le refuse toujours
        (kind « other_tome », expected : son tome), comme un numéro qui n'est pas une exigence de la base.
        Exigence : NXV_IMPORT_REQ_031."""
        return [{**d, "kind": "other_tome", "expected": tome_of[d["requirement"]]}
                if d["kind"] == "unknown" and d["requirement"] in tome_of else d for d in diffs]

    @staticmethod
    def cited_tome(entries, tome_of):
        """Le tome d'un plan : celui des exigences qu'il cite (`tome_of` : {numéro: tome} des exigences de la base), le
        plus cité quand il y en a plusieurs ; None quand il n'en cite aucune. Le même calcul à l'import et dans la
        vérification avant import.
        Exigences : NXV_IMPORT_REQ_031, NXV_IMPORT_REQ_033."""
        counts = {}
        for e in entries:
            if e["requirement"] in tome_of:
                counts[tome_of[e["requirement"]]] = counts.get(tome_of[e["requirement"]], 0) + 1
        return max(counts, key=lambda t: counts[t]) if counts else None

    def base_tomes(self):
        """{numéro: tome} des exigences de la base (celles supprimées à la main laissées de côté)."""
        return {r["req_id"]: r["tome"] for r in self.sql.query(
            "SELECT q.req_id, t.name AS tome FROM requirements q JOIN list_tomes t ON t.id = q.tome_id "
            "WHERE q.deleted = 0")}

    def tome_of_content(self, content, config=None):
        """Le tome d'un fichier de plan (voir cited_tome) ; "" quand il est illisible ou ne cite aucune exigence.
        Exigence : NXV_IMPORT_REQ_033."""
        try:
            entries = self.entries(self.readable(content, config)["rows"])
        except ValueError:
            return ""
        return self.cited_tome(entries, self.base_tomes()) or ""

    # Signature commune aux bases de fichiers : tome, releases et name ne servent pas pour un plan.
    def analyse(self, content, config=None, tome=None, releases=(), name=None):
        """Ce que ferait le chargement d'un fichier de plan : le nombre d'exigences lues, les plateformes nommées, les
        tableaux sautés, son tome (celui des exigences qu'il cite, voir cited_tome ; `tome` n'est pas utilisé) et les
        différences avec les exigences de ce tome. Refusé (ValueError) quand le document est illisible ou n'a aucun
        tableau de plan valide.
        Exigence : NXV_IMPORT_REQ_034."""
        data = self.readable(content, config)
        entries = self.entries(data["rows"])
        tome_of = self.base_tomes()
        tome = self.cited_tome(entries, tome_of)
        diffs = self.other_tomes(self.differences(entries, self.tome_requirements(tome), config), tome_of) if tome else []
        return {"rows": len(entries), "platforms": data["platforms"], "skipped": data["skipped"],
                "tome_name": tome or "", "differences": [self.difference_text(d) for d in diffs],
                "unknown_platforms": [], "to_confirm": []}

    @staticmethod
    def places_text(places):
        """Emplacements de lignes de plan [[tableau, ligne]], tableau par tableau : « tableau 1, lignes 3, 4 ; tableau
        2, ligne 7 »."""
        tables = {}
        for t, r in places:
            tables.setdefault(t, []).append(str(r))
        return " ; ".join(f"tableau {t}, ligne{'s' if len(rows) > 1 else ''} {', '.join(rows)}"
                          for t, rows in tables.items())

    @classmethod
    def _write(cls, db, file_id, entries, tome):
        """Remplace la traçabilité d'un plan (dans une transaction) : une ligne de plan_exi par exigence du `tome` (non
        supprimée) que le plan cite, avec ses lignes dans le document. Un autre numéro n'est pas enregistré (un plan
        accepté n'en a pas ; un plan relu après un changement des exigences peut en avoir).
        Exigence : NXV_IMPORT_REQ_032."""
        db.execute("DELETE FROM plan_exi WHERE file_id = ?", (file_id,))
        known = {r[0]: r[1] for r in db.execute(
            "SELECT q.req_id, q.id FROM requirements q JOIN list_tomes t ON t.id = q.tome_id "
            "WHERE t.name = ? AND q.deleted = 0", (tome,))}
        db.executemany("INSERT OR IGNORE INTO plan_exi (file_id, requirement_id, places) VALUES (?, ?, ?)",
                       [(file_id, known[e["requirement"]], cls.places_text(e["places"]))
                        for e in entries if e["requirement"] in known])

    def read_missing(self, files, config=None, again=False):
        """Relit les plans chargés qui n'ont encore aucune ligne de traçabilité, et tous avec `again` (exigences
        changées : leurs lignes partent en cascade quand l'import réécrit les exigences). Les lignes sont rattachées
        aux exigences de même numéro du tome du plan ; un plan devenu différent reste marqué à recharger (stale).
        Renvoie les noms relus ; un plan illisible est laissé tel quel."""
        stored = {r["file_id"] for r in self.sql.query("SELECT DISTINCT file_id FROM plan_exi")}
        done = []
        for record in files.list(slot="plan"):
            if (record["id"] not in stored or again) and record.get("tome"):
                try:
                    entries = self.entries(self.readable(files.content(record["id"]) or b"", config)["rows"])
                except ValueError:
                    continue
                with self.sql.transaction() as db:
                    self._write(db, record["id"], entries, record["tome"])
                done.append(record["name"])
        return done

    @classmethod
    def refusal(cls, diffs):
        """Message du refus d'un plan qui diffère des exigences de son tome.
        Exigence : NXV_IMPORT_REQ_034."""
        texts = [cls.difference_text(d) for d in diffs]
        return (f"{plural(len(diffs), 'différence')} avec les exigences du tome (voir le rapport) : "
                + " ; ".join(texts))

    # Signature commune aux bases de fichiers : le tome d'un plan est celui de ses exigences ; decisions ne sert pas.
    def load_file(self, files, requirements, content, name, tome, releases, config=None, decisions=None):
        """Charge un plan d'acceptation. Son tome est celui des exigences qu'il cite (voir cited_tome ; `tome` n'est
        pas utilisé : le tome ne se choisit qu'à l'import des exigences). Il est comparé à toutes les exigences de ce
        tome (differences) et refusé (ValueError) à la moindre différence. Accepté, son fichier est enregistré
        (FileDatabase `files`) avec sa traçabilité (plan_exi : chaque exigence et ses lignes), et remplace les autres
        plans du tome.
        Exigences : NXV_IMPORT_REQ_033, NXV_IMPORT_REQ_034, NXV_IMPORT_REQ_035."""
        files.check_requirements(requirements)
        data = self.readable(content, config)
        # Un tableau de plan incomplet (une colonne attendue manque à son en-tête) refuse le plan.
        if data["skipped"]:
            raise ValueError("tableau de plan incomplet : " + " ; ".join(data["skipped"])
                             + " — compléter ses en-têtes : plan non chargé")
        entries = self.entries(data["rows"])
        tome_of = self.base_tomes()
        tome = self.cited_tome(entries, tome_of)
        if tome is None:
            raise ValueError("aucune exigence du plan n'est dans la base : importer d'abord les exigences du tome, ou "
                             "corriger les numéros")
        # Toutes les exigences du tome et uniquement elles : une exigence d'un autre tome refuse toujours le plan.
        diffs = self.other_tomes(self.differences(entries, self.tome_requirements(tome), config), tome_of)
        # Un numéro inconnu de la base refuse aussi le plan : un plan a exactement les exigences de son tome.
        if diffs:
            raise ValueError(self.refusal(diffs))
        record = files.add("plan", name, content, tome=tome, releases=releases)
        # Sa traçabilité : une ligne par exigence, avec ses lignes dans le document ; en cas d'échec, la copie est
        # retirée.
        try:
            with self.sql.transaction() as db:
                self._write(db, record["id"], entries, tome)
        except Exception:
            files.remove(record["id"])
            raise
        # Le nouveau plan remplace tous les autres plans du tome (de même nom ou non).
        replaced = [p["file_id"] for p in self.plans(tome=tome) if p["file_id"] != record["id"]]
        for file_id in replaced:
            files.remove(file_id)
        return {"file_id": record["id"], "tome": tome, "rows": len(entries), "ignored": 0,
                "platforms": data["platforms"], "skipped": data["skipped"], "replaced": replaced}
