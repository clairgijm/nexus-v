#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Exigences de NEXUS-V, dans la base SQL (table requirements). Seules les exigences de la release de la base
(configuration general.release) sont importées.

Une exigence appartient à un tome (lien vers la table list_tomes) ; elle vient d'un fichier d'exigences importé
(file_id : elle est retirée avec le fichier, par cascade).

Un import dans un tome qui existe déjà le remplace : le tome reçoit exactement le nouveau contenu (NXV_IMPORT_REQ_060).

Lecture d'un fichier d'exigences (read_excel) : une ligne d'en-tête, puis les colonnes repérées par leur en-tête (ID,
titre, Specification releases, Validation releases, IADT, MOC, délégation, clé, spéciale). Le fichier est la référence de
chaque exigence : un code IADT, un code MOC et une délégation (plateforme), valeurs de la configuration ; la
délégation est obligatoire. Une ligne avec une délégation vide, un code IADT ou MOC inconnu de la configuration,
plusieurs valeurs, ou un MOC que les règles IADT / MOC n'attendent pas pour l'IADT refuse le fichier ; une délégation
vers une plateforme absente de la configuration est une nouvelle plateforme, ajoutée au référentiel à l'import.
La colonne « Specification releases » donne les releases où l'exigence s'applique (seules celles de la release de la
base sont importées) ; « Validation releases » les releases où elle est testée, séparées par des virgules, et/ou
QUALIFIE. Elle donne le champ validation de l'exigence, pour la release de la base : qualified quand QUALIFIE est
écrit (seul ce point compte : les releases écrites avec lui sont celles de tests faits avant), to_qualify quand la
release de la base est dans la liste, out_of_scope sinon (cellule vide comprise : l'exigence est hors du scope de la
validation de cette release). Elle ne refuse jamais le fichier. L'import se fait en deux temps : analyse (analyse :
feuilles, exigences, exigences hors release, différences avec le tome), puis, une fois approuvé dans la page,
enregistrement du fichier et de ses exigences (import_file). Les lignes sans la release de la base (autre release, ou
aucune) sont montrées à l'utilisateur groupées par releases : elles sont ignorées à l'import (jamais forcées dans la
release de la base).
Les colonnes « Clé » et « Spéciale » (champs is_key et is_special) valent vrai quand la cellule contient « oui » (casse
ignorée), faux sinon ; elles sont facultatives : sans la colonne, le champ est faux pour toutes les exigences du fichier.
Avant l'import, l'utilisateur règle les conflits : la ligne gardée pour un numéro présent sur plusieurs lignes du
fichier, la version gardée pour un numéro déjà dans un autre tome de la base.

Une exigence peut être modifiée, ajoutée ou supprimée à la main (edit) : elle est alors marquée (manual = « added » /
« modified », deleted = 1 : montrée barrée et laissée de côté par la vérification, elle peut être rétablie). Une
exigence ajoutée à la main est rattachée au fichier de son tome (NXV_GEN_REQ_052). Un import du tome remplace toutes
les corrections à la main, sauf les exigences ajoutées à la main absentes du fichier : l'utilisateur les garde ou les
supprime (NXV_GEN_REQ_046, NXV_GEN_REQ_053).

Pour la page, les exigences sont données par tome (to_dict) :

    {"tomes": {"fct1": {"description": "...", "files": [3, 7],
                        "requirements": [{"id", "title", "releases", "iadt", "moc", "delegation", "validation",
                                          "is_key", "is_special", "file_id", "manual", "deleted"}, ...]}}}
"""
import io
import re
import time

import openpyxl
from openpyxl.styles import Font, PatternFill
from typing import Any, Optional

from donnees.classeur import cell_text, missing_columns, open_workbook
from donnees.configuration import (DEFAULT_CONFIG, OPTIONAL_HEADER_FIELDS, fold, headers_in_use, match_header, plural,
                                   uses_faits, uses_moc)
from metier.couleurs import excel
from donnees.faits_db import SEVERITY_STATES, FaitsTechniquesDatabase, fact_text, strongest
from donnees.justifs_db import JustificatifsDatabase
from donnees.plans_db import natural_key

# Champs comparés entre les exigences d'un tome et celles d'un fichier.
DIFF_FIELDS = ("title", "releases", "validation", "iadt", "moc", "delegation", "is_key", "is_special")
FLAGS = ("is_key", "is_special")   # champs vrai / faux : exigence clé, exigence spéciale
YES = "oui"   # la valeur d'une cellule qui met un de ces champs à vrai ; toute autre valeur (vide comprise) : faux
QUALIFIED = "QUALIFIE"   # valeur de « Validation releases » : l'exigence est qualifiée
# Validation d'une exigence dans la release de la base (champ validation), et son libellé.
VALIDATION_STATES = {"to_qualify": "à qualifier", "qualified": "qualifiée", "out_of_scope": "hors scope"}


def effective_validation(r):
    """Validation qui compte pour la vérification, les statistiques et les rapports : une exigence à qualifier
    associée à au moins un fait technique (« facts ») est hors scope ; sinon sa validation enregistrée (fichier ou
    saisie). La validation enregistrée ne change pas : retirer le dernier fait la rend ; une exigence déjà qualifiée
    le reste.
    Exigences : NXV_FT_REQ_006, NXV_FT_REQ_007."""
    if r.get("validation") == "to_qualify" and r.get("facts"):
        return "out_of_scope"
    return r.get("validation")
def write_sheet(workbook, title, rows):
    """Ajoute au classeur une feuille de rapport : ligne d'en-tête en gras et figée, chaque colonne aussi large que sa
    plus longue valeur (de 12 à 60). Renvoie la feuille.
    Exigences : NXV_EXPORT_REQ_003, NXV_EXPORT_REQ_004, NXV_EXPORT_REQ_008."""
    ws = workbook.create_sheet(title)
    for row in rows:
        ws.append(row)
        # Un texte reste un texte : « =1+1 » ne devient pas une formule, ni dans le fichier (data_type), ni quand la
        # cellule est modifiée dans Excel (quotePrefix, l'apostrophe devant la valeur) : NXV_EXPORT_REQ_008.
        for col, value in enumerate(row, 1):
            if isinstance(value, str) and value.startswith(("=", "+", "-", "@")):
                cell = ws.cell(ws.max_row, col)
                cell.data_type, cell.quotePrefix = "s", True
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "A2"
    for col, column in enumerate(ws.columns):
        ws.column_dimensions[column[0].column_letter].width = min(
            60, max(12, *(len(str(row[col] if row[col] is not None else "")) + 2 for row in rows)))
    return ws


def sheet_title(name, taken):
    """Nom de feuille Excel tiré de `name` : sans les caractères interdits ([ ] : * ? / et la barre oblique inverse),
    31 caractères au plus, distinct (sans tenir compte de la casse) des noms de `taken`, auquel il est ajouté."""
    base = re.sub(r"[\[\]:*?/\\]", "_", name).strip("'") or "Feuille"
    title, n = base[:31], 2
    while title.casefold() in taken:
        suffix = f" ({n})"
        title, n = base[:31 - len(suffix)] + suffix, n + 1
    taken.add(title.casefold())
    return title


NO_DELEGATION = "Sans délégation"   # feuille de l'export par plateforme des exigences sans délégation
# Lignes de l'export par plateforme : l'état dont les exigences hors scope (orange clair) et qualifiées (vert clair)
# prennent la couleur, comme les lignes de la page Exigences (--row-scope-bg, --row-qualified-bg).
# Exigence : NXV_EXPORT_REQ_003.
EXPORT_ROW_STATES = {"out_of_scope": "partial", "qualified": "qualified"}


# Référence d'une exigence : (champ, table, colonne de la valeur).
REFERENCE = (("iadt", "list_iadt", "code"), ("moc", "list_moc", "code"), ("delegation", "list_plateformes", "name"))


class RequirementsDatabase:
    """Exigences, par tome, dans la base SQL.

    Une exigence est un dict : id (str), title (str), releases (liste de str), iadt, moc, delegation (str),
    validation (str), is_key, is_special (bool), file_id (int ou None : numéro du fichier importé d'où elle vient).
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014.
    """

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql
        self.path = sql.path

    # ------------------------------------------------------------------ #
    # Lecture / écriture
    # ------------------------------------------------------------------ #

    @staticmethod
    def _clean(req, file_id=None) -> dict[str, Any]:
        """Copie validée d'une exigence."""
        req_id = str(req.get("id") or "").strip()
        if not req_id:
            raise ValueError("exigence sans ID")
        releases = req.get("releases") or []
        # La page peut envoyer les releases en un texte « A, B » ou en liste.
        if isinstance(releases, str):
            releases = releases.split(",")
        return {
            "id": req_id,
            "title": str(req.get("title") or "").strip(),
            "releases": list(dict.fromkeys(str(r).strip().upper() for r in releases if str(r).strip())),
            # Validation dans la release de la base (voir validation_state).
            "validation": req.get("validation") if req.get("validation") in VALIDATION_STATES else "out_of_scope",
            **{f: str(req.get(f) or "").strip() for f, _, _ in REFERENCE},
            **{f: req.get(f) is True for f in FLAGS},
            "file_id": file_id if file_id is not None else (int(req["file_id"]) if req.get("file_id") is not None else None),
        }

    @staticmethod
    def validation_values(value, separator=","):
        """Valeurs de « Validation releases » (texte ou liste) : les releases en majuscules, dans l'ordre, puis
        QUALIFIE quand il est écrit (quels que soient sa casse et son accent).
        Exigence : NXV_IMPORT_REQ_029."""
        if isinstance(value, str):
            value = re.split(separator, value)
        values = [str(v).strip().upper() for v in value or () if str(v).strip()]
        qualified = any(fold(v) == fold(QUALIFIED) for v in values)
        return list(dict.fromkeys(v for v in values if fold(v) != fold(QUALIFIED))) + ([QUALIFIED] if qualified else [])

    @staticmethod
    def validation_state(values, release):
        """Validation d'une exigence dans `release` d'après ses « Validation releases » : qualified (QUALIFIE écrit,
        quelles que soient les releases), to_qualify (la release est dans la liste) ou out_of_scope.
        Exigences : NXV_IMPORT_REQ_023, NXV_IMPORT_REQ_030."""
        if QUALIFIED in values:
            return "qualified"
        return "to_qualify" if release and release.upper() in values else "out_of_scope"

    @staticmethod
    def _write_tome(db, tome, reqs):
        """Remplace les exigences d'un tome (dans une transaction) ; les exigences ajoutées à la main gardées à l'import
        gardent leur marque (manual).
        Exigences : NXV_GEN_REQ_046, NXV_GEN_REQ_053."""
        tome_id = db.execute("SELECT id FROM list_tomes WHERE name = ?", (tome,)).fetchone()[0]
        # Supprimées puis réécrites : les lignes des plans, STDHL et fiches qui pointaient vers elles sont retirées par
        # la cascade et reconstruites par le serveur, qui relit ces documents après un import.
        db.execute("DELETE FROM requirements WHERE tome_id = ?", (tome_id,))
        for r in reqs:
            db.execute(
                "INSERT INTO requirements (req_id, file_id, tome_id, title, iadt_id, moc_id, delegation_id, "
                "validation, is_key, is_special, manual, deleted) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r["id"], r["file_id"], tome_id, r["title"], *RequirementsDatabase._reference_ids(db, r),
                 r["validation"], *(int(r[f]) for f in FLAGS), r.get("manual"), int(bool(r.get("deleted")))))

    @staticmethod
    def _reference_ids(db, req):
        """(iadt_id, moc_id, delegation_id) de la référence d'une exigence (None pour une valeur vide ou inconnue)."""
        ids = []
        for field, table, column in REFERENCE:
            row = db.execute(f"SELECT id FROM {table} WHERE {column} = ? COLLATE NOCASE", (req.get(field) or "",)).fetchone()
            ids.append(row[0] if row else None)
        return ids

    def _requirements(self, where="", params=()) -> list[dict[str, Any]]:
        """Exigences (avec leur tome), par tome puis par numéro, dans l'ordre naturel (fct2 avant fct10).
        Exigence : NXV_GEN_REQ_008."""
        # Chaque exigence reçoit la release de la base : elle n'est pas enregistrée, toute la base travaille sur une
        # release.
        rows = self.sql.query(
            f"""SELECT t.name AS tome, r.id, r.req_id, r.title, r.file_id, r.manual, r.deleted,
                       i.code AS iadt, m.code AS moc, p.name AS delegation, r.validation,
                       r.is_key, r.is_special,
                       (SELECT COUNT(*) FROM exi_ft x JOIN faits_techniques f ON f.id = x.fait_id
                        WHERE x.requirement_id = r.id AND f.deleted = 0) AS facts
                FROM requirements r JOIN list_tomes t ON t.id = r.tome_id
                LEFT JOIN list_iadt i ON i.id = r.iadt_id LEFT JOIN list_moc m ON m.id = r.moc_id
                LEFT JOIN list_plateformes p ON p.id = r.delegation_id
                {where} ORDER BY t.id, r.id""", params)
        tome_key = {name: natural_key(name) for name in {r["tome"] for r in rows}}
        rows = sorted(rows, key=lambda r: (tome_key[r["tome"]], natural_key(r["req_id"])))

        return [{"id": r["req_id"], "title": r["title"], "releases": [self.sql.release] if self.sql.release else [],
                 "iadt": r["iadt"] or "", "moc": r["moc"] or "",
                 # La validation enregistrée ; « facts » : nombre de faits techniques associés, sans ceux
                 # supprimés à la main (voir effective_validation), 0 quand ils ne sont pas utilisés
                 # (NXV_PROCESS_REQ_007, NXV_GEN_REQ_038).
                 "validation": r["validation"], "facts": r["facts"] if self.sql.use_facts else 0,
                 "delegation": r["delegation"] or "", **{f: bool(r[f]) for f in FLAGS},
                 "file_id": r["file_id"], "manual": r["manual"], "deleted": bool(r["deleted"]),
                 "tome": r["tome"]} for r in rows]

    # ------------------------------------------------------------------ #
    # Accès
    # ------------------------------------------------------------------ #

    def tomes(self):
        """Noms des tomes qui ont des exigences, par ordre alphabétique (fct2 avant fct10).
        Exigence : NXV_GEN_REQ_008."""
        return sorted((r["name"] for r in self.sql.query(
            "SELECT name FROM list_tomes t WHERE EXISTS (SELECT 1 FROM requirements r WHERE r.tome_id = t.id)")),
            key=natural_key)

    def get(self, tome) -> Optional[dict[str, Any]]:
        """Un tome : {"description", "files", "requirements"}, ou None s'il n'a pas d'exigence."""
        found = self.to_dict(tome)["tomes"]
        return next(iter(found.values()), None)

    def to_dict(self, only=None) -> dict[str, Any]:
        """Les exigences par tome (les tomes sans exigence sont laissés de côté)."""
        result = {}
        where, params = ("WHERE t.name = ?", (only,)) if only is not None else ("", ())
        for r in self._requirements(where, params):
            tome = r.pop("tome")
            result.setdefault(tome, []).append(r)
        tomes = {}
        # Pour chaque tome : sa description (Configuration > Tomes), les fichiers importés dedans et ses exigences.
        for name, reqs in result.items():
            tomes[name] = {
                "description": self.sql.scalar("SELECT description FROM list_tomes WHERE name = ?", (name,)) or "",
                "files": [f["id"] for f in self.sql.query(
                    "SELECT f.id FROM files f JOIN list_tomes t ON t.id = f.tome_id "
                    "WHERE f.source = 'requirements' AND t.name = ? ORDER BY f.id", (name,))],
                "requirements": reqs,
            }
        # « validation_states » : les valeurs du champ validation et leur libellé.
        return {"tomes": tomes, "validation_states": VALIDATION_STATES}

    def distribution(self, colors=None):
        """Part des exigences (non supprimées) dans chaque tome, pour la barre cumulée de la page Statistiques : [{tome,
        count, ids, percent, color}] dans l'ordre des tomes ; `ids` : ses exigences, montrées au clic ; `colors` :
        {tome: couleur} (configuration).
        Exigences : NXV_STAT_REQ_011, NXV_STAT_REQ_012."""
        # Pourcentages à une décimale, pour que les petits tomes montrent encore une part.
        by: dict[str, list[str]] = {}
        for r in self.sql.query("SELECT t.name AS tome, q.req_id FROM list_tomes t "
                                "JOIN requirements q ON q.tome_id = t.id AND q.deleted = 0 ORDER BY q.id"):
            by.setdefault(r["tome"], []).append(r["req_id"])
        rows = [{"tome": t, "count": len(by[t]), "ids": by[t]} for t in sorted(by, key=natural_key)]
        total = sum(r["count"] for r in rows)
        return [{**r, "percent": round(100 * r["count"] / total, 1) if total else 0,
                 "color": (colors or {}).get(r["tome"], "")} for r in rows]

    @staticmethod
    def _shares(rows, group, part, colors=None, order=None):
        """Barres de la page Statistiques : une par valeur de `group` (dans l'ordre des lignes), découpée par la valeur
        que `part(ligne)` donne (vide : ligne laissée de côté). [{name, total, parts: [{label, count, ids,
        percent, color}]}], `ids` étant les exigences de la part ; les parts suivent `order` (liste de libellés) quand
        il est donné, sinon de la plus grande à la plus petite ; `colors` : {libellé: couleur}.
        Exigences : NXV_STAT_REQ_011, NXV_STAT_REQ_012."""
        counts = {}
        for r in rows:
            label = part(r)
            if r[group] and label:
                counts.setdefault(r[group], {}).setdefault(label, []).append(r["id"])
        shares = []
        for name, by in counts.items():
            total = sum(len(ids) for ids in by.values())
            labels = [x for x in order if x in by] if order else sorted(by, key=lambda x: -len(by[x]))
            shares.append({"name": name, "total": total, "parts": [
                {"label": label, "count": len(by[label]), "ids": by[label],
                 "percent": round(100 * len(by[label]) / total, 1),
                 "color": (colors or {}).get(label, "")} for label in labels]})
        return shares

    def _by_platform(self):
        """Exigences non supprimées, par plateforme de délégation (ordre alphabétique, sans délégation à la fin).
        Exigence : NXV_GEN_REQ_008."""
        return sorted((r for r in self._requirements() if not r["deleted"]),
                      key=lambda r: (not r["delegation"], natural_key(r["delegation"])))

    def delegation_shares(self, colors=None):
        """Part de chaque plateforme dans les délégations des exigences (non supprimées) de chaque tome : une barre
        par tome ; `colors` : {plateforme: couleur} (configuration).
        Exigence : NXV_STAT_REQ_011."""
        rows = [r for r in self._requirements() if not r["deleted"]]
        return self._shares(rows, "tome", lambda r: r["delegation"], colors)

    def platform_shares(self, colors=None):
        """Part de chaque tome dans les exigences (non supprimées) déléguées à chaque plateforme : une barre par
        plateforme, les plateformes et les tomes par ordre alphabétique (le même sur chaque
        ligne) ; `colors` : {tome: couleur} (configuration).
        Exigence : NXV_STAT_REQ_011."""
        return self._shares(self._by_platform(), "delegation", lambda r: r["tome"], colors,
                            order=self.sql.get("tomes"))

    def iadt_shares(self, iadt_codes, colors=None, group="delegation"):
        """IADT des exigences (non supprimées) de chaque plateforme de délégation (`group` « delegation ») ou de chaque
        tome (« tome ») : une barre chacun, dans l'ordre du référentiel : la part « Qualifiée » en vert clair, en début
        de barre, une part par code IADT pour les exigences à qualifier, puis la part « Hors scope » en gris foncé
        (champ validation, la même couleur dans toutes les vues des statistiques), quel que soit leur IADT ;
        `iadt_codes` : codes dans l'ordre de la configuration, `colors` : {code: couleur} ; les parts Qualifiée et Hors
        scope ont la couleur de leur état (couleurs.css).
        Exigence : NXV_STAT_REQ_011."""
        qualified = VALIDATION_STATES["qualified"].capitalize()
        out = VALIDATION_STATES["out_of_scope"].capitalize()
        # Les exigences viennent dans l'ordre des tomes ; par plateforme, dans l'ordre des plateformes.
        rows = self._by_platform() if group == "delegation" else [r for r in self._requirements() if not r["deleted"]]
        ended = {"qualified": qualified, "out_of_scope": out}
        codes = list(iadt_codes) + sorted({r["iadt"] for r in rows if r["iadt"]} - set(iadt_codes))
        return self._shares(rows, group, lambda r: ended.get(effective_validation(r)) or r["iadt"],
                            {**(colors or {}), qualified: "var(--st-qualified)", out: "var(--st-out-of-scope)"},
                            order=[qualified] + codes + [out])

    def export_by_platform(self, facts=None, config=None, keep=None):
        """(nom de fichier, octets) de l'export Excel des exigences par plateforme : une feuille par plateforme de
        délégation, dans l'ordre alphabétique (fct2 avant fct10), plus une feuille « Sans délégation » s'il y en a ;
        dans chaque feuille, les exigences non supprimées, par tome puis par numéro, les lignes hors scope en orange
        clair et les qualifiées en vert clair, comme dans la page. `facts` : {numéro d'exigence : [faits techniques
        {number, severity}]}, écrits « numéro (Sévérité) » dans une cellule à la couleur de la plus forte sévérité.
        `keep` : les seules exigences à exporter, {(tome, numéro)} (celles que montre le filtre de la page Exigences),
        toutes sinon. ValueError quand il n'y a aucune exigence.
        Exigences : NXV_EXPORT_REQ_002, NXV_EXPORT_REQ_003, NXV_EXPORT_REQ_007, NXV_PROCESS_REQ_007,
        NXV_FT_REQ_010."""
        rows = [r for r in self._requirements() if not r["deleted"] and (keep is None or (r["tome"], r["id"]) in keep)]
        if not rows:
            raise ValueError("aucune exigence à exporter")
        moc, with_facts = uses_moc(config), uses_faits(config)   # non utilisé : pas de colonne
        by_platform = {}
        for r in sorted(rows, key=lambda r: (natural_key(r["tome"]), natural_key(r["id"]))):
            by_platform.setdefault(r["delegation"], []).append(r)
        workbook = openpyxl.Workbook()
        if (active := workbook.active) is not None:   # la feuille vide du classeur neuf
            workbook.remove(active)
        taken = set()
        for platform in sorted(by_platform, key=lambda p: (not p, natural_key(p))):
            ws = write_sheet(workbook, sheet_title(platform or NO_DELEGATION, taken), [
                ["Exigence", "Titre", "Tome", "IADT", *(["MOC"] if moc else []), "Délégation", "Validation",
                 "Clé", "Spéciale", *(["Faits techniques"] if with_facts else [])],
                *([r["id"], r["title"], r["tome"], r["iadt"], *([r["moc"]] if moc else []), r["delegation"],
                   # La validation qui compte : hors scope tant qu'un fait technique est associé.
                   VALIDATION_STATES.get(effective_validation(r), r["validation"] or ""),
                   *(YES if r[f] else "" for f in FLAGS),
                   *([", ".join(fact_text(f) for f in (facts or {}).get(r["id"], []))] if with_facts else [])]
                  for r in by_platform[platform])])
            ws.auto_filter.ref = ws.dimensions
            for line, r in enumerate(by_platform[platform], 2):
                state = EXPORT_ROW_STATES.get(effective_validation(r))
                if state:
                    ground, ink = excel(config, state, row=True)
                    fill, font = PatternFill("solid", fgColor=ground), Font(color=ink)
                    for cell in ws[line]:
                        cell.fill, cell.font = fill, font
                # La cellule des faits techniques : la couleur de leur plus forte sévérité, par-dessus celle de la ligne.
                severity = strongest((facts or {}).get(r["id"], [])) if with_facts else None
                if severity:
                    ground, ink = excel(config, SEVERITY_STATES[severity])
                    cell = ws.cell(line, ws.max_column)
                    cell.fill, cell.font = PatternFill("solid", fgColor=ground), Font(color=ink)
        buffer = io.BytesIO()
        workbook.save(buffer)
        return f"NEXUS-V_exigences_par_plateforme_{time.strftime('%Y-%m-%d')}.xlsx", buffer.getvalue()

    def requirements(self, tomes=None) -> list[dict[str, Any]]:
        """Exigences des tomes donnés (tous par défaut), chacune avec sa clé « tome »."""
        return [r for r in self._requirements() if tomes is None or r["tome"] in tomes]

    # ------------------------------------------------------------------ #
    # Lecture d'un fichier d'exigences
    # ------------------------------------------------------------------ #

    @classmethod
    def sheet_names(cls, content):
        """Noms des feuilles d'un classeur.
        Exigence : NXV_IMPORT_REQ_018."""
        workbook = open_workbook(content)
        try:
            return workbook.sheetnames
        finally:
            workbook.close()

    @classmethod
    def read_excel(cls, content, sheet=None, config=None, rows=None) -> dict[str, Any]:
        """Lit un classeur d'exigences (octets). Renvoie {"sheets" : noms, "sheet" : feuille lue, "requirements" :
        [{id, title, releases, iadt, moc, delegation, is_key, is_special, row}], "releases" : releases nommées dans le fichier,
        "repeated" : [{id, rows: [{row, title, releases}], chosen}] numéros trouvés sur plusieurs lignes,
        "rejected_numbers" : numéros hors du format des exigences (requirement_regex), laissés de côté,
        "incomplete" : [{row, id}] lignes sans ID (id vide) ou sans titre, ignorées,
        "absent_columns" : textes des colonnes facultatives (clé, spéciale) absentes du fichier}.

        La ligne 1 est l'en-tête : elle doit contenir chaque texte attendu (configuration headers_requirements, texte
        -> champ) ; les colonnes des champs id, title, releases, validation, iadt, moc, delegation y sont
        repérées ; une autre colonne du fichier n'est pas lue. Sinon, le fichier est refusé (ValueError). La référence des lignes importées est vérifiée après le choix des
        releases (voir check_reference, dans analyse et import_file).
        Les releases sont mises en majuscules, leur séparateur est dans la configuration. Un numéro trouvé sur
        plusieurs lignes garde la ligne choisie par l'utilisateur, `rows` = {numéro: numéro de ligne} ; tant qu'elle
        n'est pas choisie, sa première ligne la remplace et son « chosen » est None. La première feuille est lue
        quand `sheet` n'est pas donnée.
        Exigences : NXV_IMPORT_REQ_013, NXV_IMPORT_REQ_014, NXV_IMPORT_REQ_020, NXV_IMPORT_REQ_024,
        NXV_IMPORT_REQ_028.
        """
        get = config.get if config is not None else DEFAULT_CONFIG.get
        # Sans MOC utilisé, la colonne MOC n'est ni recherchée ni lue.
        headers = headers_in_use(get("headers_requirements"), config)
        workbook = open_workbook(content)
        try:
            names = workbook.sheetnames
            if sheet and sheet not in names:
                raise ValueError(f"feuille « {sheet} » introuvable : {', '.join(names)}")
            name = sheet or names[0]
            # La ligne 1 est l'en-tête : les colonnes sont trouvées par leur texte (headers_requirements), pas par leur
            # position.
            first = next(workbook[name].iter_rows(max_row=1, values_only=True), ())
            cells = [cell_text(v) for v in first]
            cols, missing = match_header(cells, headers)
            absent = [m for m in missing if headers[m] in OPTIONAL_HEADER_FIELDS]
            missing = [m for m in missing if m not in absent]
            if missing:
                # L'erreur dite directement : les colonnes attendues introuvables en ligne 1 (les colonnes sont trouvées
                # par leur nom, n'importe où).
                raise ValueError(missing_columns(name, missing))
            found, releases, rejected, incomplete = {}, {}, [], []
            number_regex = re.compile(get("requirement_regex"))
            # Chaque ligne après l'en-tête ; `number` est le numéro de ligne montré à l'utilisateur (numérotation
            # Excel).
            for number, row in enumerate(workbook[name].iter_rows(min_row=2, values_only=True), start=2):
                value = lambda field: cell_text(row[cols[field]] if field in cols and cols[field] < len(row)
                                                     else None)
                req_id, title, rels, validation, iadt, moc, delegation = (
                    value(f) for f in ("id", "title", "releases", "validation", "iadt", "moc", "delegation"))
                rels = [r.strip().upper() for r in re.split(get("release_separator_regex"), rels) if r.strip()]
                releases.update(dict.fromkeys(rels))
                req_id, title = req_id.strip(), title.strip()
                # Un numéro hors du format des exigences est ignoré : les plans et les STDHL ne pourraient pas le citer.
                if req_id and not number_regex.fullmatch(req_id):
                    rejected.append(req_id)
                elif not (req_id and title):
                    # L'ID et le titre sont obligatoires ; une ligne entièrement vide n'est pas une exigence.
                    if req_id or any(t.strip() for t in (title, validation, iadt, moc, delegation)) or rels:
                        incomplete.append({"row": number, "id": req_id})
                else:
                    found.setdefault(req_id, []).append(
                        {"id": req_id, "title": title, "releases": list(dict.fromkeys(rels)),
                         "iadt": iadt.strip(), "moc": moc.strip(),
                         "delegation": delegation.strip(), "row": number,
                         **{f: fold(value(f)).strip() == YES for f in FLAGS},
                         # « Validation releases » telle qu'elle est écrite ; le champ validation est fixé par
                         # check_reference.
                         "validation_releases": cls.validation_values(validation, get("release_separator_regex"))})
            # Un numéro trouvé sur plusieurs lignes : la ligne choisie par l'utilisateur (`rows`), sinon la première
            # ligne pour l'instant, avec « chosen » à None pour que la page demande.
            rows = {str(k): int(v) for k, v in (rows or {}).items()}
            requirements, repeated = [], []
            for req_id, versions in found.items():
                chosen = next((v for v in versions if v["row"] == rows.get(req_id)), None)
                requirements.append(chosen or versions[0])
                if len(versions) > 1:
                    repeated.append({"id": req_id, "chosen": (chosen or {}).get("row"),
                                     "rows": [{f: v[f] for f in ("row", "title", "releases")} for v in versions]})
            return {"sheets": names, "sheet": name, "requirements": requirements, "releases": list(releases),
                    "rejected_numbers": list(dict.fromkeys(rejected)), "incomplete": incomplete,
                    "absent_columns": absent, "repeated": repeated}
        finally:
            workbook.close()

    @staticmethod
    def check_reference(requirements, config=None):
        """La référence de chaque exigence lue : un code IADT, un code MOC et une délégation, valeurs de la
        configuration (écrites comme là-bas), tous les trois obligatoires, le MOC parmi ceux que les règles IADT / MOC
        attendent ; son champ validation fixé pour la release de la base d'après ses « Validation releases » (jamais
        une erreur). ValueError qui liste les lignes sinon. Une délégation vers une plateforme absente de la
        configuration n'est pas une erreur : renvoie ces nouvelles plateformes, {nom: [numéros]}.
        Exigences : NXV_IMPORT_REQ_021, NXV_IMPORT_REQ_022, NXV_IMPORT_REQ_065."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        known = {"iadt": list(get("iadt") or {}), "moc": list(get("mocs") or {}), "delegation": list(get("platforms") or [])}
        names = {"iadt": "IADT", "moc": "MOC", "delegation": "délégation"}
        separator = get("code_separator_regex") or r"[,;+\s]+"
        problems, new = [], {}
        for r in requirements:
            # « Validation releases » ne refuse jamais le fichier : elle donne seulement la validation dans la release
            # de la base.
            r["validation"] = RequirementsDatabase.validation_state(r.get("validation_releases", []), get("release"))
            # Sans MOC utilisé, le MOC n'est pas contrôlé (la colonne n'est pas lue : il est vide).
            for field in ("iadt", "moc", "delegation") if uses_moc(config) else ("iadt", "delegation"):
                value = r[field]
                if not value:
                    # IADT, MOC et délégation sont obligatoires.
                    problems.append(f"ligne {r['row']} ({r['id']}) : {names[field]} vide")
                    continue
                match = next((k for k in known[field] if fold(k) == fold(value)), None)
                if match:
                    r[field] = match
                elif field == "delegation" and not re.search(r"[,;/+\n]", value):
                    # Une nouvelle plateforme : ajoutée au référentiel à l'import (un seul nom quelle que soit sa
                    # casse).
                    key = next((k for k in new if fold(k) == fold(value)), value)
                    new.setdefault(key, []).append(r["id"])
                    r[field] = key
                elif len([v for v in re.split(separator if field != "delegation" else r"[,;/+\n]+", value) if v]) > 1:
                    problems.append(f"ligne {r['row']} ({r['id']}) : plusieurs valeurs {names[field]} « {value} »")
                else:
                    problems.append(f"ligne {r['row']} ({r['id']}) : {names[field]} « {value} » absent de la configuration")
            # Les règles IADT / MOC de la configuration : le MOC doit être l'un de ceux attendus pour l'IADT, et chaque
            # IADT en a au moins un (un IADT sans règle n'accepte aucun MOC).
            if not uses_moc(config) or not r["moc"] or r["moc"] not in known["moc"] or r["iadt"] not in known["iadt"]:
                continue
            expected: list[str] = (get("iadt_moc_rules") or {}).get(r["iadt"]) or []
            if not expected:
                problems.append(f"ligne {r['row']} ({r['id']}) : aucun MOC attendu pour l'IADT « {r['iadt']} » "
                                "(Configuration > MOC : règles IADT → MOC)")
            elif r["moc"] not in expected:
                problems.append(f"ligne {r['row']} ({r['id']}) : MOC « {r['moc']} » non attendu pour l'IADT "
                                f"« {r['iadt']} » (attendu : {' ou '.join(expected)})")
        if problems:
            # Toutes les erreurs, une par ligne, après une ligne qui les compte.
            raise ValueError(f"{plural(len(problems), 'erreur')} dans la référence des exigences (IADT, MOC, délégation) : "
                             "fichier non importé\n" + "\n".join(problems))
        return new

    @staticmethod
    def filter_releases(requirements, selected):
        """(exigences gardées, groupes ignorés) pour les releases sélectionnées (None : toutes). Une release non
        sélectionnée est retirée d'une exigence. Une exigence sans aucune release sélectionnée est ignorée à l'import
        : groupée par ses releases ("" pour aucune), [{"key", "count", "requirements"}].
        Exigence : NXV_IMPORT_REQ_020."""
        if selected is None:
            return requirements, []
        # Une exigence qui a au moins une release sélectionnée est gardée avec ces seules releases ; les autres sont
        # groupées par leur liste exacte de releases (« B, C », "" pour aucune).
        chosen, kept, outside = [s.strip().upper() for s in selected], [], {}
        for r in requirements:
            releases = [x for x in r["releases"] if x in chosen]
            if releases:
                kept.append({**r, "releases": releases})
                continue
            outside.setdefault(", ".join(r["releases"]), []).append(r)
        groups = [{"key": key, "count": len(rs), "requirements": rs}
                  for key, rs in sorted(outside.items(), key=lambda g: (g[0] == "", g[0]))]
        return kept, groups

    # config : même signature que les autres analyses ; il ne sert pas ici.
    def diff(self, tome, requirements, config=None):
        """Différences entre les exigences d'un tome de la base et celles d'un fichier (voir diff_of).
        Exigence : NXV_IMPORT_REQ_060."""
        current = self.get(tome)
        return self.diff_of(current["requirements"] if current else None, requirements)

    @classmethod
    def diff_of(cls, current, requirements):
        """Différences entre les exigences `current` d'un tome (celles supprimées à la main laissées de côté) et celles
        d'un fichier : {"added" : [exigence], "updated" : [{"id", "changes": [{"field", "before", "after"}]}],
        "removed" : [exigence]}. Les valeurs sont en texte : les releases jointes, la
        validation par son libellé, clé et spéciale par « oui » ou « non ». Utilisé par la fenêtre d'import et par le rapport d'import.
        Exigence : NXV_IMPORT_REQ_060."""
        # Comparées champ par champ.
        old = {r["id"]: r for r in current or () if not r.get("deleted")}

        def value(r, f):
            v = r.get(f)
            if f == "validation":
                return VALIDATION_STATES.get(v, v or "")
            if f in FLAGS:
                return YES if v else "non"
            return ", ".join(v) if isinstance(v, list) else (v or "")

        added, updated, fresh = [], [], {}
        for r in requirements:
            fresh.setdefault(r["id"], r)
        for req_id, r in fresh.items():
            if req_id not in old:
                added.append(r)
                continue
            changes = [{"field": f, "before": value(old[req_id], f), "after": value(r, f)}
                       for f in cls.changed_fields(old[req_id], r)]
            if changes:
                updated.append({"id": req_id, "changes": changes})
        removed = [r for i, r in old.items() if i not in fresh]
        return {"added": added, "updated": updated, "removed": removed}

    def conflicts(self, requirements, tome, existing=None) -> dict[str, Any]:
        """Les exigences du fichier déjà dans un autre tome de la base : {"duplicates" : [...]}.
        Un fichier d'exigences ne porte qu'un tome : chacune refuse le fichier (refuse_other_tomes). Une exigence déjà
        dans le tome importé n'est pas un conflit : l'import la met à jour. `existing` : les
        exigences de la base (avec leur tome), lues quand elles ne sont pas données (la vérification avant import
        donne sa base en mémoire).
        Exigences : NXV_IMPORT_REQ_025, NXV_IMPORT_REQ_026."""
        # Un numéro déjà dans un autre tome de la base est un conflit ; dans le tome importé, le fichier le met à jour.
        existing = {r["id"]: r for r in (self._requirements() if existing is None else existing)}
        names = {r["id"]: r["name"] for r in self.sql.query("SELECT id, name FROM files")}
        fields = DIFF_FIELDS
        duplicates = []
        for r in requirements:
            e = existing.get(r["id"])
            if e and e["tome"].casefold() != (tome or "").casefold():
                duplicates.append({"id": r["id"], "same": all(e[f] == r[f] for f in fields),
                                   "existing": {**{f: e[f] for f in fields}, "tome": e["tome"], "file": names.get(e["file_id"], "")},
                                   "new": {f: r[f] for f in fields}})
        return {"duplicates": duplicates}

    @staticmethod
    def refuse_other_tomes(found, tome):
        """ValueError quand le fichier a des exigences déjà dans un autre tome de la base que `tome` : un fichier
        d'exigences ne porte qu'un tome.
        Exigence : NXV_IMPORT_REQ_026."""
        duplicates = found["duplicates"]
        if duplicates:
            others: list[str] = sorted({d["existing"]["tome"] for d in duplicates}, key=natural_key)
            shown = ", ".join(d["id"] for d in duplicates)
            raise ValueError(f"{plural(len(duplicates), 'exigence')} déjà dans un autre tome de la base que {tome} "
                             f"({', '.join(others)}) : {shown} — un fichier d'exigences ne porte qu'un tome : fichier "
                             "non importé")

    @staticmethod
    def resolve(requirements, found, strict):
        """Les exigences à importer, avec la ligne choisie pour un numéro répété dans le fichier ({"row" : {numéro:
        ligne du fichier}}, appliquée à la lecture par read_excel). Avec `strict`, ValueError quand une ligne reste à
        choisir.
        Exigence : NXV_IMPORT_REQ_025."""
        left = sum(r["chosen"] is None for r in found.get("repeated", ()))
        if strict and left:
            raise ValueError(f"{plural(left, 'conflit')} à régler avant l'import : choisir la ligne d'une exigence "
                             "présente plusieurs fois dans le fichier")
        return list(requirements)

    def analyse(self, content, sheet=None, tome=None, config=None, releases=None, choices=None):
        """Ce que ferait l'import d'un fichier d'exigences, pour les fenêtres d'approbation : feuilles, releases
        trouvées (avec leur nombre d'exigences), exigences gardées pour les `releases` sélectionnées (None : toutes),
        groupes d'exigences hors de celles-ci (« outside », voir filter_releases ; ignorés à l'import), conflits à
        régler et, dans un tome qui a déjà des exigences, les différences une fois les `choices` appliqués.
        Sans feuille, un classeur de plusieurs feuilles ne donne que les noms de ses feuilles (la feuille est choisie
        d'abord).
        Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_060, NXV_EXIG_REQ_008, NXV_GEN_REQ_053."""
        # Premier appel, sans feuille : un classeur de plusieurs feuilles ne renvoie que les noms de ses feuilles, la
        # page demande laquelle lire.
        if sheet is None:
            names = self.sheet_names(content)
            if len(names) > 1:
                return {"sheets": names, "sheet": None, "count": None}
        data = self.read_excel(content, sheet, config, (choices or {}).get("row"))
        # Nombre d'exigences par release nommée dans le fichier, avant le filtrage.
        counts = {x: sum(x in r["releases"] for r in data["requirements"]) for x in data["releases"]}
        reqs, outside = self.filter_releases(data["requirements"], releases)
        # Les lignes importées : une référence fausse refuse le fichier ; une nouvelle plateforme est ajoutée à
        # l'import.
        new_platforms = self.check_reference(reqs, config)
        data = {**data, "requirements": reqs, "release_counts": counts, "outside": outside,
                "new_platforms": new_platforms}
        found = self.conflicts(reqs, tome) if tome else {"duplicates": []}
        # Le tome choisi : une exigence d'un autre tome refuse le fichier (son rapport de rejet s'affiche aussitôt).
        if tome:
            self.refuse_other_tomes(found, tome)
        found["repeated"] = data["repeated"]
        resolved = self.resolve(reqs, found, False)
        current = self.get(tome) if tome else None
        # Les faits techniques que ce remplacement laisserait sans exigence : l'utilisateur décide de leur suppression.
        # Non utilisés, ils sont gardés sans rien demander.
        found["orphan_facts"] = (FaitsTechniquesDatabase(self.sql).orphans(tome, [r["id"] for r in resolved])
                                 if current and self.sql.use_facts else [])
        # Les exigences ajoutées à la main absentes du fichier : l'utilisateur les garde ou les supprime.
        found["manual_absent"] = self.manual_absent(current["requirements"] if current else None, resolved)
        return {**data, **found, "count": len(reqs),
                "tome_exists": current is not None,
                "tome_count": len([r for r in current["requirements"] if not r["deleted"]]) if current else 0,
                "diff": self.diff(tome, resolved, config) if current else None}

    def tome_files(self) -> dict[str, list[str]]:
        """{tome: noms de ses fichiers d'exigences dans la base}.
        Exigence : NXV_IMPORT_REQ_083."""
        found: dict[str, list[str]] = {}
        for r in self.sql.query("SELECT t.name AS tome, f.name FROM files f JOIN list_tomes t ON t.id = f.tome_id "
                                "WHERE f.source = 'requirements' ORDER BY f.id"):
            found.setdefault(r["tome"], []).append(r["name"])
        return found

    @staticmethod
    def name_conflict(name, tome, tome_files) -> str:
        """Le refus d'un fichier d'exigences au nom en conflit, ou "" : le nom d'un fichier d'exigences d'un autre tome.
        Les majuscules ne comptent pas (comme pour Windows). `name` : le nom tel qu'il sera enregistré
        (FileDatabase.safe_name) ; `tome_files` : tome_files().
        Exigence : NXV_IMPORT_REQ_083."""
        key, here = name.casefold(), (tome or "").casefold()
        other = next((t for t, names in tome_files.items()
                      if t.casefold() != here and any(n.casefold() == key for n in names)), None)
        if other is not None:
            return (f"un fichier d'exigences nommé « {name} » est déjà importé dans le tome {other} : renommer le "
                    "fichier, puis recommencer l'import")
        return ""

    def import_file(self, files, content, name, tome, sheet=None, config=None, releases=None, choices=None):
        """Importe un fichier d'exigences dans un tome : le fichier est enregistré (FileDatabase `files`), puis ses
        exigences ; si l'import échoue, le fichier enregistré est retiré. L'import remplace le tome et retire les
        fichiers importés auparavant dans le tome. Les exigences hors des `releases` sélectionnées sont ignorées. Les conflits
        doivent être réglés par `choices` (voir _resolve), sinon ValueError ; avec des `choices`, chaque nouvelle
        plateforme des délégations doit y être acceptée (« platforms »), et le sort des faits techniques que le
        remplacement laisse sans exigence donné (« orphan_facts » : « delete » ou « keep »), sinon ValueError ; les
        exigences ajoutées à la main absentes du fichier sont gardées, sauf celles nommées dans « manual_delete ». Renvoie
        le résumé de import_requirements, plus « removed_files », « removed_facts », « rejected » (hors release),
        « rejected_numbers » (hors format), « incomplete » (sans ID ou sans titre),
        « kept » (déjà dans la base, gardées telles quelles) et « releases » (nommées dans le fichier). Un nom de fichier
        en conflit (name_conflict) fait rejeter le fichier.
        Exigences : NXV_IMPORT_REQ_060, NXV_IMPORT_REQ_083, NXV_GEN_REQ_046, NXV_GEN_REQ_053, NXV_EXIG_REQ_008."""
        conflict = self.name_conflict(files.safe_name(name), tome, self.tome_files())
        if conflict:
            raise ValueError(conflict)
        data = self.read_excel(content, sheet, config, (choices or {}).get("row"))
        selected, outside = self.filter_releases(data["requirements"], releases)
        new_platforms = self.check_reference(selected, config)
        # Avec des choix (la page), chaque nouvelle plateforme doit avoir été acceptée par l'utilisateur
        # (choices["platforms"]) ; sans choix (verif_coherence), elles sont ajoutées.
        if choices is not None:
            accepted = {fold(p) for p in choices.get("platforms") or ()}
            refused = [p for p in new_platforms if fold(p) not in accepted]
            if refused:
                # Texte préparé à part : une f-string sur plusieurs lignes n'est acceptée que depuis Python 3.12.
                what = plural(len(refused), "nouvelle plateforme non acceptée", "nouvelles plateformes non acceptées")
                raise ValueError(f"{what} ({', '.join(refused)}) : fichier non importé ; accepter chaque nouvelle "
                                 "plateforme ou corriger la délégation dans le fichier")
        found = {**self.conflicts(selected, tome), "repeated": data["repeated"]}
        self.refuse_other_tomes(found, tome)
        reqs = self.resolve(selected, found, True)
        if not reqs:
            raise ValueError("aucune exigence à importer" + (f" dans la feuille « {data['sheet']} »" if sheet else ""))
        # Le tome avant l'import : ses fichiers deviennent inutiles après l'import.
        previous = self.get(tome)
        facts = FaitsTechniquesDatabase(self.sql)
        # Exigences ajoutées à la main absentes du fichier : gardées, sauf celles que l'utilisateur supprime.
        drop = {str(i) for i in (choices or {}).get("manual_delete") or ()}
        kept_manual = [r["id"] for r in self.manual_absent(previous["requirements"] if previous else None, reqs)
                       if r["id"] not in drop]
        orphans = (facts.orphans(tome, [r["id"] for r in reqs] + kept_manual)
                   if previous and self.sql.use_facts else [])
        fate = (choices or {}).get("orphan_facts")
        if orphans and choices is not None and fate not in ("delete", "keep"):
            raise ValueError(f"{plural(len(orphans), 'fait technique', 'faits techniques')} sans exigence après "
                             "l'import : choisir de les supprimer ou de les garder ("
                             + ", ".join(f["number"] for f in orphans) + ")")
        record = files.add("requirements", name, content, tome=tome)
        try:
            # Nouvelles plateformes des délégations : ajoutées d'abord au référentiel (couleur donnée à la lecture).
            if new_platforms:
                with self.sql.transaction() as db:
                    self.sql.ensure("platforms", list(new_platforms), db)
            with self.sql.transaction():
                summary = self.import_requirements(tome, reqs, record["id"], drop)
                if fate == "delete":
                    facts.remove([fact["id"] for fact in orphans])
        except Exception:
            files.remove(record["id"])   # rien d'importé : le fichier n'est pas gardé
            raise
        summary["removed_files"] = []
        if previous:
            # L'import rend inutiles les fichiers importés auparavant dans le tome.
            for file_id in previous["files"]:
                old = files.get(file_id)
                if file_id != record["id"] and old and files.remove(file_id):
                    summary["removed_files"].append(old["name"])
        summary["removed_facts"] = [f["number"] for f in orphans] if fate == "delete" else []
        return {**summary, "file_id": record["id"], "kept": len(selected) - len(reqs),
                "rejected": sum(g["count"] for g in outside),
                "new_platforms": list(new_platforms), "rejected_numbers": data["rejected_numbers"],
                "incomplete": data["incomplete"], "releases": data["releases"]}

    # ------------------------------------------------------------------ #
    # Enregistrement des exigences
    # ------------------------------------------------------------------ #

    def import_requirements(self, tome, requirements, file_id=None, drop=()) -> dict[str, Any]:
        """Enregistre dans un tome les exigences lues dans un fichier : le tome reçoit ces exigences, plus les
        exigences ajoutées à la main absentes du fichier, sauf celles de `drop` (voir merge). Un nouveau tome est créé
        (ajouté au référentiel). Renvoie un résumé des changements, avec « lost » : les ID dont la correction faite à
        la main est perdue.
        Exigences : NXV_IMPORT_REQ_027, NXV_GEN_REQ_046, NXV_GEN_REQ_053.
        """
        tome = str(tome or "").strip()
        if not tome:
            raise ValueError("nom de tome manquant")
        if not requirements:
            raise ValueError("aucune exigence à importer")
        with self.sql.lock:
            current = self.get(tome)
            plan = self.merge(current["requirements"] if current else None, requirements, file_id, drop)
            merged = plan["merged"]
            with self.sql.transaction() as db:
                self.sql.ensure("tomes", [tome], db)
                # Les numéros que l'utilisateur a pris à un autre tome le quittent avant l'écriture du tome (un numéro,
                # un tome).
                # Les faits techniques et les justificatifs de ces exigences sont gardés (NXV_GEN_REQ_046).
                linked = (FaitsTechniquesDatabase, JustificatifsDatabase)
                kept = [base.keep(db, tome) for base in linked]
                self._write_tome(db, tome, merged)
                for base, values in zip(linked, kept):
                    base.put_back(db, values)
            return {"tome": tome, "created": current is None,
                    "added": len(plan["added"]), "updated": len(plan["updated"]), "removed": len(plan["removed"]),
                    "lost": plan["lost"], "kept_manual": plan["kept_manual"],
                    "total": sum(not r.get("deleted") for r in merged)}

    @staticmethod
    def changed_fields(old, new):
        """Champs de DIFF_FIELDS dont la valeur diffère entre deux versions d'une exigence (listes comparées en
        texte)."""
        value = lambda r, f: ", ".join(r.get(f) or []) if isinstance(r.get(f), list) else (r.get(f) or "")
        return [f for f in DIFF_FIELDS if value(old, f) != value(new, f)]

    @staticmethod
    def manual_absent(current, requirements) -> list[dict[str, Any]]:
        """Les exigences ajoutées à la main d'un tome (`current`, None : nouveau tome) absentes des `requirements`
        d'un fichier : l'import les garde, sauf celles que l'utilisateur supprime.
        Exigence : NXV_GEN_REQ_053."""
        new = {r["id"] for r in requirements}
        return [r for r in current or () if r.get("manual") == "added" and r["id"] not in new]

    @classmethod
    def merge(cls, current, requirements, file_id=None, drop=()):
        """Ce que fait l'import de `requirements` dans un tome, sans la base : `current` les exigences du tome (None
        : un nouveau tome). Le tome devient le fichier ; les exigences ajoutées à la main absentes du fichier sont
        gardées (rattachées au fichier `file_id`), sauf celles de `drop`. Renvoie {"merged" : les exigences du tome
        après import, "added", "updated" (même ID, un champ changé : {numéro: [champs]}), "removed" : numéros,
        "lost" : les ID dont la correction à la main est perdue (modifiée, supprimée ou ajoutée à la main puis
        remplacée par le fichier), "kept_manual" : les ID ajoutés à la main gardés}.
        Utilisé par l'import et par la vérification avant import.
        Exigences : NXV_IMPORT_REQ_060, NXV_GEN_REQ_046, NXV_GEN_REQ_053."""
        new = {}
        # Chaque exigence validée ; un ID présent deux fois garde sa première ligne, comme à la lecture du fichier.
        for r in requirements:
            r = cls._clean(r, file_id)
            new.setdefault(r["id"], r)
        old = {r["id"]: r for r in current or () if not r.get("deleted")}
        drop = {str(i) for i in drop}
        kept = [{**r, "file_id": file_id} for r in cls.manual_absent(current, list(new.values()))
                if r["id"] not in drop]
        kept_ids = {r["id"] for r in kept}
        merged = list(new.values()) + kept
        removed = [i for i in old if i not in new and i not in kept_ids]
        lost = [r["id"] for r in current or () if r["id"] not in kept_ids
                and (r.get("manual") or r.get("deleted")) and not (r.get("manual") == "added" and r["id"] not in new)]
        updated = {i: cls.changed_fields(old[i], r) for i, r in new.items() if i in old}
        return {"merged": merged, "added": [i for i in new if i not in old], "removed": removed,
                "updated": {i: f for i, f in updated.items() if f}, "lost": lost, "kept_manual": sorted(kept_ids)}

    def edit(self, tome, action, old_id=None, requirement=None, config=None):
        """Modification à la main d'une exigence d'un tome (remplacée par le prochain import du tome, voir merge).

        action « add » : nouvelle exigence, rattachée au fichier d'exigences du tome (un tome sans fichier importé
        refuse l'ajout), marquée « added » ;
        action « update » : l'exigence old_id remplacée par `requirement` (son ID peut changer, son fichier est
        gardé), marquée « modified » (ou reste « added ») ;
        action « delete » : l'exigence old_id marquée supprimée (barrée, non vérifiée), même ajoutée à la main ;
        action « restore » : la marque de suppression est retirée.
        Renvoie l'exigence enregistrée (None pour une suppression). ValueError quand le changement est refusé.
        Exigences : NXV_GEN_REQ_037, NXV_GEN_REQ_045, NXV_GEN_REQ_051, NXV_GEN_REQ_052, NXV_EXIG_REQ_009,
        NXV_EXIG_REQ_010.
        """
        if action not in ("add", "update", "delete", "restore"):
            raise ValueError(f"action inconnue : {action}")
        with self.sql.lock:
            tome_id = self.sql.tome_id(tome)
            if tome_id is None:
                raise ValueError(f"tome inconnu : « {tome} »")
            existing: Optional[dict[str, Any]] = None
            if action != "add":
                found = self.sql.query("SELECT id, file_id, manual, deleted FROM requirements "
                                       "WHERE tome_id = ? AND req_id = ?", (tome_id, old_id))
                if not found:
                    raise ValueError(f"exigence introuvable dans le tome « {tome} » : {old_id}")
                row = found[0]
                existing = row
                if action == "delete":
                    with self.sql.transaction() as db:
                        # Gardée barrée, qu'elle vienne d'un fichier ou ait été ajoutée à la main : elle peut être
                        # rétablie (NXV_GEN_REQ_045).
                        db.execute("UPDATE requirements SET deleted = 1 WHERE id = ?", (row["id"],))
                    return None
                if action == "restore":
                    with self.sql.transaction() as db:
                        db.execute("UPDATE requirements SET deleted = 0 WHERE id = ?", (row["id"],))
                    return None
            if existing and existing["deleted"]:
                raise ValueError(f"l'exigence {old_id} est supprimée : la rétablir avant de la modifier")
            req = self._clean(requirement or {}, existing["file_id"] if existing else None)
            req["releases"] = [self.sql.release] if self.sql.release else []   # la release de la base
            if existing is not None:
                # Un champ de la référence non envoyé par la page garde sa valeur.
                before = self._requirements("WHERE r.id = ?", (existing["id"],))[0]
                for field in [f for f, _, _ in REFERENCE] + ["validation", *FLAGS]:
                    if field not in (requirement or {}) or (field == "validation"
                                                            and requirement[field] not in VALIDATION_STATES):
                        req[field] = before[field]
            self._check_input(req, config)
            if existing is None:
                # Rattachée au fichier d'exigences du tome : sans fichier importé, pas d'ajout (NXV_GEN_REQ_051).
                req["file_id"] = self.sql.scalar("SELECT id FROM files WHERE source = 'requirements' AND tome_id = ? "
                                                 "ORDER BY id DESC LIMIT 1", (tome_id,))
                if req["file_id"] is None:
                    raise ValueError(f"aucun fichier d'exigences importé dans le tome « {tome} » : importer le tome "
                                     "avant d'y ajouter une exigence")
            else:
                # Enregistrée sans aucun changement (releases dans n'importe quel ordre) : rien n'est écrit, pour qu'une
                # exigence importée ne devienne pas « modified ».
                current = self._requirements("WHERE r.id = ?", (existing["id"],))[0]
                if (current["id"], current["title"], sorted(current["releases"]),
                        current["iadt"], current["moc"], current["delegation"], current["validation"],
                        *(current[f] for f in FLAGS)) == \
                        (req["id"], req["title"], sorted(req["releases"]),
                         req["iadt"], req["moc"], req["delegation"], req["validation"], *(req[f] for f in FLAGS)):
                    return current
            if not req["releases"]:
                raise ValueError("une exigence doit s'appliquer à au moins une release")
            # Les releases sont choisies parmi celles de la configuration, pas saisies.
            declared = set((config.get if config is not None else DEFAULT_CONFIG.get)("releases") or {})
            unknown = [r for r in req["releases"] if r not in declared]
            if unknown:
                raise ValueError(f"{'releases inconnues' if len(unknown) > 1 else 'release inconnue'} : {', '.join(unknown)} "
                                 "(choisir parmi les releases de la configuration)")
            # Un ID nouveau ou renommé ne doit exister nulle part dans la base (un numéro, une exigence).
            if action == "add" or req["id"] != old_id:
                other = self.sql.scalar("SELECT t.name FROM requirements r JOIN list_tomes t ON t.id = r.tome_id WHERE r.req_id = ?",
                                        (req["id"],))
                if other is not None:
                    raise ValueError(f"l'exigence {req['id']} existe déjà dans le tome « {other} »")
            with self.sql.transaction() as db:
                reference = self._reference_ids(db, req)
                if existing is None:   # action « add »
                    db.execute(
                        "INSERT INTO requirements (req_id, file_id, tome_id, title, iadt_id, moc_id, delegation_id, "
                        "validation, is_key, is_special, manual) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'added')",
                        (req["id"], req["file_id"], tome_id, req["title"], *reference, req["validation"],
                         *(int(req[f]) for f in FLAGS)))
                else:
                    db.execute("UPDATE requirements SET req_id = ?, title = ?, iadt_id = ?, moc_id = ?, "
                               "delegation_id = ?, validation = ?, is_key = ?, is_special = ?, manual = ? WHERE id = ?",
                               (req["id"], req["title"], *reference, req["validation"], *(int(req[f]) for f in FLAGS),
                                "added" if existing["manual"] == "added" else "modified", existing["id"]))
            return req

    def _check_input(self, req, config=None):
        """Contrôle une exigence saisie à la main avec les règles de l'import : titre obligatoire, ID au format des
        exigences, délégation vers une plateforme de la configuration, IADT et MOC (check_reference). ValueError
        sinon. Exigence : NXV_EXIG_REQ_009."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        if not req["title"]:
            raise ValueError(f"l'exigence {req['id']} n'a pas de titre")
        if not re.fullmatch(get("requirement_regex"), req["id"]):
            raise ValueError(f"ID « {req['id']} » hors du format des exigences (Configuration > Exigences)")
        # check_reference accepte une plateforme inconnue, que l'import propose d'ajouter : pas une saisie. Il écrit les
        # valeurs comme dans la configuration (« top » devient « TOP ») : reprises dans `req`.
        checked = {**req, "row": "saisie"}
        if new := self.check_reference([checked], config):
            raise ValueError(f"plateforme {', '.join(new)} absente de la configuration")
        req.update({f: checked[f] for f, _, _ in REFERENCE})

    def linked_to_file(self, file_id):
        """Nombre d'exigences venues d'un fichier, par tome : {tome: nombre} (seulement les tomes > 0)."""
        return {r["tome"]: r["n"] for r in self.sql.query(
            "SELECT t.name AS tome, COUNT(*) AS n FROM requirements r JOIN list_tomes t ON t.id = r.tome_id "
            "WHERE r.file_id = ? GROUP BY t.id", (file_id,))}

    def remove_file(self, file_id):
        """Retire les exigences venues d'un fichier. Renvoie {tome: nombre d'exigences retirées}."""
        return self.prune_files(lambda f: f != file_id)

    def prune_files(self, keep):
        """Retire les exigences dont le file_id ne satisfait pas keep(file_id) (les exigences sans file_id sont
        gardées). Renvoie {tome: nombre retiré}."""
        with self.sql.lock:
            # Compte par tome avant la suppression, pour les messages.
            gone = [f["file_id"] for f in self.sql.query(
                "SELECT DISTINCT file_id FROM requirements WHERE file_id IS NOT NULL") if not keep(f["file_id"])]
            removed = {}
            for file_id in gone:
                for tome, n in self.linked_to_file(file_id).items():
                    removed[tome] = removed.get(tome, 0) + n
            if gone:
                with self.sql.transaction() as db:
                    db.executemany("DELETE FROM requirements WHERE file_id = ?", [(f,) for f in gone])
            return removed

    def remove_tome(self, tome):
        """Retire les exigences d'un tome (le tome reste dans le référentiel). Renvoie False s'il n'y en avait
        aucune."""
        with self.sql.transaction() as db:
            return db.execute("DELETE FROM requirements WHERE tome_id = ?", (self.sql.tome_id(tome),)).rowcount > 0
