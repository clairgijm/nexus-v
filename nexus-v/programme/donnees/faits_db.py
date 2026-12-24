#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Faits techniques de NEXUS-V : un numéro et un titre, importés d'un classeur Excel ou saisis à la main, et associés
aux exigences.

Tables (programme/donnees/nexus-v-schema.sql) : faits_techniques (id, number, title, file_id) et exi_ft, la jointure
(requirement_id → requirements, fait_id → faits_techniques, file_id, en cascade). Une exigence qui quitte la base perd
ses faits techniques ; l'import d'un tome, qui réécrit ses exigences, les garde (keep, put_back).

Import : une ligne par fait, avec ses exigences dans une cellule. Un fait déjà dans la base prend le titre du fichier.
Le fait et ses associations appartiennent au fichier (file_id) et partent avec lui, même modifiés à la main depuis ; un
fait ou une association saisis à la main (file_id vide) le restent, et ceux qu'un autre fichier importé donne aussi sont
relus dans ce fichier (restore).

Pour la page (to_dict), les exigences sont données par leur numéro :

    {"faits" : [{"id", "number", "title", "file_id", "file", "requirements" : [numéro]}],
     "by_requirement" : {numéro : [id de fait]}}
"""
import re
from typing import Any

from donnees.classeur import blocking, cell_text, read_table, refusal
from donnees.configuration import DEFAULT_CONFIG, fold, header_text, plural

SEPARATORS = re.compile(r"[,;\r\n]+")   # entre les exigences d'une cellule


class FaitsTechniquesDatabase:
    """Les faits techniques et leurs associations aux exigences, dans la base SQL.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

    SLOT = "ft"   # type de ses fichiers (files.source)

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql

    # ------------------------------------------------------------------ #
    # Lecture
    # ------------------------------------------------------------------ #

    def to_dict(self) -> dict[str, Any]:
        """Les faits techniques, par numéro, avec leurs exigences, et les faits de chaque exigence."""
        links = self.sql.query("SELECT q.req_id, x.fait_id FROM exi_ft x JOIN requirements q ON q.id = x.requirement_id "
                               "ORDER BY q.req_id")
        by_fact, by_requirement = {}, {}
        for link in links:
            by_fact.setdefault(link["fait_id"], []).append(link["req_id"])
            by_requirement.setdefault(link["req_id"], []).append(link["fait_id"])
        facts = [{"id": f["id"], "number": f["number"], "title": f["title"], "file_id": f["file_id"],
                  "file": f["file"] or "", "requirements": by_fact.get(f["id"], [])}
                 for f in self.sql.query("SELECT t.id, t.number, t.title, t.file_id, f.name AS file "
                                         "FROM faits_techniques t LEFT JOIN files f ON f.id = t.file_id")]
        facts.sort(key=lambda f: fold(f["number"]))
        return {"faits": facts, "by_requirement": by_requirement}

    # ------------------------------------------------------------------ #
    # Saisie
    # ------------------------------------------------------------------ #

    def edit(self, action, fact_id=None, number="", title=""):
        """Ajoute (action « add »), modifie (« update ») ou supprime (« delete », ses associations avec) un fait
        technique. Le numéro est obligatoire et unique (casse et accents ignorés). Renvoie l'id du fait (None pour une
        suppression) ; ValueError quand la saisie est refusée.
        Exigences : NXV_FT_REQ_002, NXV_FT_REQ_003."""
        if action not in ("add", "update", "delete"):
            raise ValueError(f"action inconnue : {action}")
        with self.sql.lock:
            if action != "add" and not self.sql.scalar("SELECT 1 FROM faits_techniques WHERE id = ?", (fact_id,)):
                raise ValueError(f"fait technique introuvable : {fact_id}")
            if action == "delete":
                with self.sql.transaction() as db:
                    db.execute("DELETE FROM faits_techniques WHERE id = ?", (fact_id,))   # exi_ft : en cascade
                return None
            number, title = str(number or "").strip(), str(title or "").strip()
            if not number:
                raise ValueError("le numéro du fait technique est obligatoire")
            same = [f for f in self.sql.query("SELECT id, number FROM faits_techniques")
                    if fold(f["number"]) == fold(number) and f["id"] != fact_id]
            if same:
                raise ValueError(f"le fait technique « {same[0]['number']} » existe déjà")
            with self.sql.transaction() as db:
                if action == "add":
                    return db.execute("INSERT INTO faits_techniques (number, title) VALUES (?, ?)",
                                      (number, title)).lastrowid
                db.execute("UPDATE faits_techniques SET number = ?, title = ? WHERE id = ?", (number, title, fact_id))
                return fact_id

    def requirement(self, req_id):
        """L'id de l'exigence de numéro `req_id` ; ValueError si elle n'est pas dans la base."""
        req_id = str(req_id or "").strip()
        found = self.sql.scalar("SELECT id FROM requirements WHERE req_id = ?", (req_id,))
        if found is None:
            raise ValueError(f"exigence inconnue : « {req_id} »")
        return found

    def assign(self, req_id, fact_ids):
        """Les faits techniques de l'exigence de numéro `req_id` : exactement `fact_ids` (liste d'id). ValueError pour
        une exigence ou un fait inconnus.
        Exigence : NXV_FT_REQ_004."""
        with self.sql.lock:
            requirement_id = self.requirement(req_id)
            wanted = self.checked(fact_ids)
            with self.sql.transaction() as db:
                # Une association gardée n'est pas réécrite : elle garde son fichier d'origine.
                db.execute("DELETE FROM exi_ft WHERE requirement_id = ? "
                           f"AND fait_id NOT IN ({', '.join('?' * len(wanted))})", (requirement_id, *wanted))
                db.executemany("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id) VALUES (?, ?)",
                               [(requirement_id, i) for i in wanted])

    def link(self, req_id, number, action):
        """Associe (action « add ») ou retire (« remove ») le fait technique de numéro `number` (casse et accents
        ignorés) de l'exigence `req_id`. ValueError pour une exigence ou un fait inconnus.
        Exigence : NXV_FT_REQ_004."""
        if action not in ("add", "remove"):
            raise ValueError(f"action inconnue : {action}")
        number = str(number or "").strip()
        with self.sql.lock:
            requirement_id = self.requirement(req_id)
            fact_id = next((f["id"] for f in self.sql.query("SELECT id, number FROM faits_techniques")
                            if fold(f["number"]) == fold(number)), None)
            if fact_id is None:
                raise ValueError(f"fait technique inconnu : « {number} » (le créer d'abord dans la page Faits techniques)")
            with self.sql.transaction() as db:
                if action == "add":
                    db.execute("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id) VALUES (?, ?)",
                               (requirement_id, fact_id))
                else:
                    db.execute("DELETE FROM exi_ft WHERE requirement_id = ? AND fait_id = ?", (requirement_id, fact_id))

    def checked(self, fact_ids):
        """Les id de `fact_ids`, sans doublon, après contrôle : ValueError pour un id qui n'est pas un fait technique.
        Appelé avant de modifier une exigence, pour ne rien enregistrer d'une saisie refusée."""
        try:
            wanted = list(dict.fromkeys(int(i) for i in fact_ids or []))
        except (TypeError, ValueError):
            raise ValueError("faits techniques : liste d'id attendue") from None
        existing = {r["id"] for r in self.sql.query("SELECT id FROM faits_techniques")}
        unknown = [i for i in wanted if i not in existing]
        if unknown:
            raise ValueError(f"{plural(len(unknown), 'fait technique inconnu', 'faits techniques inconnus')} : "
                             + ", ".join(str(i) for i in unknown))
        return wanted

    # ------------------------------------------------------------------ #
    # Import d'un fichier
    # ------------------------------------------------------------------ #

    @staticmethod
    def read(content, config=None) -> dict[str, Any]:
        """Lit un classeur de faits techniques : {"sheet", "rows" : [{number, title, requirements: [numéros], row}],
        "errors" : problèmes qui le font rejeter (classeur.blocking)}. Les trois colonnes sont obligatoires ; un fait
        sans exigence ou sans titre est accepté. ValueError quand le classeur ou son en-tête n'est pas lisible.
        Exigences : NXV_FT_REQ_001, NXV_CONF_REQ_011."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        headers = get("headers_faits")
        table = read_table(content, headers)
        rows, seen = [], {}
        for line in table["rows"]:
            number = cell_text(line["number"]).strip()
            cited = [i.strip() for i in SEPARATORS.split(cell_text(line["requirements"])) if i.strip()]
            rows.append({"number": number, "title": " ".join(cell_text(line["title"]).split()),
                         "requirements": list(dict.fromkeys(cited)), "row": line["row"]})
            seen.setdefault(fold(number), []).append(rows[-1])
        errors = []
        for key, same in seen.items():
            lines = [r["row"] for r in same]
            if not key:
                errors.append(blocking(f"colonne « {header_text(headers, 'number')} » vide",
                                       "donner un numéro à chaque fait technique", lines))
            elif len(same) > 1:
                errors.append(blocking(f"fait technique « {same[0]['number']} » sur plusieurs lignes (majuscules et "
                                       "accents ignorés)",
                                       "une ligne par fait, ses exigences dans la même cellule", lines))
        return {"sheet": table["sheet"], "rows": rows, "errors": errors}

    def _known(self):
        """{numéro: id} des exigences de la base, sans celles supprimées à la main (inconnues pour un import).
        Exigence : NXV_EXIG_REQ_010."""
        return {r["req_id"]: r["id"] for r in self.sql.query("SELECT id, req_id FROM requirements WHERE deleted = 0")}

    # Signature commune aux bases de fichiers : un fichier de faits techniques n'est rattaché à aucun tome.
    def load_file(self, files, requirements, content, name, tome, releases, config=None):
        """Importe un fichier de faits techniques. ValueError, rien n'étant enregistré, quand il est rejeté : problème
        de lecture (read), ou exigence absente de la base. Renvoie {file_id, rows, ids, replaced}.
        Exigences : NXV_FT_REQ_001, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_007, NXV_IMPORT_REQ_011."""
        files.check_requirements(requirements)
        data, known = self.read(content, config), self._known()
        cited = list(dict.fromkeys(i for r in data["rows"] for i in r["requirements"]))
        message = refusal(data["errors"]) or files.unknown_refusal([i for i in cited if i not in known])
        if message:
            raise ValueError(message)
        record = files.add(self.SLOT, name, content, releases=releases)
        try:
            with self.sql.transaction() as db:
                facts = {fold(r[1]): r[0] for r in db.execute("SELECT id, number FROM faits_techniques")}
                for row in data["rows"]:
                    fact_id = facts.get(fold(row["number"]))
                    if fact_id is None:
                        fact_id = db.execute("INSERT INTO faits_techniques (number, title, file_id) VALUES (?, ?, ?)",
                                             (row["number"], row["title"], record["id"])).lastrowid
                    else:   # un fait saisi à la main le reste (file_id vide)
                        db.execute("UPDATE faits_techniques SET title = ?, file_id = CASE WHEN file_id IS NULL "
                                   "THEN NULL ELSE ? END WHERE id = ?", (row["title"], record["id"], fact_id))
                    for i in row["requirements"]:
                        db.execute("UPDATE exi_ft SET file_id = ? WHERE requirement_id = ? AND fait_id = ? "
                                   "AND file_id IS NOT NULL", (record["id"], known[i], fact_id))
                        db.execute("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id, file_id) VALUES (?, ?, ?)",
                                   (known[i], fact_id, record["id"]))
        except Exception:
            files.remove(record["id"])
            raise
        # Après l'écriture : ce que ce fichier a repris lui appartient déjà, et ne part pas avec l'ancien.
        return {"file_id": record["id"], "rows": len(data["rows"]), "ids": len(cited),
                "replaced": files.remove_older(record)}

    # ------------------------------------------------------------------ #
    # Conservation
    # ------------------------------------------------------------------ #

    @staticmethod
    def keep(db, tome):
        """Les associations des exigences que l'import va réécrire (celles du tome), avec leur fichier d'origine ;
        put_back les rattache aux exigences réécrites.
        Exigences : NXV_EXIG_REQ_007, NXV_FT_REQ_005."""
        return [tuple(r) for r in db.execute(
            "SELECT x.fait_id, x.file_id, q.req_id FROM exi_ft x JOIN requirements q ON q.id = x.requirement_id "
            "WHERE q.tome_id = (SELECT id FROM list_tomes WHERE name = ?)", (tome,))]

    @staticmethod
    def put_back(db, kept):
        """Rattache les faits techniques relevés par keep aux exigences de même numéro ; ceux d'une exigence qui n'est
        plus dans la base sont perdus.
        Exigences : NXV_EXIG_REQ_007, NXV_FT_REQ_005."""
        db.executemany("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id, file_id) "
                       "SELECT id, ?, ? FROM requirements WHERE req_id = ?", kept)

    def orphans(self, tome, remaining) -> list[dict[str, Any]]:
        """Les faits techniques que le remplacement d'un tome laisserait sans exigence : toutes les leurs sont dans ce
        tome, et aucune dans `remaining`, les numéros qu'il aura après l'import : [{id, number, title, requirements}].
        Exigence : NXV_EXIG_REQ_008."""
        own = {r["req_id"] for r in self.sql.query(
            "SELECT q.req_id FROM requirements q JOIN list_tomes t ON t.id = q.tome_id WHERE t.name = ?", (tome,))}
        gone = own - set(remaining)
        return [{f: fact[f] for f in ("id", "number", "title", "requirements")} for fact in self.to_dict()["faits"]
                if fact["requirements"] and gone.issuperset(fact["requirements"])]

    def owned(self, file_id):
        """Ce qu'un fichier emporterait s'il était supprimé : pour un fait, son numéro sans casse ; pour une
        association, (ce numéro, numéro d'exigence).
        Exigence : NXV_IMPORT_REQ_053."""
        facts = {fold(r["number"]) for r in self.sql.query("SELECT number FROM faits_techniques WHERE file_id = ?",
                                                           (file_id,))}
        links = {(fold(r["number"]), r["req_id"]) for r in self.sql.query(
            "SELECT t.number, q.req_id FROM exi_ft x JOIN faits_techniques t ON t.id = x.fait_id "
            "JOIN requirements q ON q.id = x.requirement_id WHERE x.file_id = ? OR t.file_id = ?", (file_id, file_id))}
        return facts | links

    def restore(self, files, config, lost=(), requirements=()):
        """Relit dans les fichiers importés les faits et les associations partis avec un fichier supprimé (`lost`, voir
        owned) ou avec une exigence revenue dans la base (`requirements`, numéros) : une donnée reste tant qu'un fichier
        la donne. Le fichier le plus récent l'emporte ; ce qui est présent n'est pas touché. Renvoie le nombre relu.
        Exigence : NXV_CONC_REQ_019."""
        lost, back = set(lost), set(requirements)
        if not lost and not back:
            return 0
        known, done = self._known(), 0
        for record in reversed(files.list(slot=self.SLOT)):
            try:
                rows = self.read(files.content(record["id"]) or b"", config)["rows"]
            except ValueError:   # copie illisible, ou en-têtes changés depuis
                continue
            with self.sql.transaction() as db:
                facts = {fold(r[1]): r[0] for r in db.execute("SELECT id, number FROM faits_techniques")}
                for row in rows:
                    key = fold(row["number"])
                    if key not in facts and key in lost:
                        facts[key] = db.execute("INSERT INTO faits_techniques (number, title, file_id) "
                                                "VALUES (?, ?, ?)",
                                                (row["number"], row["title"], record["id"])).lastrowid
                        done += 1
                    for i in row["requirements"]:
                        if key in facts and i in known and ((key, i) in lost or i in back):
                            done += db.execute("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id, file_id) "
                                               "VALUES (?, ?, ?)", (known[i], facts[key], record["id"])).rowcount
        return done
