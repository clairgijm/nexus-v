#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""STDHL de NEXUS-V, dans la base SQL (tables files, stdhl_exi et fe_tests).

Quand un STDHL est importé, son contenu utile (lu dans le document Word) est enregistré ici. Il est repéré par le
numéro de son fichier (table files) ; retirer le fichier retire son contenu (cascade). À l'import, l'utilisateur
rattache le STDHL à un tome, ou à aucun : il s'applique alors à tous les tomes (un seul STDHL pour toute la
spécification).

Le nom du STDHL vient du nom de son fichier : [date]_[texte]_STDHL_[nom du STDHL]_rev[texte].docx. Les fiches (tests)
sont les paragraphes SYS_[type]_[fonctions]_[N°] ; chacune est suivie de tableaux dont l'en-tête correspond au
réglage headers_stdhl. Seuls les numéros d'exigence de la colonne « Exigences associées » sont enregistrés, chacun
avec sa fiche (le test demandé) ; la vérification s'assure ensuite que chaque test demandé couvre l'exigence dans les
fiches.

Un tableau sans les colonnes attendues est laissé de côté sans arrêter la lecture ; le fichier n'est refusé que si
aucun tableau n'a un en-tête correct. Les anomalies du document (nom de fichier, tableau sans fiche, tableau laissé
de côté, aucun numéro d'exigence reconnu) sont enregistrées avec lui et montrées dans la page STDHL.

Pour la page (to_dict) :

    {"stdhl": {"12": {"file_id": 12, "name": "...docx", "releases": ["A"],
                      "tome": "fct1" (None : tous les tomes),
                      "rows": [{"requirements": [ID], "test": fiche SYS_}, ...] (une ligne par exigence et test),
                      "issues": [texte]}}}
"""
import re
from typing import Any, Optional

from configuration import DEFAULT_CONFIG, fold, header_column, header_text, match_header, plural, table_left_out
from file_database import FileDatabase, WordDocument


def found(match: Any) -> str:
    """Texte reconnu par une expression réglée : son groupe 1 s'il en a un, sinon toute la correspondance."""
    return (match[1] if match.re.groups else match[0]).strip()


# Formats de STDHL reconnus à l'import, gardés dans files.format : 1 = tableaux (un STDHL par tome), 2 = un document en
# texte.
FORMATS = {1: "par tome", 2: "unique"}


def unique(values):
    """Valeurs non vides sans doublon, dans leur ordre."""
    return list(dict.fromkeys(v for v in values if v))


class StdhlDatabase:
    """Contenu des documents STDHL, dans la base SQL.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql
        self.path = sql.path

    # ------------------------------------------------------------------ #
    # Lecture d'un document STDHL
    # ------------------------------------------------------------------ #

    @staticmethod
    def _settings(config):
        """En-têtes attendus et format des numéros d'exigence, d'après une configuration (valeurs par défaut sans
        elle)."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        return get("headers_stdhl"), re.compile(get("requirement_regex"))

    @staticmethod
    def _find_header(grid, headers) -> Optional[tuple[int, list[str]]]:
        """(colonne des exigences, [textes attendus manquants]) de l'en-tête d'un tableau, toujours sa première
        ligne, ou None. Un tableau STDHL est reconnu à l'en-tête de sa colonne des exigences."""
        text = header_text(headers, "requirements")
        cells = grid[0] if grid else []
        # Seule la colonne des exigences identifie un tableau STDHL ; les autres colonnes attendues sont ensuite
        # vérifiées, et un tableau à qui il en manque une est signalé et laissé de côté.
        if header_column(cells, text) is not None:
            cols, missing = match_header(cells, headers)
            return cols["requirements"], missing
        return None

    @classmethod
    def read_docx(cls, content, file_name, config=None) -> dict[str, Any]:
        """Lit un STDHL (octets .docx). Renvoie {"rows": [{fiche, requirements: [ID]}], "skipped" :
        tableaux laissés de côté, "issues" : anomalies du document}. Une ligne est la cellule d'un tableau sous
        l'en-tête des exigences ; sa fiche (le test) est la dernière fiche de test SYS_ avant le tableau. Les
        tableaux sont numérotés au premier niveau.
        Exigence : NXV_IMPORT_REQ_037."""
        headers, regex = cls._settings(config)
        get = config.get if config is not None else DEFAULT_CONFIG.get
        fiche_regex = re.compile(get("fiche_regex"))
        rows, skipped, orphans = [], [], []
        tables = 0   # tableaux à l'en-tête correct, quel que soit le contenu de leurs cellules
        fiche = ""
        # Le document est parcouru dans l'ordre de lecture : un paragraphe qui correspond à fiche_regex ouvre une fiche
        # (le test), et chaque tableau qui suit appartient à cette fiche jusqu'à la suivante.
        for kind, number, value in WordDocument(content).blocks():
            if kind == "p":
                if m := fiche_regex.search(value):
                    fiche = found(m)
                continue
            header = cls._find_header(value, headers)
            if header is None:
                continue
            col, missing = header
            if missing:
                skipped.append(table_left_out(number, missing))
                continue
            tables += 1
            # Un tableau valide avant toute fiche : ses exigences sont gardées, sans test, et le document est signalé.
            if not fiche:
                orphans.append(number)
            # Chaque ligne du tableau sous l'en-tête : les numéros d'exigence trouvés dans sa cellule des exigences.
            for cells in value[1:]:
                ids = unique(regex.findall(cells[col])) if col < len(cells) else []
                if ids:
                    rows.append({"fiche": fiche, "requirements": ids})
        label = header_text(headers, "requirements")
        # Anomalies du document, gardées avec lui et montrées dans la page STDHL : tableaux laissés de côté, tableaux
        # sans fiche, aucun numéro d'exigence.
        issues = skipped + [f"tableau {t} « {label} » sans fiche SYS_ avant lui" for t in orphans] \
            + ([f"aucun numéro d'exigence reconnu dans {'les ' + str(tables) + ' tableaux' if tables > 1 else 'le tableau'}"
                f" : vérifier la colonne « {label} » et le format des numéros (Configuration)"] if tables and not rows else [])
        if not tables:
            # Aucun tableau STDHL : le document est peut-être un STDHL de format 2 (tous les STDHL en un document, en
            # texte).
            single = cls.read_single(content, file_name, config)
            if single["tables"]:
                return single
        return {"rows": rows, "tables": tables, "skipped": skipped, "issues": issues, "format": FORMATS[1], "gaps": []}

    @classmethod
    def _readable(cls, content, file_name, config=None) -> dict[str, Any]:
        """Contenu d'un STDHL importable : refusé (ValueError) quand aucun tableau n'a un en-tête correct et qu'aucun
        test du format 2 n'est trouvé, ou quand un test du format 2 a une exigence dans une seule de ses deux parties
        (liste et test cases), sauf avec le réglage stdhl2_skip_gaps (l'écart est alors seulement signalé). Des tableaux
        sans aucun numéro d'exigence reconnu sont une anomalie du document, pas un refus. Un STDHL s'applique à la release de la base : l'applicabilité de ses tests n'est pas lue.
        Exigence : NXV_IMPORT_REQ_059."""
        data = cls.read_docx(content, file_name, config)
        if not data["tables"]:
            raise ValueError("aucun tableau STDHL valide (format par tome) ni test du format unique trouvé (voir "
                             "Configuration > STDHL) : fichier non importé")
        refusals = [
            f"test {g['test']} : {g['requirement']} " + ("citée dans les test cases mais absente des exigences associées"
                                                         if g["side"] == "test case" else
                                                         "dans les exigences associées mais citée dans aucun test case")
            for g in data["gaps"]]
        skip_gaps = bool((config.get if config is not None else DEFAULT_CONFIG.get)("stdhl2_skip_gaps"))
        if refusals and not skip_gaps:
            raise ValueError(" ; ".join(refusals) + " : fichier non importé")
        return data

    @classmethod
    def read_single(cls, content, file_name, config=None):
        """Un STDHL de format 2 (« unique ») sous la forme de read_docx : une ligne par test et exigence, "tables"
        étant le nombre de tests. La couverture d'un test est l'ensemble des exigences de ses test cases ; sa liste «
        Exigences associées » doit contenir exactement celles-là : une exigence dans une seule des deux parties
        refuse le fichier ("gaps" : [{test, requirement, side « liste » ou « test case »}]). Un nom de test répété, un
        test sans exigence sont des anomalies du document ("issues"). Le STDHL s'applique à la release de la base.
        Exigences : NXV_IMPORT_REQ_037, NXV_IMPORT_REQ_042."""
        data = cls.read_text_format(content, file_name, config)
        tests, rows, issues, gaps = data["tests"], [], [], []
        names = [t["name"] for t in tests]
        issues += [f"test {n} présent {names.count(n)} fois" for n in sorted({n for n in names if names.count(n) > 1})]
        for t in tests:
            covered = unique(i for c in t["cases"] for i in c["requirements"])
            listed = t["listed"]
            if not covered and not listed:
                issues.append(f"test {t['name']} : aucune exigence")
            gaps += [{"test": t["name"], "requirement": i, "side": "test case"} for i in covered if i not in listed]
            gaps += [{"test": t["name"], "requirement": i, "side": "liste"} for i in listed if i not in covered]
            rows += [{"fiche": t["name"], "requirements": [i]} for i in covered]
        return {"rows": rows, "tables": len(tests), "skipped": [], "issues": issues,
                "format": FORMATS[2], "gaps": gaps,
                "cases": sum(len(t["cases"]) for t in tests),
                # Les test cases demandés, par leur nom complet : un autre, dans les résultats, est importé et signalé.
                "test_cases": list(dict.fromkeys((t["name"], c["name"]) for t in tests for c in t["cases"]))}

    @classmethod
    # Même signature que read_docx : file_name ne sert pas pour ce format.
    def read_text_format(cls, content, file_name, config=None):
        """Lit un STDHL de format 2 (sans tableau STDHL) : ses tests, tels qu'ils sont écrits (voir read_single). Un
        test est un titre « <nom> : <titre> » (stdhl2_test_regex ; une ligne qui commence par un numéro d'exigence
        n'est jamais un test ; la table des matières, styles TM* / TOC*, est laissée de côté). Viennent ensuite des
        parties étiquetées : la liste de ses exigences associées (stdhl2_requirements_label, puis les éléments de
        liste qui suivent : la fin de la liste la termine), puis ses test cases (stdhl2_test_case_regex), dont les
        phases citent des exigences. Renvoie {"tests": [{name, listed: [numéros], cases: [{name, requirements}]}]}.
        L'applicabilité d'un test n'est pas lue : le STDHL s'applique à la release de la base.
        Exigence : NXV_IMPORT_REQ_037."""
        _, regex = cls._settings(config)
        get = config.get if config is not None else DEFAULT_CONFIG.get
        test_regex = re.compile(get("stdhl2_test_regex"))
        case_regex = re.compile(get("stdhl2_test_case_regex"))
        requirements_label = fold(get("stdhl2_requirements_label"))
        tests, part = [], None   # part : "list" dans les exigences associées, "case" dans un test case, None ailleurs
        for style, text, item in WordDocument(content).paragraphs():
            if not text.strip() or style.upper().startswith(("TM", "TOC")):
                continue
            if part == "list" and not item:
                part = None   # la fin de la liste termine les exigences associées
            starts_with_number = (m := regex.search(text)) is not None and not text[:m.start()].strip()
            if not starts_with_number and (t := test_regex.search(text)):
                tests.append({"name": found(t), "listed": [], "cases": []})
                part = None
                continue
            if not tests:
                continue   # avant le premier test : introduction du document
            test = tests[-1]
            label, _, value = text.partition(":")
            label = fold(label)
            if label == requirements_label:
                part = "list"
                test["listed"] += regex.findall(value)
            elif case_regex.search(text):
                test["cases"].append({"name": text.strip(), "requirements": regex.findall(text)})
                part = "case"
            elif part == "list":
                test["listed"] += regex.findall(text)
            elif part == "case":
                test["cases"][-1]["requirements"] += regex.findall(text)
        for t in tests:
            t["listed"] = unique(t["listed"])
            for c in t["cases"]:
                c["requirements"] = unique(c["requirements"])
        return {"tests": tests}

    @classmethod
    def analyse(cls, content, file_name, config=None):
        """Ce que ferait l'import d'un STDHL. Refusé (ValueError) quand il est illisible ou sans tableau valide.
        Exigences : NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_041, NXV_IMPORT_REQ_042."""
        data = cls._readable(content, file_name, config)
        return {"tables": data["tables"], "rows": len(data["rows"]), "skipped": data["skipped"],
                "issues": data["issues"], "format": data["format"], "gaps": data["gaps"]}

    # ------------------------------------------------------------------ #
    # Enregistrement
    # ------------------------------------------------------------------ #

    @staticmethod
    def _write(db, file_id, data):
        """Remplace le contenu enregistré d'un STDHL (dans une transaction) : une ligne de stdhl_exi par exigence
        qu'il cite et test (fiche SYS_) qu'il demande pour elle, le test pris dans le référentiel fe_tests. Un numéro
        absent des exigences de la base n'est pas enregistré : c'est une anomalie du document. Une ligne supprimée
        par l'utilisateur (page STDHL) reste supprimée quand le fichier est relu.
        Exigence : NXV_IMPORT_REQ_038."""
        from nexus_db import test_id as test_of
        deleted = {f"{r[0] or ''}|{r[1]}" for r in db.execute(
            "SELECT t.name, q.req_id FROM stdhl_exi x JOIN requirements q ON q.id = x.requirement_id "
            "LEFT JOIN fe_tests t ON t.id = x.test_id WHERE x.file_id = ? AND x.deleted = 1", (file_id,))}
        # Les lignes ajoutées à la main restent : elles ne viennent pas du document. Leur test est relevé par son nom :
        # un test que plus rien ne cite est retiré par les déclencheurs pendant la relecture, et revient avec un autre
        # id (NXV_IMPORT_REQ_012).
        manual = db.execute("SELECT x.requirement_id, t.name, x.deleted FROM stdhl_exi x "
                            "LEFT JOIN fe_tests t ON t.id = x.test_id WHERE x.file_id = ? AND x.manual = 1",
                            (file_id,)).fetchall()
        db.execute("DELETE FROM stdhl_exi WHERE file_id = ?", (file_id,))
        # Numéro d'exigence -> id, du tome du STDHL s'il en a un, de toute la base sinon : un numéro d'un autre tome
        # n'est pas enregistré.
        tome_id = db.execute("SELECT tome_id FROM files WHERE id = ?", (file_id,)).fetchone()[0]
        known = {r[0]: r[1] for r in db.execute(
            "SELECT req_id, id FROM requirements" + (" WHERE tome_id = ?" if tome_id is not None else ""),
            (tome_id,) if tome_id is not None else ())}
        unknown = []
        for r in data["rows"]:
            for number in r["requirements"]:
                if number in known:
                    # Le test de la ligne dans le référentiel fe_tests (ajouté s'il est nouveau) ; une ligne sans fiche
                    # n'a pas de test.
                    # La même exigence et le même test peuvent être cités sur plusieurs lignes : enregistrés une fois
                    # (UNIQUE ne couvre pas un test NULL, d'où la vérification).
                    test = test_of(db, r["fiche"]) if r["fiche"] else None
                    if not db.execute("SELECT 1 FROM stdhl_exi WHERE file_id = ? AND requirement_id = ? "
                                      "AND test_id IS ?", (file_id, known[number], test)).fetchone():
                        key = f"{r['fiche']}|{number}"   # supprimée par l'utilisateur : reste supprimée
                        db.execute("INSERT INTO stdhl_exi (file_id, requirement_id, test_id, deleted) VALUES (?, ?, ?, ?)",
                                   (file_id, known[number], test, int(key in deleted)))
                elif number not in unknown:
                    unknown.append(number)
        for requirement_id, name, gone in manual:
            test = test_of(db, name) if name else None
            if not db.execute("SELECT 1 FROM stdhl_exi WHERE file_id = ? AND requirement_id = ? AND test_id IS ?",
                              (file_id, requirement_id, test)).fetchone():
                db.execute("INSERT INTO stdhl_exi (file_id, requirement_id, test_id, deleted, manual) "
                           "VALUES (?, ?, ?, ?, 1)", (file_id, requirement_id, test, gone))
        issues = data["issues"] + ([plural(len(unknown), "numéro d'exigence absent de la base, non enregistré",
                                           "numéros d'exigence absents de la base, non enregistrés")
                                    + " : " + ", ".join(unknown)] if unknown else [])
        # Les test cases demandés par un STDHL « unique », dans le référentiel fe_test_case (ajoutés s'ils sont
        # nouveaux).
        db.execute("DELETE FROM stdhl_test_case WHERE file_id = ?", (file_id,))
        for test, case in data.get("test_cases", []):
            test = test_of(db, test)
            db.execute("INSERT OR IGNORE INTO fe_test_case (test_id, test_case) VALUES (?, ?)", (test, case))
            db.execute("INSERT OR IGNORE INTO stdhl_test_case (file_id, test_case_id) SELECT ?, id FROM fe_test_case "
                       "WHERE test_id = ? AND test_case = ?", (file_id, test, case))
        # Les anomalies et le format sont gardés sur la ligne du fichier : la page STDHL les montre.
        db.execute("UPDATE files SET issues = ?, format = ? WHERE id = ?",
                   ("\n".join(issues), data.get("format", ""), file_id))

    # Signature commune aux bases de fichiers : un STDHL n'est rattaché à aucun tome.
    def load_file(self, files, requirements, content, name, tome, releases, config=None):
        """Importe un STDHL. Il n'est rattaché à aucun tome (`tome` est ignoré) : il vaut pour toutes les exigences
        qu'il cite. Le fichier est enregistré, puis son contenu (le fichier est retiré en cas d'échec) ; un fichier
        STDHL de même nom est remplacé. Un STDHL « unique » dont les exigences associées et les test cases ne correspondent pas
        est refusé (voir _readable).
        Exigences : NXV_IMPORT_REQ_038, NXV_IMPORT_REQ_041, NXV_IMPORT_REQ_042."""
        files.check_requirements(requirements)
        tome = None   # un STDHL n'est rattaché à aucun tome : ce sont ses exigences qui le relient aux tomes
        data = self._readable(content, name, config)
        get = config.get if config is not None else DEFAULT_CONFIG.get
        # Un numéro qui n'est pas une exigence de son tome (de la base sans tome) rend le STDHL inutilisable : refusé.
        # Avec stdhl_skip_unknown (les deux formats), l'exigence inconnue est seulement signalée, et non importée.
        known = {r["id"] for r in requirements.requirements([tome] if tome else None) if not r["deleted"]}
        unknown = list(dict.fromkeys(i for row in data["rows"] for i in row["requirements"] if i not in known))
        if unknown and get("stdhl_skip_unknown"):
            data = self._without(data, unknown, f"{plural(len(unknown), 'exigence inconnue', 'exigences inconnues')} de "
                                                f"la base, non importée{'s' if len(unknown) > 1 else ''} : "
                                                + ", ".join(unknown))
        elif (message := FileDatabase.unknown_refusal(unknown, tome)) is not None:
            raise ValueError(message)
        # Un STDHL ne spécifie que les exigences de la plateforme de niveau système : une exigence déléguée à une autre
        # plateforme le refuse (les deux formats), sauf avec stdhl_skip_other_platform (signalée, et non importée).
        # Sans plateforme de niveau système réglée, le STDHL n'est pas importé.
        system = (config.get("system_platform") if config is not None else "") or ""
        if config is not None and not system:
            raise ValueError("plateforme de niveau système non réglée (Configuration > Général) : "
                             "fichier non importé")
        elsewhere = []
        if system:
            delegation = {r["id"]: r.get("delegation") or "" for r in requirements.requirements() if not r["deleted"]}
            elsewhere = self.other_platform(data, delegation, system)
            if elsewhere and get("stdhl_skip_other_platform"):
                data = self._without(data, elsewhere, self.other_platform_issue(elsewhere, system))
            elif elsewhere:
                raise ValueError(f"{plural(len(elsewhere), 'exigence')} déléguée{'s' if len(elsewhere) > 1 else ''} à "
                                 f"une autre plateforme que {system} : " + ", ".join(elsewhere)
                                 + " : fichier non importé")
        # Une exigence peut être spécifiée dans plusieurs STDHL : rien n'est signalé, les tests demandés par chacun
        # s'additionnent.
        # La copie est enregistrée d'abord : si l'écriture du contenu échoue, la copie est retirée, rien ne reste à
        # moitié importé.
        record = files.add("stdhl", name, content, tome=tome, releases=releases)
        try:
            with self.sql.transaction() as db:
                self._write(db, record["id"], data)
        except Exception:
            files.remove(record["id"])
            raise
        return {"file_id": record["id"], "rows": len(data["rows"]), "skipped": data["skipped"], "ignored": len(unknown),
                "other_platform": len(elsewhere), "format": data["format"], "replaced": files.remove_older(record)}

    @staticmethod
    def other_platform(data, delegation, system):
        """Les exigences citées par le contenu `data` qui sont déléguées à une autre plateforme que `system` (casse
        ignorée), d'après `delegation` ({numéro: plateforme}).
        Exigence : NXV_IMPORT_REQ_041."""
        return list(dict.fromkeys(i for row in data["rows"] for i in row["requirements"]
                                  if i in delegation and delegation[i].casefold() != system.casefold()))

    @staticmethod
    def other_platform_issue(ids, system):
        """L'anomalie notée pour des exigences d'une autre plateforme laissées de côté (stdhl_skip_other_platform).
        Exigences : NXV_IMPORT_REQ_041, NXV_CONF_REQ_012."""
        return (f"{plural(len(ids), 'exigence')} déléguée{'s' if len(ids) > 1 else ''} à une autre plateforme que "
                f"{system}, non importée{'s' if len(ids) > 1 else ''} : " + ", ".join(ids))

    @staticmethod
    def _without(data, ids, issue):
        """Le contenu `data` sans les exigences `ids` (une ligne qui n'en cite plus aucune disparaît), avec l'anomalie
        `issue` qui les nomme : la page STDHL la montre."""
        drop = set(ids)
        rows = [{**r, "requirements": [i for i in r["requirements"] if i not in drop]} for r in data["rows"]]
        return {**data, "rows": [r for r in rows if r["requirements"]], "issues": data["issues"] + [issue]}

    def read_missing(self, files, config=None, again=False):
        """Lit et enregistre le contenu des fichiers STDHL qui n'en ont pas encore, et de tous avec `again` (réglages
        de lecture, plans ou exigences changés). Renvoie les noms lus ; les fichiers illisibles sont laissés tels
        quels.
        Exigences : NXV_IMPORT_REQ_012, NXV_IMPORT_REQ_064."""
        # Un STDHL sans aucune ligne enregistrée n'a jamais été lu (ou ses lignes ont été vidées) : il est relu.
        stored = {r["file_id"] for r in self.sql.query("SELECT DISTINCT file_id FROM stdhl_exi")}   # déjà lus
        done = []
        for record in files.list(slot="stdhl"):
            if record["id"] not in stored or again:
                try:
                    data = self.read_docx(files.content(record["id"]) or b"", record["name"], config)
                except ValueError:
                    continue
                # Le fichier reste importé ; une exigence qui a quitté la base (tome retiré, exigence supprimée à la
                # main) ou qui est passée à une autre plateforme est laissée de côté et listée dans les anomalies, que
                # l'option stdhl_skip_other_platform soit cochée ou non (NXV_IMPORT_REQ_064).
                delegation = {r["req_id"]: r["platform"] or "" for r in self.sql.query(
                    "SELECT q.req_id, l.name AS platform FROM requirements q JOIN list_tomes t ON t.id = q.tome_id "
                    "LEFT JOIN list_plateformes l ON l.id = q.delegation_id WHERE q.deleted = 0"
                    + (" AND t.name = ?" if record["tome"] else ""), (record["tome"],) if record["tome"] else ())}
                if gone := list(dict.fromkeys(i for row in data["rows"] for i in row["requirements"]
                                              if i not in delegation)):
                    data = self._without(data, gone, FileDatabase.absent_issue(gone))
                system = (config.get("system_platform") if config is not None else "") or ""
                if system and (elsewhere := self.other_platform(data, delegation, system)):
                    data = self._without(data, elsewhere, self.other_platform_issue(elsewhere, system))
                with self.sql.transaction() as db:
                    self._write(db, record["id"], data)
                done.append(record["name"])
        return done

    # ------------------------------------------------------------------ #
    # Accès
    # ------------------------------------------------------------------ #

    def documents(self, with_deleted=False) -> list[dict[str, Any]]:
        """Les documents STDHL avec leur tome (None : tous les tomes), leurs lignes et leurs anomalies. Les lignes
        supprimées par l'utilisateur sont laissées de côté, sauf avec `with_deleted` (page STDHL : montrées barrées,
        "deleted" vrai)."""
        heads = self.sql.query("SELECT f.id AS file_id, f.name, f.issues, t.name AS tome FROM files f "
                               "LEFT JOIN list_tomes t ON t.id = f.tome_id WHERE f.source = 'stdhl' ORDER BY f.id")
        rows, releases = {}, self.sql.file_releases()
        # Une ligne par exigence et test demandé, dans l'ordre du document.
        for r in self.sql.query("SELECT x.file_id, q.req_id, t.name AS test, x.deleted, x.manual FROM stdhl_exi x "
                                "JOIN requirements q ON q.id = x.requirement_id LEFT JOIN fe_tests t ON t.id = x.test_id "
                                f"{'' if with_deleted else 'WHERE x.deleted = 0 '}ORDER BY x.file_id, x.id"):
            # Les lignes d'un fichier supprimé entre-temps sont ignorées grâce aux en-têtes ci-dessous.
            rows.setdefault(r["file_id"], []).append({"requirements": [r["req_id"]], "test": r["test"] or "",
                                                     "deleted": bool(r["deleted"]), "manual": bool(r["manual"])})
        return [{"file_id": h["file_id"], "name": h["name"], "releases": releases.get(h["file_id"], []),
                 "tome": h["tome"], "rows": rows.get(h["file_id"], []),
                 "issues": [i for i in h["issues"].split("\n") if i]} for h in heads]

    def to_dict(self) -> dict[str, Any]:
        """Les STDHL par numéro de fichier, pour la page."""
        return {"stdhl": {str(d["file_id"]): d for d in self.documents(with_deleted=True)}}

    def marks(self):
        """Les changements faits à la main dans les STDHL (lignes ajoutées, lignes supprimées), par numéro d'exigence
        et nom de test : [(file_id, numéro, test, ajoutée, supprimée)]. Un import d'exigences recrée les exigences (les
        lignes qui les citent partent en cascade) : ces changements sont mis de côté avant, puis remis (restore_marks).
        Exigence : NXV_STDHL_REQ_004."""
        return [(r["file_id"], r["req_id"], r["test"], r["manual"], r["deleted"]) for r in self.sql.query(
            "SELECT x.file_id, q.req_id, COALESCE(t.name, '') AS test, x.manual, x.deleted FROM stdhl_exi x "
            "JOIN requirements q ON q.id = x.requirement_id LEFT JOIN fe_tests t ON t.id = x.test_id "
            "WHERE x.manual = 1 OR x.deleted = 1")]

    def restore_marks(self, marks):
        """Remet les changements faits à la main mis de côté par marks() : une ligne ajoutée l'est à nouveau quand son
        exigence existe encore, une ligne supprimée l'est à nouveau quand le document la contient encore.
        Exigence : NXV_STDHL_REQ_004."""
        from nexus_db import test_id as test_of
        with self.sql.transaction() as db:
            for file_id, number, test, manual, deleted in marks:
                if not db.execute("SELECT 1 FROM files WHERE id = ?", (file_id,)).fetchone():
                    continue
                req = db.execute("SELECT id FROM requirements WHERE req_id = ?", (number,)).fetchone()
                if req is None:
                    continue
                row = db.execute("SELECT x.id FROM stdhl_exi x LEFT JOIN fe_tests t ON t.id = x.test_id "
                                 "WHERE x.file_id = ? AND x.requirement_id = ? AND COALESCE(t.name, '') = ?",
                                 (file_id, req[0], test)).fetchone()
                if row:
                    db.execute("UPDATE stdhl_exi SET deleted = ?, manual = ? WHERE id = ?", (deleted, manual, row[0]))
                elif manual:
                    db.execute("INSERT INTO stdhl_exi (file_id, requirement_id, test_id, deleted, manual) "
                               "VALUES (?, ?, ?, ?, 1)", (file_id, req[0], test_of(db, test) if test else None, deleted))

    def edit(self, file_id, action, requirement, test="", new_requirement=None, new_test=None, config=None):
        """Modification à la main d'une ligne d'un STDHL (une exigence et le test demandé pour elle).
        « add » : nouvelle ligne `requirement` / `test` (une exigence de la base, du tome du STDHL quand il en a un,
        déléguée à la plateforme de niveau système de `config` ; test facultatif), marquée ajoutée à la main ; « update » : la ligne `requirement` / `test` devient
        `new_requirement` / `new_test` ; « delete » : ligne barrée, laissée de côté par la vérification (retirée pour
        de bon quand elle avait été ajoutée à la main) ; « restore » : suppression annulée. Les lignes ajoutées et les
        suppressions restent quand le fichier est relu. ValueError quand le changement est refusé.
        Exigences : NXV_STDHL_REQ_004, NXV_STDHL_REQ_005."""
        if action not in ("add", "update", "delete", "restore"):
            raise ValueError(f"action inconnue : {action}")
        from nexus_db import test_id as test_of
        system = (config.get("system_platform") if config is not None else "") or ""
        with self.sql.transaction() as db:
            head = db.execute("SELECT tome_id FROM files WHERE id = ? AND source = 'stdhl'", (file_id,)).fetchone()
            if head is None:
                raise ValueError(f"STDHL inconnu : n° {file_id}")

            def find(number, name):
                return db.execute(
                    "SELECT x.id, x.manual, x.deleted FROM stdhl_exi x JOIN requirements q ON q.id = x.requirement_id "
                    "LEFT JOIN fe_tests t ON t.id = x.test_id WHERE x.file_id = ? AND q.req_id = ? "
                    "AND COALESCE(t.name, '') = ?", (file_id, str(number or ""), str(name or ""))).fetchone()

            def add(number, name):
                number, name = str(number or "").strip(), str(name or "").strip()
                where, params = ("q.req_id = ?", [number]) if head[0] is None else ("q.req_id = ? AND q.tome_id = ?",
                                                                                   [number, head[0]])
                # Comme à l'import : une exigence supprimée n'est pas connue, et un STDHL ne spécifie que les exigences
                # de la plateforme de niveau système (NXV_STDHL_REQ_005, NXV_EXIG_REQ_010). Les options d'import ne
                # donnent pas de dérogation à la saisie.
                req = db.execute("SELECT q.id, COALESCE(l.name, '') FROM requirements q LEFT JOIN list_plateformes l "
                                 f"ON l.id = q.delegation_id WHERE q.deleted = 0 AND {where}", params).fetchone()
                if req is None:
                    raise ValueError(f"exigence inconnue{'' if head[0] is None else ' dans le tome du STDHL'} : "
                                     f"« {number} »")
                if system and req[1].casefold() != system.casefold():
                    raise ValueError(f"l'exigence {number} est déléguée à {req[1] or 'aucune plateforme'} : un STDHL "
                                     f"ne cite que les exigences de {system}")
                existing = find(number, name)
                if existing and not existing[2]:
                    raise ValueError(f"la ligne {number} / {name or 'sans test'} est déjà dans ce STDHL")
                if existing:   # supprimée auparavant : rétablie
                    db.execute("UPDATE stdhl_exi SET deleted = 0 WHERE id = ?", (existing[0],))
                    return
                db.execute("INSERT INTO stdhl_exi (file_id, requirement_id, test_id, deleted, manual) "
                           "VALUES (?, ?, ?, 0, 1)", (file_id, req[0], test_of(db, name) if name else None))

            def remove(line):
                if line[1]:   # ajoutée à la main : retirée pour de bon
                    db.execute("DELETE FROM stdhl_exi WHERE id = ?", (line[0],))
                else:
                    db.execute("UPDATE stdhl_exi SET deleted = 1 WHERE id = ?", (line[0],))

            if action == "add":
                add(requirement, test)
                return {"added": True}
            row = find(requirement, test)
            if row is None:
                raise ValueError(f"ligne inconnue dans ce STDHL : {requirement} / {test or 'sans test'}")
            if action == "update":
                new = (str(new_requirement or "").strip(), str(new_test or "").strip())
                if new == (str(requirement or ""), str(test or "")):
                    return {"updated": False}
                remove(row)
                add(*new)
                return {"updated": True}
            if action == "delete":
                remove(row)
            else:
                db.execute("UPDATE stdhl_exi SET deleted = 0 WHERE id = ?", (row[0],))
        return {"deleted": action == "delete"}
