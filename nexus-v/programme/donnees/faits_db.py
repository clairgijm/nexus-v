#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Faits techniques de NEXUS-V : un numéro, une description et une sévérité (bloquant, majeur ou mineur), importés
d'un classeur Excel ou saisis à la main, et associés aux exigences. La sévérité est une information : tout fait
technique met son exigence à qualifier hors scope.

Tables (programme/donnees/nexus-v-schema.sql) : faits_techniques (id, number, description, severity, file_id) et
exi_ft, la jointure
(requirement_id → requirements, fait_id → faits_techniques, file_id, en cascade). Une exigence qui quitte la base perd
ses faits techniques ; l'import d'un tome, qui réécrit ses exigences, les garde (keep, put_back).

Import : une ligne par fait, avec ses exigences dans une cellule. Le classeur importé remplace la liste précédente,
quel que soit son nom : un fait déjà dans la base prend la description et la sévérité du fichier, les anciens classeurs
sont retirés avec les faits et les associations qu'ils donnaient, et un fait saisi à la main absent du classeur n'est
supprimé qu'avec l'accord de l'utilisateur. Le fait et ses associations appartiennent au fichier (file_id) et partent
avec lui, même modifiés à la main depuis ; un fait ou une association saisis à la main (file_id vide) le restent.

Corrections à la main (edit), comme pour les exigences : un fait ajouté ou modifié est marqué (manual = « added » /
« modified ») ; un fait venu d'un fichier et supprimé est gardé barré (deleted = 1), avec ses associations, et laissé de
côté par la vérification jusqu'à ce qu'il soit rétabli ; un fait ajouté à la main et supprimé disparaît. L'import d'un
classeur qui le contient remet le fait tel que le fichier le donne.

Pour la page (to_dict), les exigences sont données par leur numéro :

    {"faits" : [{"id", "number", "description", "severity", "file_id", "file", "manual", "deleted",
                 "requirements" : [numéro]}],
     "by_requirement" : {numéro : [id de fait non supprimé]}}
"""
import re
from typing import Any, Optional

from donnees.classeur import blocking, cell_text, read_table, refusal
from donnees.configuration import DEFAULT_CONFIG, fold, header_text, plural

SEPARATORS = re.compile(r"[,;\r\n]+")   # entre les exigences d'une cellule
# Sévérités d'un fait technique : la valeur enregistrée, puis le nom montré (NXV_FT_REQ_009).
SEVERITIES = {"bloquant": "Bloquant", "majeur": "Majeur", "mineur": "Mineur"}
# État dont la couleur montre chaque sévérité, de la plus forte à la plus faible (NXV_FT_REQ_010).
SEVERITY_STATES = {"bloquant": "failed", "majeur": "partial", "mineur": "incomplete"}


def fact_text(fact) -> str:
    """Un fait technique cité dans un export : « numéro (Sévérité) ».
    Exigence : NXV_FT_REQ_010."""
    name = SEVERITIES.get(fact.get("severity"))
    return f"{fact['number']} ({name})" if name else fact["number"]


def strongest(facts) -> Optional[str]:
    """La plus forte sévérité des faits techniques `facts`, None s'il n'y en a pas.
    Exigence : NXV_FT_REQ_010."""
    found = {f.get("severity") for f in facts}
    return next((key for key in SEVERITY_STATES if key in found), None)


def severity_of(text):
    """La sévérité enregistrée pour un texte (Bloquant, Majeur ou Mineur, majuscules et accents ignorés), None pour
    un texte vide ou une autre valeur.
    Exigence : NXV_FT_REQ_009."""
    key = fold(str(text or ""))
    return key if key in SEVERITIES else None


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
        """Les faits techniques, par numéro, avec leurs exigences, et les faits de chaque exigence : ceux supprimés à
        la main n'en font pas partie (la vérification, les exports et les pages les laissent de côté).
        Exigences : NXV_FT_REQ_003, NXV_GEN_REQ_038."""
        links = self.sql.query("SELECT q.req_id, x.fait_id, t.deleted FROM exi_ft x "
                               "JOIN requirements q ON q.id = x.requirement_id "
                               "JOIN faits_techniques t ON t.id = x.fait_id ORDER BY q.req_id")
        by_fact, by_requirement = {}, {}
        for link in links:
            by_fact.setdefault(link["fait_id"], []).append(link["req_id"])
            if not link["deleted"]:
                by_requirement.setdefault(link["req_id"], []).append(link["fait_id"])
        facts = [{"id": f["id"], "number": f["number"], "description": f["description"], "severity": f["severity"],
                  "file_id": f["file_id"], "file": f["file"] or "", "manual": f["manual"],
                  "deleted": bool(f["deleted"]), "requirements": by_fact.get(f["id"], [])}
                 for f in self.sql.query("SELECT t.id, t.number, t.description, t.severity, t.file_id, t.manual, "
                                         "t.deleted, f.name AS file FROM faits_techniques t "
                                         "LEFT JOIN files f ON f.id = t.file_id")]
        facts.sort(key=lambda f: fold(f["number"]))
        return {"faits": facts, "by_requirement": by_requirement}

    def links(self) -> list[dict[str, Any]]:
        """Les associations : [{req_id, number (du fait), fact_file (fichier du fait, None : saisi à la main),
        link_file (fichier de l'association, None : faite à la main)}]. La vérification avant import d'un classeur en
        déduit ce qui restera.
        Exigence : NXV_FT_REQ_008."""
        return [dict(r) for r in self.sql.query(
            "SELECT q.req_id, t.number, t.file_id AS fact_file, x.file_id AS link_file FROM exi_ft x "
            "JOIN faits_techniques t ON t.id = x.fait_id JOIN requirements q ON q.id = x.requirement_id")]

    # ------------------------------------------------------------------ #
    # Saisie
    # ------------------------------------------------------------------ #

    def edit(self, action, fact_id=None, number="", description="", severity=""):
        """Ajoute (action « add »), modifie (« update »), supprime (« delete ») ou rétablit (« restore ») un fait
        technique. Le numéro est obligatoire et unique (casse et accents ignorés), la description et la sévérité
        (Bloquant, Majeur ou Mineur) obligatoires. Un fait ajouté est marqué « added », un fait venu d'un fichier et
        modifié « modified » ; supprimé, un fait venu d'un fichier est gardé barré avec ses associations (deleted), un
        fait ajouté à la main disparaît avec les siennes. Un fait supprimé doit être rétabli avant d'être modifié.
        Renvoie l'id du fait (None quand il disparaît) ; ValueError quand la saisie est refusée.
        Exigences : NXV_FT_REQ_002, NXV_FT_REQ_003, NXV_FT_REQ_009, NXV_FT_REQ_010, NXV_GEN_REQ_037, NXV_GEN_REQ_038."""
        if action not in ("add", "update", "delete", "restore"):
            raise ValueError(f"action inconnue : {action}")
        with self.sql.lock:
            old = None
            if action != "add":
                found = self.sql.query("SELECT id, number, file_id, deleted FROM faits_techniques WHERE id = ?",
                                       (fact_id,))
                if not found:
                    raise ValueError(f"fait technique introuvable : {fact_id}")
                old = found[0]
            if action == "delete":
                with self.sql.transaction() as db:
                    if old["file_id"] is None:
                        db.execute("DELETE FROM faits_techniques WHERE id = ?", (fact_id,))   # exi_ft : en cascade
                        return None
                    db.execute("UPDATE faits_techniques SET deleted = 1 WHERE id = ?", (fact_id,))
                return fact_id
            if action == "restore":
                with self.sql.transaction() as db:
                    db.execute("UPDATE faits_techniques SET deleted = 0 WHERE id = ?", (fact_id,))
                return fact_id
            if old is not None and old["deleted"]:
                raise ValueError(f"le fait technique {old['number']} est supprimé : le rétablir avant de le modifier")
            number, description = str(number or "").strip(), " ".join(str(description or "").split())
            key = severity_of(severity)
            if not number:
                raise ValueError("le numéro du fait technique est obligatoire")
            if not description:
                raise ValueError("la description du fait technique est obligatoire")
            if key is None:
                raise ValueError(f"sévérité du fait technique non reconnue : « {severity or ''} » (Bloquant, Majeur ou "
                                 "Mineur)")
            same = [f for f in self.sql.query("SELECT id, number, deleted FROM faits_techniques")
                    if fold(f["number"]) == fold(number) and f["id"] != fact_id]
            if same:
                raise ValueError(f"le fait technique « {same[0]['number']} » existe déjà"
                                 + (" (supprimé : le rétablir)" if same[0]["deleted"] else ""))
            with self.sql.transaction() as db:
                if action == "add":
                    return db.execute("INSERT INTO faits_techniques (number, description, severity, manual) "
                                      "VALUES (?, ?, ?, 'added')", (number, description, key)).lastrowid
                # Un fait ajouté à la main le reste ; un fait venu d'un fichier devient « modifié à la main ».
                db.execute("UPDATE faits_techniques SET number = ?, description = ?, severity = ?, manual = CASE WHEN "
                           "file_id IS NULL THEN manual ELSE 'modified' END WHERE id = ?",
                           (number, description, key, fact_id))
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
                # Une association gardée n'est pas réécrite : elle garde son fichier d'origine. Celles des faits
                # supprimés à la main (que la page ne montre pas) restent pour leur rétablissement.
                db.execute("DELETE FROM exi_ft WHERE requirement_id = ? "
                           f"AND fait_id NOT IN ({', '.join('?' * len(wanted))}) "
                           "AND fait_id NOT IN (SELECT id FROM faits_techniques WHERE deleted = 1)",
                           (requirement_id, *wanted))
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
            fact = next((f for f in self.sql.query("SELECT id, number, deleted FROM faits_techniques")
                         if fold(f["number"]) == fold(number)), None)
            if fact is None:
                raise ValueError(f"fait technique inconnu : « {number} » (le créer d'abord dans la page Faits "
                                 "techniques)")
            if fact["deleted"] and action == "add":
                raise ValueError(f"le fait technique {fact['number']} est supprimé : le rétablir d'abord dans la page "
                                 "Faits techniques")
            fact_id = fact["id"]
            with self.sql.transaction() as db:
                if action == "add":
                    db.execute("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id) VALUES (?, ?)",
                               (requirement_id, fact_id))
                else:
                    db.execute("DELETE FROM exi_ft WHERE requirement_id = ? AND fait_id = ?", (requirement_id, fact_id))

    def checked(self, fact_ids):
        """Les id de `fact_ids`, sans doublon, après contrôle : ValueError pour un id qui n'est pas un fait technique
        non supprimé. Appelé avant de modifier une exigence, pour ne rien enregistrer d'une saisie refusée."""
        try:
            wanted = list(dict.fromkeys(int(i) for i in fact_ids or []))
        except (TypeError, ValueError):
            raise ValueError("faits techniques : liste d'id attendue") from None
        existing = {r["id"] for r in self.sql.query("SELECT id FROM faits_techniques WHERE deleted = 0")}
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
        """Lit un classeur de faits techniques : {"sheet", "rows" : [{number, description, severity (None si elle
        n'est pas reconnue), severity_text, requirements: [numéros], row}], "errors" : problèmes qui le font rejeter
        (classeur.blocking)}. Les quatre colonnes sont obligatoires ; un numéro, une description ou une sévérité vide,
        ou une sévérité autre que Bloquant, Majeur ou Mineur, font rejeter le classeur ; un fait sans exigence est
        accepté. ValueError quand le classeur ou son en-tête n'est pas lisible.
        Exigences : NXV_FT_REQ_001, NXV_FT_REQ_009, NXV_CONF_REQ_011."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        headers = get("headers_faits")
        table = read_table(content, headers)
        rows, seen = [], {}
        for line in table["rows"]:
            number = cell_text(line["number"]).strip()
            cited = [i.strip() for i in SEPARATORS.split(cell_text(line["requirements"])) if i.strip()]
            severity = " ".join(cell_text(line["severity"]).split())
            rows.append({"number": number, "description": " ".join(cell_text(line["description"]).split()),
                         "severity": severity_of(severity), "severity_text": severity,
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
        blank = [r["row"] for r in rows if not r["description"]]
        if blank:
            errors.append(blocking(f"colonne « {header_text(headers, 'description')} » vide",
                                   "décrire chaque fait technique", blank))
        empty = [r["row"] for r in rows if not r["severity_text"]]
        if empty:
            errors.append(blocking(f"colonne « {header_text(headers, 'severity')} » vide",
                                   "donner à chaque fait technique la sévérité Bloquant, Majeur ou Mineur", empty))
        wrong = [r for r in rows if r["severity_text"] and r["severity"] is None]
        if wrong:
            errors.append(blocking(f"colonne « {header_text(headers, 'severity')} », valeur non reconnue : "
                                   + ", ".join(dict.fromkeys(f"« {r['severity_text']} »" for r in wrong)),
                                   "Bloquant, Majeur ou Mineur", [r["row"] for r in wrong]))
        return {"sheet": table["sheet"], "rows": rows, "errors": errors}

    def manual_absent(self, rows) -> list[dict[str, Any]]:
        """Les faits saisis à la main (sans fichier) absents des lignes `rows` d'un classeur : [{id, number,
        description, severity}]. L'import de ce classeur ne les supprime qu'avec l'accord de l'utilisateur.
        Exigence : NXV_FT_REQ_008."""
        listed = {fold(r["number"]) for r in rows}
        return [{f: fact[f] for f in ("id", "number", "description", "severity")} for fact in self.to_dict()["faits"]
                if fact["file_id"] is None and fold(fact["number"]) not in listed]

    def analyse(self, content, config=None) -> dict[str, Any]:
        """Ce que l'import d'un classeur demandera : {"rows" : nombre de lignes, "manual_absent" : faits saisis à la
        main absents du classeur (voir manual_absent ; aucun pour un classeur qui sera rejeté)}.
        Exigence : NXV_FT_REQ_008."""
        data = self.read(content, config)
        return {"rows": len(data["rows"]), "manual_absent": [] if data["errors"] else self.manual_absent(data["rows"])}

    def _known(self):
        """{numéro: id} des exigences de la base, sans celles supprimées à la main (inconnues pour un import).
        Exigence : NXV_EXIG_REQ_010."""
        return {r["req_id"]: r["id"] for r in self.sql.query("SELECT id, req_id FROM requirements WHERE deleted = 0")}

    # Signature commune aux bases de fichiers : un fichier de faits techniques n'est rattaché à aucun tome.
    def load_file(self, files, requirements, content, name, tome, releases, config=None, manual_facts=None):
        """Importe un fichier de faits techniques, qui remplace la liste précédente : les autres classeurs de faits
        techniques sont retirés, avec les faits et les associations qu'ils donnaient et que celui-ci ne donne plus. Les
        faits saisis à la main absents du classeur sont supprimés si `manual_facts` vaut « delete », gardés s'il vaut
        « keep » ; sans l'un ou l'autre, l'import est refusé. ValueError, rien n'étant enregistré, quand il est
        rejeté : problème de lecture (read), exigence absente de la base, choix manquant. Renvoie {file_id, rows, ids,
        replaced, removed_facts}.
        Exigences : NXV_FT_REQ_001, NXV_FT_REQ_008, NXV_FT_REQ_009, NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_007,
        NXV_IMPORT_REQ_011."""
        files.check_requirements(requirements)
        data, known = self.read(content, config), self._known()
        cited = list(dict.fromkeys(i for r in data["rows"] for i in r["requirements"]))
        message = refusal(data["errors"]) or files.unknown_refusal([i for i in cited if i not in known])
        if message:
            raise ValueError(message)
        manual = self.manual_absent(data["rows"])
        if manual and manual_facts not in ("delete", "keep"):
            raise ValueError(f"{plural(len(manual), 'fait technique saisi', 'faits techniques saisis')} à la main et "
                             f"absent{'s' if len(manual) > 1 else ''} du classeur : "
                             + ", ".join(f["number"] for f in manual) + " — choisir de les supprimer ou de les garder")
        listed = {fold(r["number"]) for r in data["rows"]}
        removed = [f["number"] for f in self.to_dict()["faits"] if fold(f["number"]) not in listed
                   and (f["file_id"] is not None or manual_facts == "delete")]
        record = files.add(self.SLOT, name, content, releases=releases)
        try:
            with self.sql.transaction() as db:
                facts = {fold(r[1]): r[0] for r in db.execute("SELECT id, number FROM faits_techniques")}
                for row in data["rows"]:
                    fact_id = facts.get(fold(row["number"]))
                    if fact_id is None:
                        fact_id = db.execute("INSERT INTO faits_techniques (number, description, severity, file_id) "
                                             "VALUES (?, ?, ?, ?)", (row["number"], row["description"],
                                                                     row["severity"], record["id"])).lastrowid
                    else:   # un fait saisi à la main le reste (file_id vide) ; le fichier efface les autres corrections
                        db.execute("UPDATE faits_techniques SET description = ?, severity = ?, deleted = 0, "
                                   "file_id = CASE WHEN file_id IS NULL THEN NULL ELSE ? END, "
                                   "manual = CASE WHEN file_id IS NULL THEN manual END WHERE id = ?",
                                   (row["description"], row["severity"], record["id"], fact_id))
                    for i in row["requirements"]:
                        db.execute("UPDATE exi_ft SET file_id = ? WHERE requirement_id = ? AND fait_id = ? "
                                   "AND file_id IS NOT NULL", (record["id"], known[i], fact_id))
                        db.execute("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id, file_id) VALUES (?, ?, ?)",
                                   (known[i], fact_id, record["id"]))
                if manual_facts == "delete":
                    db.executemany("DELETE FROM faits_techniques WHERE id = ? AND file_id IS NULL",
                                   [(f["id"],) for f in manual])   # exi_ft : en cascade
        except Exception:
            files.remove(record["id"])
            raise
        # Après l'écriture : ce que ce fichier a repris lui appartient déjà, et ne part pas avec les anciens classeurs,
        # quel que soit leur nom ; le reste part avec eux.
        older = [r["id"] for r in files.list(slot=self.SLOT) if r["id"] != record["id"]]
        for file_id in older:
            files.remove(file_id)
        return {"file_id": record["id"], "rows": len(data["rows"]), "ids": len(cited), "replaced": older,
                "removed_facts": sorted(removed, key=fold)}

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
        tome, et aucune dans `remaining`, les numéros qu'il aura après l'import : [{id, number, description, severity,
        requirements}].
        Exigence : NXV_EXIG_REQ_008."""
        own = {r["req_id"] for r in self.sql.query(
            "SELECT q.req_id FROM requirements q JOIN list_tomes t ON t.id = q.tome_id WHERE t.name = ?", (tome,))}
        gone = own - set(remaining)
        return [{f: fact[f] for f in ("id", "number", "description", "severity", "requirements")}
                for fact in self.to_dict()["faits"]
                if not fact["deleted"] and fact["requirements"] and gone.issuperset(fact["requirements"])]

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
                        facts[key] = db.execute("INSERT INTO faits_techniques (number, description, severity, "
                                                "file_id) VALUES (?, ?, ?, ?)",
                                                (row["number"], row["description"], row["severity"],
                                                 record["id"])).lastrowid
                        done += 1
                    for i in row["requirements"]:
                        if key in facts and i in known and ((key, i) in lost or i in back):
                            done += db.execute("INSERT OR IGNORE INTO exi_ft (requirement_id, fait_id, file_id) "
                                               "VALUES (?, ?, ?)", (known[i], facts[key], record["id"])).rowcount
        return done
