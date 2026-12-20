#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Faits techniques de NEXUS-V : saisis à la main (un numéro et un titre), jamais importés, et associés aux exigences.

Tables (programme/nexus-v-schema.sql) : faits_techniques (id, number, title) et exi_ft, la jointure (requirement_id → requirements,
fait_id → faits_techniques, en cascade). Une exigence qui quitte la base perd ses faits techniques ; l'import d'un tome,
qui réécrit ses exigences, les garde (requirements_db : keep_facts).

Pour la page (to_dict), les exigences sont données par leur numéro :

    {"faits" : [{"id", "number", "title", "requirements" : [numéro]}], "by_requirement" : {numéro : [id de fait]}}
"""
from typing import Any

from configuration import fold, plural


class FaitsTechniquesDatabase:
    """Les faits techniques et leurs associations aux exigences, dans la base SQL.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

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
        facts = [{"id": f["id"], "number": f["number"], "title": f["title"], "requirements": by_fact.get(f["id"], [])}
                 for f in self.sql.query("SELECT id, number, title FROM faits_techniques")]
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
                db.execute("DELETE FROM exi_ft WHERE requirement_id = ?", (requirement_id,))
                db.executemany("INSERT INTO exi_ft (requirement_id, fait_id) VALUES (?, ?)",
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
