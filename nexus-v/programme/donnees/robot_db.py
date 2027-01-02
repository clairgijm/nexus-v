#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Fiches Robot de NEXUS-V, dans la base SQL (tables files, robot_exi et fe_tests).

Une fiche Robot est un fichier .robot (Robot Framework) : le code qui produit les fichiers de résultats XML. C'est
l'étape Robot du processus, entre le STDHL et les fichiers de résultats, facultative (process_robot). Une fiche Robot
est un test de la plateforme de niveau système ; elle est enregistrée avec cette plateforme (files.platform_id).

Lecture d'un fichier (réglages de la partie « robot » de la configuration), selon la syntaxe de Robot Framework : les
mots d'une ligne sont séparés par deux espaces ou plus, ou par une tabulation ; une ligne de suite commence par « ... »
suivi d'un séparateur :

  - le nom du test est celui du fichier, sans .robot ni la date facultative en tête (robot_test_name_regex,
    groupe 1) : c'est sous ce nom que le STDHL demande le test ;
  - les exigences de la fiche (déclarées) sont celles de la balise robot_requirements_tag (« @requirements: ») de la
    documentation (robot_documentation_keyword, « Documentation ») de la section *** Settings *** et de ses lignes
    de suite, jusqu'à la balise suivante ; la documentation d'un test case n'est pas lue ;
  - les test cases sont dans la section robot_test_cases_section (« *** Test Cases *** »), jusqu'à la section
    suivante ; une ligne qui commence au début de la ligne ouvre un test case (son libellé), les lignes décalées
    sont son code ;
  - les exigences codées d'un test case sont celles du paramètre robot_requirements_param (« requirements ») des
    appels de mots clés : l'argument nommé requirements=… (sans espace avant le signe =, comme Robot Framework),
    sur la ligne de l'appel ou une de ses lignes de suite ; les réglages entre crochets ([Documentation], [Tags]…)
    ne sont pas des appels ;
  - une exigence est écrite en clair ou par une variable ${nom} de la section robot_variables_section
    (« *** Variables *** ») du même fichier ; une variable contient des exigences et d'autres variables, séparées par
    des virgules ou des espaces ; les noms de variable ignorent la casse, les espaces et les « _ », comme Robot
    Framework.

La traçabilité retient les exigences déclarées ; les test cases d'une exigence sont ceux qui la codent. Une exigence
déclarée qu'aucun test case ne code, ou codée sans être déclarée, est un écart (gaps), signalé dans les anomalies.

Refusent le fichier : aucune section des test cases, aucun test case, un nom de fichier dont le test ne se déduit
pas. Sont des anomalies du document, gardées avec lui (files.issues) et montrées dans la page Robot : pas de balise
des exigences dans la documentation de *** Settings ***, une variable non définie, des variables qui se citent l'une
l'autre, un mot qui n'est ni une exigence ni une variable, aucune exigence déclarée, un écart entre exigences
déclarées et codées. Une exigence inconnue de la base, ou déléguée à une autre plateforme que celle de niveau
système, est signalée et non importée (robot_skip_unknown, robot_skip_other_platform), ou refuse le fichier quand le
réglage est décoché.

Pour la page (to_dict) :

    {"robot": {"12": {"file_id": 12, "name": "...robot", "test": "SYS_...", "platform": "TOP", "releases": ["A"],
                      "cases": 3, "rows": [{"requirements": [ID], "test": test, "test_cases": "1 (…), 3 (…)"}],
                      "issues": [texte]}}}
"""
import re
from pathlib import PurePath
from typing import Any

from donnees.classeur import empty_file
from donnees.configuration import DEFAULT_CONFIG, fold, plural
from donnees.file_database import FileDatabase

# Un mot d'une liste d'exigences : une variable ${…} (son nom peut contenir des espaces), ou un mot sans espace ni
# virgule.
WORD = re.compile(r"\$\{[^}]*}|[^\s,]+")
# Une balise de la documentation : @nom: (la suivante termine la liste des exigences).
TAG = re.compile(r"@[A-Za-z][\w-]*\s*:")
# Le séparateur des mots d'une ligne Robot Framework : deux espaces ou plus, ou une tabulation.
SEPARATOR = re.compile(r"[^\S\n]*\t[^\S\n]*|[^\S\t\n]{2,}")
# Clé de la section des réglages (*** Settings ***), comme section_key.
SETTINGS_KEY = "setting"


def unique(values):
    """Valeurs non vides sans doublon, dans leur ordre."""
    return list(dict.fromkeys(v for v in values if v))


def section_key(text):
    """Forme comparable d'un en-tête de section : sans les étoiles, les espaces ni la casse, au singulier
    (« *** Test Cases *** » et « ***Test Case*** » sont la même section)."""
    key = re.sub(r"[\s*]+", "", fold(text))
    return key[:-1] if key.endswith("s") else key


def variable_key(name):
    """Forme comparable d'un nom de variable, comme Robot Framework : casse, espaces et « _ » ignorés."""
    return re.sub(r"[\s_]+", "", name).casefold()


def cells(line):
    """Les mots d'une ligne Robot Framework, sans le décalage du début : séparés par deux espaces ou plus, ou par une
    tabulation (un espace seul fait partie du mot).
    Exigences : NXV_IMPORT_REQ_066, NXV_IMPORT_REQ_067."""
    return [c for c in SEPARATOR.split(line.strip()) if c]


def decode(content):
    """Texte d'un fichier .robot : UTF-8 (avec ou sans BOM), Windows-1252 sinon."""
    try:
        return content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return content.decode("cp1252", errors="replace")


class RobotDatabase:
    """Contenu des fiches Robot, dans la base SQL.
    Exigences : NXV_CONC_REQ_011, NXV_CONC_REQ_014."""

    def __init__(self, sql):
        """sql : la NexusDatabase partagée."""
        self.sql = sql
        self.path = sql.path

    # ------------------------------------------------------------------ #
    # Lecture d'un fichier .robot
    # ------------------------------------------------------------------ #

    @staticmethod
    def test_name(file_name, config=None):
        """Nom du test d'après le nom du fichier : sans le dossier ni .robot, groupe 1 de robot_test_name_regex.
        ValueError quand il ne s'en déduit pas.
        Exigence : NXV_IMPORT_REQ_043."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        stem = PurePath(str(file_name).replace("\\", "/")).name
        stem = stem[:-6] if stem.lower().endswith(".robot") else stem
        m = re.search(get("robot_test_name_regex"), stem)
        name = (m[1] if m and m.re.groups else m[0] if m else "").strip()
        if not name:
            raise ValueError(f"nom du test introuvable dans le nom du fichier « {file_name} » (Configuration > Robot)"
                             " : fichier non importé")
        return name

    @classmethod
    def read(cls, content, file_name, config=None) -> dict[str, Any]:
        """Lit une fiche Robot (octets). Renvoie {"test": nom du test, "declared": [ID] (exigences de la
        documentation), "cases": [{number, name, requirements: [ID] codées}], "rows": [{"requirements": [ID],
        "test_cases": texte}] (une ligne par exigence déclarée), "gaps": {"not_coded": [ID], "not_declared": [ID]},
        "issues": anomalies du document}. ValueError quand le fichier n'est pas une fiche Robot utilisable (voir le
        module).
        Exigences : NXV_IMPORT_REQ_043, NXV_IMPORT_REQ_066, NXV_IMPORT_REQ_067, NXV_IMPORT_REQ_068,
        NXV_IMPORT_REQ_069."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        test = cls.test_name(file_name, config)
        regex = re.compile(get("requirement_regex"))
        cases_key = section_key(get("robot_test_cases_section"))
        variables_key = section_key(get("robot_variables_section"))
        keyword = fold(get("robot_documentation_keyword"))
        tag = fold(get("robot_requirements_tag")).rstrip(":").strip()
        param = (get("robot_requirements_param") or "").strip() + "="
        text = decode(content)
        if not text.strip():
            raise empty_file()   # NXV_IMPORT_REQ_059

        # Premier passage : les sections, la documentation de *** Settings ***, les variables et les lignes des test
        # cases.
        section, variables, case_lines, documentation, found_cases_section = None, {}, [], [], False
        last_variable, in_documentation = None, False
        for number, line in enumerate(text.splitlines(), 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if line.startswith("*"):
                key = section_key(line)
                section = "cases" if key == cases_key else "variables" if key == variables_key else \
                    "settings" if key == SETTINGS_KEY else "other"
                found_cases_section = found_cases_section or section == "cases"
                continue
            words = cells(line)
            if section == "settings":
                # La documentation de la fiche et ses lignes de suite (NXV_IMPORT_REQ_066).
                if line[0] not in " \t" and fold(words[0]) == keyword:
                    in_documentation = True
                    documentation += words[1:]
                elif words[0] == "..." and in_documentation:
                    documentation += words[1:]
                else:
                    in_documentation = False
            elif section == "variables":
                if line[0] not in " \t" and (m := re.fullmatch(r"\$\{([^}]*)}\s*=?", words[0])):
                    last_variable = variable_key(m[1])
                    variables[last_variable] = " ".join(words[1:])
                elif words[0] == "..." and last_variable is not None:   # suite de la valeur
                    variables[last_variable] += " " + " ".join(words[1:])
                else:
                    last_variable = None
            elif section == "cases":
                case_lines.append((number, line))
        if not found_cases_section:
            # Le type attendu est dit : sans cette section, le fichier n'est pas une fiche Robot (NXV_IMPORT_REQ_058).
            raise ValueError(f"section « {get('robot_test_cases_section')} » introuvable : le fichier n'est pas une "
                             "fiche Robot ; fichier non importé")

        # Second passage : les test cases et leurs appels de mots clés (une ligne et ses lignes de suite).
        cases = []
        for number, line in case_lines:
            words = cells(line)
            if line[0] not in " \t":   # au début de la ligne : un nouveau test case, et peut-être un appel
                cases.append({"number": len(cases) + 1, "name": words[0], "line": number, "calls": []})
                if words[1:]:
                    cases[-1]["calls"].append(words[1:])
            elif cases and words[0] == "..." and cases[-1]["calls"]:
                cases[-1]["calls"][-1] += words[1:]
            elif cases:
                cases[-1]["calls"].append(words)
        if not cases:
            raise ValueError("aucun test case dans la section des test cases : fichier non importé")

        undefined, cycles, strange = [], [], []

        def resolve(word, seen):
            """Les exigences d'un mot : une exigence, ou celles de la variable ${…} (de proche en proche).
            Exigence : NXV_IMPORT_REQ_068."""
            if word.startswith("${") and word.endswith("}"):
                name = variable_key(word[2:-1])
                if name not in variables:
                    undefined.append(word)
                    return []
                if name in seen:
                    cycles.append(word)
                    return []
                return [i for w in WORD.findall(variables[name]) for i in resolve(w, seen | {name})]
            if regex.fullmatch(word):
                return [word]
            strange.append(word)
            return []

        # Exigences déclarées : la balise des exigences, n'importe où dans la documentation ; sa liste va jusqu'à la
        # balise suivante (NXV_IMPORT_REQ_066).
        doc_text, tagged, words = " ".join(documentation), False, []
        for m in TAG.finditer(doc_text):
            if fold(m.group(0)).rstrip(":").strip() == "@" + tag.lstrip("@"):
                tagged = True
                rest = doc_text[m.end():]
                stop = TAG.search(rest)
                words += WORD.findall(rest[:stop.start()] if stop is not None else rest)
        declared = unique(i for w in words for i in resolve(w, frozenset()))
        # Exigences codées : l'argument requirements=… des appels ; un réglage [Nom] n'est pas un appel
        # (NXV_IMPORT_REQ_067).
        for case in cases:
            coded = []
            for call in case["calls"]:
                if call[0].startswith("["):
                    continue
                for argument in call[1:]:
                    if len(param) > 1 and argument.startswith(param):
                        coded += [i for w in WORD.findall(argument[len(param):]) for i in resolve(w, frozenset())]
            case["requirements"] = unique(coded)

        issues = []
        if not tagged:
            issues.append(f"pas de balise {get('robot_requirements_tag')} dans la documentation de la section "
                          "*** Settings ***")
        if undefined:
            names = unique(undefined)
            issues.append(f"{plural(len(names), 'variable non définie', 'variables non définies')} : "
                          + ", ".join(names))
        if cycles:
            names = unique(cycles)
            issues.append(f"{plural(len(names), 'variable qui se cite', 'variables qui se citent')} elle-même "
                          f"(directement ou par une autre) : " + ", ".join(names))
        if strange:
            found = unique(strange)
            issues.append(f"{plural(len(found), 'mot', 'mots')} ni exigence ni variable après "
                          f"{get('robot_requirements_tag')} ou {param} : " + ", ".join(found))
        if not declared:
            issues.append("aucune exigence déclarée dans la documentation de la section *** Settings ***")
        cases = [{k: c[k] for k in ("number", "name", "requirements")} for c in cases]
        return cls._finish({"test": test, "declared": declared, "cases": cases, "issues": issues})

    @staticmethod
    def cited(data):
        """Toutes les exigences d'une fiche lue : déclarées, puis codées."""
        return unique([*data["declared"], *(i for c in data["cases"] for i in c["requirements"])])

    @classmethod
    def _finish(cls, data):
        """Complète une fiche lue : ses lignes (une par exigence déclarée, avec les test cases qui la codent) et ses
        écarts entre exigences déclarées et codées.
        Exigences : NXV_IMPORT_REQ_067, NXV_IMPORT_REQ_069."""
        coded = unique(i for c in data["cases"] for i in c["requirements"])
        return {**data, "rows": cls._rows(data["declared"], data["cases"]),
                "gaps": {"not_coded": [i for i in data["declared"] if i not in coded],
                         "not_declared": [i for i in coded if i not in data["declared"]]}}

    @staticmethod
    def gap_issues(data, config=None):
        """Les anomalies des écarts entre exigences déclarées et codées.
        Exigence : NXV_IMPORT_REQ_069."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        param = (get("robot_requirements_param") or "").strip() + "="
        out = []
        if ids := data["gaps"]["not_coded"]:
            out.append(f"{plural(len(ids), 'exigence déclarée', 'exigences déclarées')} dans la documentation mais "
                       f"codée{'s' if len(ids) > 1 else ''} par aucun test case ({param}) : " + ", ".join(ids))
        if ids := data["gaps"]["not_declared"]:
            out.append(f"{plural(len(ids), 'exigence codée', 'exigences codées')} ({param}) mais absente"
                       f"{'s' if len(ids) > 1 else ''} de la documentation ({get('robot_requirements_tag')}) : "
                       + ", ".join(ids))
        return out

    @staticmethod
    def _rows(declared, cases):
        """Une ligne par exigence déclarée, avec les test cases qui la codent (« 1 (libellé), 3 (libellé) »), vide
        quand aucun ne la code.
        Exigence : NXV_IMPORT_REQ_067."""
        return [{"requirements": [i], "test_cases": ", ".join(f"{c['number']} ({c['name']})" for c in cases
                                                              if i in c["requirements"])} for i in declared]

    @staticmethod
    def duplicates(cases):
        """Exigences codées par plusieurs test cases du fichier (un doublon n'est pas une anomalie)."""
        counts = {}
        for case in cases:
            for i in case["requirements"]:
                counts[i] = counts.get(i, 0) + 1
        return [i for i, n in counts.items() if n > 1]

    @classmethod
    def _without(cls, data, ids, issue):
        """Le contenu `data` sans les exigences `ids` (déclarées et codées), avec l'anomalie `issue` qui les nomme."""
        drop = set(ids)
        cases = [{**c, "requirements": [i for i in c["requirements"] if i not in drop]} for c in data["cases"]]
        return cls._finish({**data, "declared": [i for i in data["declared"] if i not in drop], "cases": cases,
                            "issues": data["issues"] + [issue]})
    @staticmethod
    def other_platform_issue(ids, system):
        """L'anomalie notée pour des exigences d'une autre plateforme laissées de côté (robot_skip_other_platform).
        Exigences : NXV_IMPORT_REQ_046, NXV_CONF_REQ_012."""
        return (f"{plural(len(ids), 'exigence')} déléguée{'s' if len(ids) > 1 else ''} à une autre plateforme que "
                f"{system}, non importée{'s' if len(ids) > 1 else ''} : " + ", ".join(ids))

    def _checked(self, content, name, requirements, config=None):
        """Le contenu d'une fiche Robot tel qu'il serait enregistré, avec les exigences inconnues et celles d'une
        autre plateforme (signalées et retirées, ou refus selon les réglages) et ses écarts entre exigences déclarées
        et codées (signalés, ou refus). Renvoie (data, inconnues, autre plateforme). ValueError quand le fichier est
        refusé.
        Exigences : NXV_IMPORT_REQ_005, NXV_IMPORT_REQ_046, NXV_IMPORT_REQ_069, NXV_CONF_REQ_012."""
        get = config.get if config is not None else DEFAULT_CONFIG.get
        system = (config.get("system_platform") if config is not None else "") or ""
        if config is not None and not system:
            raise ValueError("plateforme de niveau système non réglée (Configuration > Général) : fichier non importé")
        data = read = self.read(content, name, config)
        reqs = [r for r in requirements.requirements() if not r["deleted"]]
        known = {r["id"] for r in reqs}
        cited = self.cited(data)
        unknown = [i for i in cited if i not in known]
        if unknown and get("robot_skip_unknown"):
            data = self._without(data, unknown, f"{plural(len(unknown), 'exigence inconnue', 'exigences inconnues')} "
                                                f"de la base, non importée{'s' if len(unknown) > 1 else ''} : "
                                                + ", ".join(unknown))
        elif (message := FileDatabase.unknown_refusal(unknown)) is not None:
            raise ValueError(message)
        elsewhere = []
        if system:
            delegation = {r["id"]: r.get("delegation") or "" for r in reqs}
            elsewhere = [i for i in cited if i in delegation and fold(delegation[i]) != fold(system)]
            if elsewhere and get("robot_skip_other_platform"):
                data = self._without(data, elsewhere, self.other_platform_issue(elsewhere, system))
            elif elsewhere:
                raise ValueError(f"{plural(len(elsewhere), 'exigence')} déléguée{'s' if len(elsewhere) > 1 else ''} à "
                                 f"une autre plateforme que {system} : " + ", ".join(elsewhere)
                                 + " : fichier non importé")
        # Écart entre exigences déclarées et codées, d'après le fichier lu : refus, ou anomalie avec l'option
        # robot_skip_gaps (NXV_IMPORT_REQ_069).
        gaps = self.gap_issues(read, config)
        if gaps and not get("robot_skip_gaps"):
            raise ValueError(" ; ".join(gaps) + " : fichier non importé (option « Ne pas bloquer sur un écart », "
                                                "Configuration > Robot)")
        data = {**data, "issues": data["issues"] + gaps}
        return data, unknown, elsewhere

    def analyse(self, requirements, content, name, config=None):
        """Ce que ferait l'import d'une fiche Robot, sans rien enregistrer. ValueError quand elle est refusée.
        Exigence : NXV_IMPORT_REQ_046."""
        FileDatabase.check_requirements(requirements)
        data, unknown, elsewhere = self._checked(content, name, requirements, config)
        return {"test": data["test"], "cases": len(data["cases"]), "rows": len(data["rows"]),
                "ignored": len(unknown), "other_platform": len(elsewhere), "issues": data["issues"]}

    # ------------------------------------------------------------------ #
    # Enregistrement
    # ------------------------------------------------------------------ #

    @staticmethod
    def _write(db, file_id, data, platform=""):
        """Remplace le contenu enregistré d'une fiche Robot (dans une transaction) : une ligne de robot_exi par
        exigence citée, rattachée au test du fichier ; un numéro absent de la base n'est pas enregistré. La
        plateforme est celle de niveau système au moment de la lecture."""
        from donnees.nexus_db import test_id as test_of
        db.execute("DELETE FROM robot_exi WHERE file_id = ?", (file_id,))
        known = {r[0]: r[1] for r in db.execute("SELECT req_id, id FROM requirements")}
        test = test_of(db, data["test"])
        for row in data["rows"]:
            number = row["requirements"][0]
            if number in known:
                db.execute("INSERT OR IGNORE INTO robot_exi (file_id, requirement_id, test_id, test_cases) "
                           "VALUES (?, ?, ?, ?)", (file_id, known[number], test, row["test_cases"]))
        db.execute("UPDATE files SET issues = ?, format = ?, platform_id = "
                   "(SELECT id FROM list_plateformes WHERE LOWER(name) = LOWER(?)) WHERE id = ?",
                   ("\n".join(data["issues"]), plural(len(data["cases"]), "test case"), platform, file_id))

    # Signature commune aux bases de fichiers : une fiche Robot n'est rattachée à aucun tome.
    def load_file(self, files, requirements, content, name, tome, releases, config=None):
        """Importe une fiche Robot, pour la plateforme de niveau système. Le fichier est enregistré, puis son contenu
        (le fichier est retiré en cas d'échec) ; la fiche Robot du même test est remplacée (le
        test est le nom du fichier sans la date). ValueError quand elle est refusée (voir _checked).
        Exigences : NXV_IMPORT_REQ_043, NXV_IMPORT_REQ_060, NXV_IMPORT_REQ_090."""
        files.check_requirements(requirements)
        data, unknown, elsewhere = self._checked(content, name, requirements, config)
        system = (config.get("system_platform") if config is not None else "") or ""
        record = files.add("robot", name, content, tome=None, releases=releases)
        try:
            with self.sql.transaction() as db:
                self._write(db, record["id"], data, system)
        except Exception:
            files.remove(record["id"])
            raise
        replaced = files.remove_older(record)
        for d in self.documents():
            if d["file_id"] != record["id"] and fold(d["test"]) == fold(data["test"]):
                files.remove(d["file_id"])
                replaced.append(d["file_id"])
        return {"file_id": record["id"], "test": data["test"], "cases": len(data["cases"]), "rows": len(data["rows"]),
                "ignored": len(unknown), "other_platform": len(elsewhere), "issues": data["issues"],
                "replaced": replaced}

    def read_missing(self, files, config=None, again=False, requirements=None):
        """Lit et enregistre le contenu des fiches Robot qui n'en ont pas encore, et de toutes avec `again`
        (réglages de lecture, exigences ou plateforme de niveau système changés). Les exigences inconnues et celles
        d'une autre plateforme restent non importées. Renvoie les noms lus ; les fichiers illisibles sont laissés
        tels quels.
        Exigences : NXV_IMPORT_REQ_012, NXV_IMPORT_REQ_064."""
        stored = {r["file_id"] for r in self.sql.query("SELECT DISTINCT file_id FROM robot_exi")}
        system = (config.get("system_platform") if config is not None else "") or ""
        delegation = {r["req_id"]: r["platform"] or "" for r in self.sql.query(
            "SELECT q.req_id, l.name AS platform FROM requirements q "
            "LEFT JOIN list_plateformes l ON l.id = q.delegation_id WHERE q.deleted = 0")}
        done = []
        for record in files.list(slot="robot"):
            if record["id"] in stored and not again:
                continue
            try:
                data = self.read(files.content(record["id"]) or b"", record["name"], config)
            except ValueError:
                continue
            cited = self.cited(data)
            unknown = [i for i in cited if i not in delegation]
            if unknown:
                data = self._without(data, unknown, f"{plural(len(unknown), 'exigence inconnue', 'exigences inconnues')}"
                                                    f" de la base, non importée{'s' if len(unknown) > 1 else ''} : "
                                                    + ", ".join(unknown))
            elsewhere = [i for i in cited if i in delegation and system and fold(delegation[i]) != fold(system)]
            if elsewhere:
                data = self._without(data, elsewhere, self.other_platform_issue(elsewhere, system))
            data = {**data, "issues": data["issues"] + self.gap_issues(data, config)}
            with self.sql.transaction() as db:
                self._write(db, record["id"], data, system)
            done.append(record["name"])
        return done

    # ------------------------------------------------------------------ #
    # Accès
    # ------------------------------------------------------------------ #

    def documents(self) -> list[dict[str, Any]]:
        """Les fiches Robot avec leur test, leur plateforme, leurs lignes (une par exigence) et leurs anomalies. Une
        fiche Robot s'applique à tous les tomes (tome None).
        Exigence : NXV_ROBOT_REQ_004."""
        heads = self.sql.query("SELECT f.id AS file_id, f.name, f.issues, f.format, p.name AS platform FROM files f "
                               "LEFT JOIN list_plateformes p ON p.id = f.platform_id WHERE f.source = 'robot' "
                               "ORDER BY f.id")
        rows, tests, releases = {}, {}, self.sql.file_releases()
        for r in self.sql.query("SELECT x.file_id, q.req_id, t.name AS test, x.test_cases FROM robot_exi x "
                                "JOIN requirements q ON q.id = x.requirement_id JOIN fe_tests t ON t.id = x.test_id "
                                "ORDER BY x.file_id, x.id"):
            rows.setdefault(r["file_id"], []).append({"requirements": [r["req_id"]], "test": r["test"],
                                                     "test_cases": r["test_cases"]})
            tests[r["file_id"]] = r["test"]
        return [{"file_id": h["file_id"], "name": h["name"], "releases": releases.get(h["file_id"], []), "tome": None,
                 "platform": h["platform"] or "", "test": tests.get(h["file_id"]) or self._test_of(h["name"]),
                 "cases": h["format"],
                 "rows": rows.get(h["file_id"], []),
                 "issues": [i for i in (h["issues"] or "").split("\n") if i]} for h in heads]

    def _test_of(self, name):
        """Le test d'une fiche Robot qui n'a aucune exigence enregistrée : d'après le nom du fichier."""
        try:
            return self.test_name(name)
        except ValueError:
            return ""

    def to_dict(self) -> dict[str, Any]:
        """Les fiches Robot par numéro de fichier, pour la page."""
        return {"robot": {str(d["file_id"]): d for d in self.documents()}}
