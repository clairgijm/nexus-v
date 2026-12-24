#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Fabrique le fichier unique d'installation et de mise à jour de NEXUS-V : installer/livraison/installeur-nexus-v-
<version>.pyz, une archive que Python exécute directement (py installeur-nexus-v-1.6.0.pyz, ou double-clic).

Elle contient installeur.py (son point d'entrée, __main__.py), migrations.py (copie de programme/migrations.py), les
images de la fenêtre (images/), le programme à installer (nexus-v/programme, avec son
nexus-v-schema.sql, et nexus-v/nexus-v.py), les fichiers d'exemple (base-test/, le dossier voisin de nexus-v, installés
seulement sur demande), la documentation (documentation/ : manuel, architecture, exigences, présentation ; installée par défaut)
livraison.json (versions de la base et du programme, commit, date, couverture de test, empreintes des
fichiers livrés) et empreintes.json (celles des livraisons précédentes).

La version du programme est celle de la base suivie d'un indice de révision (nexus_db.REVISION, à augmenter avant une
nouvelle livraison de la même version de base) : 1.6.0, puis 1.6.1. Elle nomme l'installeur, la note et la livraison.

Règles de construction :
  - tout doit être commité : git status ne doit montrer aucun fichier modifié ni non suivi dans programme/, installer/,
    nexus-v.py, documentation/, ../base-test, tests/ et pytest.ini (hors fichiers que le .pyz ne livre pas :
    compilés, quarantaine de l'antivirus, livraison/, commit.txt, et ce que le constructeur écrit lui-même :
    notes-de-livraison/, derniere-livraison.json, empreintes.json, rapports-de-tests/, journaux-de-construction/) ;
    sinon la construction s'arrête en listant les fichiers ;
  - programme/config_default.json (config.json d'une installation neuve) doit donner chaque réglage, sans release ni
    plateforme de niveau système, toutes les options à true et aucune courbe masquée (configuration.creation_problems) ;
  - tous les tests unitaires doivent réussir : la suite complète est lancée avec le Python de .venv-tests (voir
    tests/requirements.txt) ; un test en échec, une suite incomplète ou cet environnement absent arrête la construction.
    Un écart prévu dans un lot (planned_gap) ne l'arrête pas ; leur nombre est affiché. Le classeur de couverture des
    exigences et le rapport d'exécution de cette suite sont livrés dans documentation/tests/ (PROOFS) ;
  - la note de livraison est rédigée puis approuvée dans deux fenêtres (note_livraison.py) : les commits depuis la
    livraison précédente (derniere-livraison.json) servent de matière ; elle est rangée dans
    installer/notes-de-livraison/ et livrée dans programme/note-de-livraison.txt (fenêtre À propos). Une note déjà
    approuvée pour le même commit peut être reprise telle quelle. Sans approbation, la construction s'arrête ;
  - après la construction, derniere-livraison.json reçoit cette livraison, et empreintes.json les empreintes de ses
    fichiers Python et de ses documents (à commiter avec la note). empreintes.json est livré dans l'installeur suivant,
    qui y retrouve les fichiers modifiés sur un poste depuis la livraison installée ;
  - après la construction, le rapport d'exécution des tests unitaires de la livraison est gardé dans
    installer/rapports-de-tests/, sous le numéro de version du programme, sans toucher à ceux des versions précédentes
    (à commiter avec la note) ;
  - la suite mesure aussi la couverture du code : ses taux, en lignes et en branches, sont écrits dans le journal ;
    après la construction d'une livraison (pas d'un essai), ses couvertures (exigences et code) sont ajoutées à
    installer/couvertures-par-livraison.json, que le rapport des tests montre (à commiter avec la note) ;
  - chaque construction écrit son journal, les lignes de la console avec la date et l'heure, même quand elle
    s'arrête : installer/journaux-de-construction/construction-<version>.log pour une livraison (à commiter avec la
    note ; une nouvelle construction de la même version le remplace), installer/livraison/construction-<version>-
    NON-LIVRABLE.log pour un essai. Le journal arrêté à l'assemblage de l'installeur est livré dans
    documentation/tests/journal-de-construction.log ;
  - commit.txt (hash du commit, branche, date d'écriture) est écrit dans programme/ et dans le programme livré ; la
    fenêtre À propos de NEXUS-V le montre (serveur.code_commit). Il remplace programme/ecrire_commit.py.

Usage (depuis n'importe où) : python installer/construire_installeur.py
    Quand le fichier à produire existe déjà, son écrasement est demandé (o/n) avant tout le reste.
    --oui        écrase sans demander
    --sans-git   pour un essai seulement : ni contrôle ni commit.txt (git n'est pas lancé) ; les tests unitaires
                 sont lancés, mais un échec est seulement signalé ; la note de livraison
                 est rédigée et approuvée sans la liste des commits ; le fichier produit s'appelle
                 installeur-nexus-v-<version>-NON-LIVRABLE.pyz.
    --sans-note  avec --sans-git seulement : pas de note de livraison (essais automatiques).
Ne demande que la bibliothèque standard (Python 3.9 ou plus récent) et git.

Exigences : NXV_CONC_REQ_003, NXV_CONC_REQ_028, NXV_CONC_REQ_033, NXV_LIVR_REQ_001, NXV_LIVR_REQ_005,
NXV_LIVR_REQ_011, NXV_LIVR_REQ_012, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
"""
import argparse
import datetime
import hashlib
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipapp
from pathlib import Path

import note_livraison   # à côté de ce fichier

HERE = Path(__file__).resolve().parent         # installer/
ROOT = HERE.parent                             # le dossier de NEXUS-V : programme/, nexus-v.py
PROGRAM = ROOT / "programme"
DOCS = ROOT / "documentation"                  # manuel, architecture, exigences, présentation
TESTS = ROOT.parent / "base-test"              # les fichiers d'exemple, à côté du dossier de NEXUS-V
UNIT_TESTS = ROOT / "tests"                    # les tests unitaires, jamais livrés
TEST_PYTHONS = (ROOT / ".venv-tests/Scripts/python.exe", ROOT / ".venv-tests/bin/python")   # Windows, autres systèmes
# Les preuves que la suite écrit (tests/conftest.py), livrées dans documentation/tests/. Exigence : NXV_CONC_REQ_028.
REPORT = "rapport-des-tests-unitaires.html"     # le rapport d'exécution, ouvert aussi par la fenêtre À propos
PROOFS = ("couverture-des-exigences.xlsx", REPORT)
# Écrit par la même suite : le nombre d'exigences à vérifier par Test de chaque statut, mis dans livraison.json pour la
# fenêtre À propos. Exigence : NXV_GEN_REQ_024.
COUNTS = "couverture.json"
# Écrit par la même suite : ses couvertures, des exigences et du code (tests/conftest.py), ajoutées à HISTORY après la
# construction d'une livraison. Exigences : NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
SURVEY = "releve-des-couvertures.json"
# Avancement de la suite pendant la construction (pytest -v : une ligne par test) : le nombre de tests trouvés, la ligne
# d'un test terminé (son ID, son résultat, le pourcentage de pytest), et un relevé tous les PROGRESS_STEP %.
# Exigence : NXV_LIVR_REQ_009.
COLLECTED = re.compile(r"^(?:collecting \.\.\. )?collected (\d+) items?\b")   # hors console : « collecting ... »
TEST_DONE = re.compile(r"^(\S.*?::\S.*?) (PASSED|FAILED|ERROR|XFAIL|XPASS|SKIPPED)\b.*\[\s*\d+%]$")
PROGRESS_STEP = 10
OUT = HERE / "livraison"
LAST = HERE / "derniere-livraison.json"         # la dernière livraison : version, commit, date, précédente
PRINTS = HERE / "empreintes.json"               # les empreintes des fichiers de chaque livraison, par version
NOTES = HERE / "notes-de-livraison"             # les notes de livraison, une par version
# Le rapport d'exécution des tests unitaires de chaque version livrée, gardé dans la gestion de configuration.
# Exigence : NXV_LIVR_REQ_010.
REPORTS = HERE / "rapports-de-tests"
# Les couvertures des exigences et du code de chaque livraison, gardées dans la gestion de configuration et montrées
# par le rapport des tests. Exigence : NXV_LIVR_REQ_016.
HISTORY = HERE / "couvertures-par-livraison.json"
# Le journal de la construction de chaque version livrée, gardé dans la gestion de configuration (celui d'un essai va
# dans OUT, jamais commité), et son nom dans la livraison, à côté des preuves des tests.
# Exigences : NXV_LIVR_REQ_011, NXV_LIVR_REQ_012.
JOURNALS = HERE / "journaux-de-construction"
DELIVERED_JOURNAL = "journal-de-construction.log"
# Ce qui n'est pas livré : fichiers compilés, quarantaine de l'antivirus, commit.txt (réécrit).
# Les fichiers et dossiers cachés (.git, .gitignore, .gitattributes, .idea…) ne sont jamais livrés.
# Les tests unitaires (tests/, pytest.ini, .venv-tests) non plus : main ne copie que les dossiers qu'il nomme.
# Exigence : NXV_CONC_REQ_035.
NOT_DELIVERED = ("__pycache__", "*.pyc", "_avast_", "commit.txt", ".*", "~$*")
IGNORED = shutil.ignore_patterns(*NOT_DELIVERED)
# Ce que le contrôle des commits regarde, et ce qu'il laisse de côté (ce qui n'est pas livré, et ce qui est produit).
CHECKED = ("programme", "installer", "nexus-v.py", "documentation", "../base-test", "tests", "pytest.ini")
NOT_CHECKED = [f":(exclude,glob)**/{p}" for p in NOT_DELIVERED] + [f":(exclude,glob)**/{p}/**" for p in NOT_DELIVERED] \
    + [":(exclude)installer/livraison", ":(exclude)installer/notes-de-livraison",
       ":(exclude)installer/derniere-livraison.json",
       ":(exclude)installer/empreintes.json",
       ":(exclude)installer/rapports-de-tests",
       ":(exclude)installer/couvertures-par-livraison.json",
       ":(exclude)installer/journaux-de-construction"]   # produits par le constructeur lui-même


def use_colors() -> bool:
    """Couleurs ANSI dans une console (Windows : activées pour la console), ou dans la console de PyCharm ; jamais
    quand la sortie va dans un fichier, ni avec la variable d'environnement NO_COLOR."""
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("PYCHARM_HOSTED"):
        return True
    if not sys.stdout.isatty():
        return False
    if os.name == "nt":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            handle, mode = kernel.GetStdHandle(-11), ctypes.c_uint32()
            if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
                return False
            kernel.SetConsoleMode(handle, mode.value | 0x0004)   # ENABLE_VIRTUAL_TERMINAL_PROCESSING
        except (AttributeError, OSError):
            return False
    return True


class LevelFormatter(logging.Formatter):
    """Format du journal de NEXUS-V : « NIVEAU  | message », les lignes suivantes alignées sous la première ; le
    niveau en couleur (INFO vert, WARNING jaune, ERROR rouge, et le message aussi pour ces deux derniers)."""
    COLORS = {logging.INFO: "32", logging.WARNING: "33", logging.ERROR: "31"}

    def __init__(self, colors: bool):
        super().__init__()
        self.colors = colors

    def format(self, record: logging.LogRecord) -> str:
        label = f"{record.levelname:<7}"
        first, *rest = record.getMessage().split("\n")
        code = self.COLORS.get(record.levelno)
        if self.colors and code:
            head = f"\033[{code}m{label}\033[0m"
            if record.levelno >= logging.WARNING:
                first = f"\033[{code}m{first}\033[0m"
        else:
            head = label
        return f"{head} | {first}" + "".join(f"\n{' ' * len(label)} | {line}" for line in rest)


class BuildJournal(logging.Handler):
    """Le journal de la construction : chaque ligne de la console, sans couleurs, précédée de sa date et de son heure.
    Les lignes sont gardées en mémoire dès le début (text), et écrites dans le fichier du journal dès qu'il est connu
    (open) : une construction arrêtée a donc aussi son journal.
    Exigence : NXV_LIVR_REQ_011."""

    def __init__(self):
        super().__init__()
        self.setFormatter(LevelFormatter(False))
        self.lines, self.path = [], None

    def reset(self):
        """Un nouveau journal, pour une nouvelle construction."""
        self.lines, self.path = [], None

    def emit(self, record: logging.LogRecord):
        stamp = f"{datetime.datetime.fromtimestamp(record.created):%Y-%m-%d %H:%M:%S}"
        line = stamp + " | " + self.format(record).replace("\n", "\n" + " " * (len(stamp) + 3))
        self.lines.append(line)
        if self.path is not None:
            with self.path.open("a", encoding="utf-8") as out:
                out.write(line + "\n")

    def open(self, path: Path):
        """Écrit le journal dans `path` (remplacé s'il existe), puis chaque nouvelle ligne à sa suite."""
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.text(), encoding="utf-8")
        self.path = path

    def close(self):
        """Arrête d'écrire dans le fichier du journal (fin de la construction) ; les lignes restent en mémoire."""
        self.path = None
        super().close()

    def text(self) -> str:
        """Le journal jusqu'ici."""
        return "".join(line + "\n" for line in self.lines)


JOURNAL = BuildJournal()


def make_logger() -> logging.Logger:
    """Le logger du constructeur : vers la sortie standard, au format du journal de NEXUS-V, et vers le journal de la
    construction (JOURNAL).
    Exigence : NXV_LIVR_REQ_011."""
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(LevelFormatter(use_colors()))
    made = logging.getLogger("nexus-v.construction")
    made.handlers[:] = [handler, JOURNAL]
    made.setLevel(logging.INFO)
    made.propagate = False
    return made


log = make_logger()


def fail(message: str):
    """Arrête la construction sur une erreur."""
    log.error(message)
    sys.exit(1)


def schema_version():
    """La version de la base du programme (nexus_db.SCHEMA_VERSION), vérifiée avec celle de son schéma.
    Exigence : NXV_LIVR_REQ_003."""
    code = (PROGRAM / "nexus_db.py").read_text(encoding="utf-8")
    m = re.search(r'^SCHEMA_VERSION = "([^"]+)"', code, re.M)
    if not m:
        fail("SCHEMA_VERSION introuvable dans programme/nexus_db.py")
    schema = PROGRAM / "nexus-v-schema.sql"
    if not schema.is_file():
        fail(f"{schema} manque : le schéma est livré avec le programme")
    s = re.search(r"^--\s*version\s*:\s*(\S+)", schema.read_text(encoding="utf-8"), re.M)
    if not s or s[1] != m[1]:
        fail(f"{schema} est en version {s[1] if s else '?'}, nexus_db.SCHEMA_VERSION vaut {m[1]}")
    return m[1]


def program_version(base: str) -> str:
    """La version du programme : celle de la base suivie de l'indice de révision (nexus_db.REVISION).
    Exigence : NXV_LIVR_REQ_005."""
    m = re.search(r"^REVISION = (\d+)$", (PROGRAM / "nexus_db.py").read_text(encoding="utf-8"), re.M)
    if not m:
        fail("REVISION introuvable dans programme/nexus_db.py")
    return f"{base}.{m[1]}"


def git(*args):
    """Sortie d'une commande git lancée à la racine de NEXUS-V ; arrêt avec le message de git en cas d'échec."""
    try:
        done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    except OSError as e:
        fail(f"git introuvable : {e}")
    if done.returncode != 0:
        fail(f"git {' '.join(args)} a échoué : {done.stderr.strip()}")
    return done.stdout


def check_committed():
    """Arrête la construction quand un fichier livré n'est pas commité (modifié, ajouté, supprimé ou non suivi).
    Exigence : NXV_LIVR_REQ_002."""
    log.info("Contrôle des commits (git status) : " + ", ".join(CHECKED) + "…")
    pending = [line for line in git("status", "--porcelain", "--untracked-files=all", "--", *CHECKED,
                                    *NOT_CHECKED).splitlines() if line.strip()]
    if pending:
        fail("Tout doit être commité avant de construire l'installeur. Fichiers en attente :\n"
                 + "\n".join(f"  {line}" for line in pending))
    log.info("  tout est commité")


def check_creation_file():
    """Arrête la construction quand programme/config_default.json ne respecte pas ses règles. Le contrôle est celui du
    programme (configuration.creation_problems), lancé dans programme/ par ce même Python.
    Exigences : NXV_CONF_REQ_014, NXV_LIVR_REQ_002."""
    log.info("Contrôle de programme/config_default.json…")
    done = subprocess.run([sys.executable, "-c", "import json, configuration; "
                           "print(json.dumps(configuration.creation_problems()))"],
                          cwd=PROGRAM, capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    if done.returncode != 0:
        fail(f"contrôle de config_default.json impossible : {done.stderr.strip()}")
    problems = json.loads(done.stdout)
    if problems:
        fail("config_default.json ne convient pas à une installation neuve :\n"
                 + "\n".join(f"  {p}" for p in problems))
    log.info("  conforme")


def duration(seconds: float) -> str:
    """Un temps écoulé lisible : « 8 s », « 1 min 05 s »."""
    minutes, seconds = divmod(int(seconds), 60)
    return f"{minutes} min {seconds:02d} s" if minutes else f"{seconds} s"


class Progress:
    """L'avancement de la suite, d'après les lignes de pytest -v lues au fil de l'eau : feed renvoie les messages à
    afficher, (niveau, texte) : chaque échec dès qu'il survient, et un relevé tous les PROGRESS_STEP % (tests exécutés
    sur le total, échecs, temps écoulé).
    Exigence : NXV_LIVR_REQ_009."""

    def __init__(self, clock=time.monotonic):
        self.clock = clock
        self.started = clock()
        self.total = 0
        self.done = set()          # les tests terminés (un test en erreur au nettoyage a deux lignes)
        self.failed = []
        self.shown = 0             # le dernier palier affiché, en %

    def elapsed(self) -> str:
        return duration(self.clock() - self.started)

    def state(self) -> str:
        failed = f"{len(self.failed)} en échec" if self.failed else "aucun échec"
        return f"{len(self.done)} tests sur {self.total}, {failed}, {self.elapsed()}"

    def feed(self, line: str) -> list:
        found = COLLECTED.match(line)
        if found:
            self.total = int(found.group(1))
            return [(logging.INFO, f"  {self.total} tests à exécuter")]
        found = TEST_DONE.match(line)
        if not found:
            return []
        test, outcome = found.groups()
        messages = []
        if outcome in ("FAILED", "ERROR") and test not in self.failed:
            self.failed.append(test)
            messages.append((logging.WARNING, f"  échec ({outcome}) : {test}"))
        self.done.add(test)
        if self.total:
            step = len(self.done) * 100 // self.total // PROGRESS_STEP * PROGRESS_STEP
            if step > self.shown:
                self.shown = step
                messages.append((logging.INFO, f"  {step} % : {self.state()}"))
        return messages


def run_unit_tests(delivery: str) -> tuple:
    """Lance la suite complète des tests unitaires ; renvoie (ce qui empêche de livrer, ou un texte vide, les preuves
    écrites : {nom du fichier: contenu}). `delivery` est nommée dans le rapport d'exécution. La sortie de pytest -v est
    lue au fil de l'eau pour montrer l'avancement (Progress).
    Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_033, NXV_CONC_REQ_034, NXV_LIVR_REQ_009."""
    python = next((p for p in TEST_PYTHONS if p.is_file()), None)
    if python is None:
        return f"Tests unitaires impossibles : .venv-tests manque (installation : {UNIT_TESTS}/requirements.txt)", {}
    # PYTEST_ADDOPTS pourrait réduire la suite : la variable est retirée.
    env = {k: v for k, v in os.environ.items() if k != "PYTEST_ADDOPTS"}
    progress = Progress()
    lines, errors = [], []
    with tempfile.TemporaryDirectory(prefix="nexus-v-preuves-") as folder:
        # Sortie sans tampon : chaque ligne arrive dès que pytest l'écrit.
        with subprocess.Popen([str(python), "-m", "pytest", "-v", "--color=no", f"--preuves={folder}",
                               f"--livraison={delivery}"], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              text=True, encoding="utf-8", errors="replace",
                              env={**env, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
                                   "PYTHONUNBUFFERED": "1"}) as process:
            # Les erreurs sont lues à part, pour que ni l'une ni l'autre sortie ne bloque pytest.
            reader = threading.Thread(target=lambda: errors.extend(process.stderr), daemon=True)
            reader.start()
            for line in process.stdout:
                line = line.rstrip("\n")
                if line.strip():
                    lines.append(line)
                for level, text in progress.feed(line):
                    log.log(level, text)
            code = process.wait()
            reader.join()
        proofs = {name: (Path(folder) / name).read_bytes() for name in (*PROOFS, COUNTS, SURVEY)
                  if (Path(folder) / name).is_file()}
    result = lines[-1].strip("= ") if lines else "aucun résultat"
    if code == 0:
        log.info(f"  {result}")
        missing = [name for name in (*PROOFS, COUNTS, SURVEY) if name not in proofs]
        return f"Preuves des tests unitaires non écrites : {', '.join(missing)}" if missing else "", proofs
    failed = [line for line in lines if line.startswith(("FAILED ", "ERROR "))]
    details = failed or "".join(errors).strip().splitlines()[-15:] or lines[-15:]
    return (f"Tests unitaires non réussis (pytest, code {code}) : {result}\n"
            + "\n".join(f"  {line}" for line in details)), proofs


def rate(value) -> str:
    """Un pourcentage du relevé des couvertures, à la française (« 81,2 % »), ou « non mesurée »."""
    return "non mesurée" if value is None else f"{value:.1f}".replace(".", ",") + " %"


def log_code_coverage(survey):
    """Écrit dans le journal la couverture du code de la suite : lignes et branches exécutées, en tout et par couche.
    Exigence : NXV_LIVR_REQ_015."""
    code = (survey or {}).get("code")
    if not code:
        log.warning("Couverture du code non mesurée (pytest-cov absent de .venv-tests ?)")
        return
    log.info(f"Couverture du code : {rate(code.get('lines'))} des lignes, {rate(code.get('branches'))} des branches")
    for layer in code.get("layers", []):
        goal = f", objectif {layer['objective']} %" if layer.get("objective") is not None else ""
        log.info(f"  {layer['label']} : {rate(layer.get('lines'))} des lignes, {rate(layer.get('branches'))} des "
                 f"branches{goal}")


def record_coverages(version: str, code: str, survey):
    """Ajoute les couvertures de cette livraison à HISTORY, après les précédentes ; une nouvelle livraison de la même
    version remplace la sienne. Une couverture du code absente est notée null (« non mesurée » dans le rapport).
    Exigence : NXV_LIVR_REQ_016."""
    try:
        data = json.loads(HISTORY.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    survey = survey or {}
    entry = {"version": version, "commit": code.split()[0],
             "tests_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
             "requirements": survey.get("requirements"), "code": survey.get("code")}
    data["deliveries"] = [d for d in data.get("deliveries", []) if d.get("version") != version] + [entry]
    HISTORY.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log.info(f"{HISTORY.name} mis à jour : couvertures de la livraison {version}")


def check_unit_tests(delivery: str, trial: bool) -> dict:
    """Arrête la construction quand un test unitaire échoue ou que la suite ne peut pas être lancée. Pour un essai non
    livrable (--sans-git), le problème est seulement signalé. Renvoie les preuves à livrer : {nom du fichier: contenu}.
    Exigences : NXV_CONC_REQ_028, NXV_CONC_REQ_033, NXV_LIVR_REQ_002."""
    log.info("Tests unitaires (suite complète)…")
    problem, proofs = run_unit_tests(delivery)
    if problem and trial:
        log.warning(problem + "\nEssai non livrable : la construction continue")
    elif problem:
        fail(problem)
    return proofs


def commit_text():
    """Le texte de commit.txt, lu par la fenêtre À propos : hash, branche et date d'écriture, par exemple
    0f973cc (branche main) — écrit le 12/12/2026 15:30
    (tout est commité : check_committed passe avant).
    Exigences : NXV_GEN_REQ_022, NXV_LIVR_REQ_003."""
    sha = git("rev-parse", "--short=7", "HEAD").strip()
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    where = f"branche {branch}" if branch != "HEAD" else "HEAD détachée"
    return f"{sha} ({where}) — écrit le {datetime.datetime.now():%d/%m/%Y %H:%M}"


def confirm_overwrite(target: Path, yes: bool):
    """Demande s'il faut écraser un installeur déjà construit ; arrêt sur un refus (ou sans réponse possible)."""
    if not target.exists():
        return
    if yes:
        log.warning(f"{target.name} existe déjà : écrasé (--oui)")
        return
    log.warning(f"{target.name} existe déjà ({target.stat().st_size // 1024} Ko, construit le "
                f"{datetime.datetime.fromtimestamp(target.stat().st_mtime):%d/%m/%Y %H:%M})")
    try:
        answer = input("        | l'écraser ? (o/n) ").strip().lower()
    except EOFError:
        answer = ""
    if answer not in ("o", "oui"):
        fail(f"{target.name} gardé : construction abandonnée (--oui pour écraser sans demander)")


def ask(question: str) -> bool:
    """Question o/n, alignée sous les messages ; non sans réponse possible."""
    try:
        return input(f"{' ' * 7} | {question} (o/n) ").strip().lower() in ("o", "oui")
    except EOFError:
        return False


def previous_delivery(version: str) -> tuple:
    """(version, commit) de la livraison précédente, d'après derniere-livraison.json ; pour une nouvelle livraison de
    la même version, celle d'avant (« precedente »)."""
    try:
        data = json.loads(LAST.read_text(encoding="utf-8"))
        if data.get("version") == version and data.get("precedente"):
            data = data["precedente"]
        return data["version"], data["commit"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        fail(f"{LAST.name} illisible ({e}) : il donne la version et le commit de la livraison précédente")


def release_note(version: str, base: str, code: str, yes: bool, with_git: bool = True) -> Path:
    """Rédaction et approbation de la note de livraison ; renvoie son fichier. Une note déjà approuvée pour ce même
    commit peut être reprise telle quelle (sans question avec --oui).
    Exigence : NXV_LIVR_REQ_004."""
    note = NOTES / f"note-de-livraison-{version}.txt"
    previous, since = previous_delivery(version)
    if with_git:
        found = note_livraison.commits(git, since)
        log.info(f"Note de livraison : {len(found)} commits depuis la livraison {previous} ({since})")
    else:
        found = []
        log.warning("Note de livraison : --sans-git, les commits ne sont pas lus (liste vide)")
    if note.exists():
        text = note.read_text(encoding="utf-8")
        approved = note_livraison.approval(text)
        same = f"Programme : {code}" in text
        if approved and same:
            log.info(f"  {note.name} déjà approuvée le {approved}")
            if yes or ask("la livrer telle quelle (n : la rouvrir pour la modifier) ?"):
                return note
        elif approved:
            log.warning(f"  {note.name} approuvée pour un autre commit : à revoir et approuver de nouveau")
        else:
            log.info(f"  {note.name} en brouillon : reprise dans la fenêtre de rédaction")
    try:
        import tkinter   # noqa: F401 (présence seulement)
    except ImportError:
        fail("tkinter manque à ce Python : il faut les fenêtres de rédaction et de revue de la note de livraison")
    log.info("Ouverture de la fenêtre de rédaction de la note (puis de sa revue)…")
    info = {"version": version, "base": base, "head": code, "date": f"{datetime.date.today():%d/%m/%Y}",
            "previous": previous, "since": since}
    if not note_livraison.prepare(note, info, found):
        fail("la note de livraison n'est pas approuvée : construction abandonnée"
             + (f" (brouillon gardé : {note})" if note.exists() else ""))
    log.info(f"  note approuvée le {info['approved']} : {note}")
    return note


def fingerprints(stage: Path) -> dict:
    """Les empreintes (md5) des fichiers Python livrés (nexus-v.py, programme/) et des documents (documentation/),
    par chemin relatif au dossier de NEXUS-V : gardées dans installer/empreintes.json (record_prints) et sur le poste
    (programme/livraison.json), l'installeur suivant s'en sert pour signaler les fichiers modifiés sur place.
    Exigence : NXV_LIVR_REQ_003."""
    out = {}
    for folder, prefix, python_only in ((stage / "nexus-v", "", True), (stage / "documentation", "documentation/", False)):
        for path in sorted(folder.rglob("*")):
            if path.is_file() and (path.suffix == ".py" or not python_only):
                out[prefix + path.relative_to(folder).as_posix()] = hashlib.md5(path.read_bytes()).hexdigest()
    return out


def delivered_before() -> dict:
    """Le contenu d'empreintes.json : {version: {commit, date, empreintes: {fichier: md5}}}, vide s'il n'existe pas."""
    if not PRINTS.is_file():
        log.warning(f"{PRINTS.name} absent : les empreintes des livraisons précédentes ne seront pas dans l'installeur")
        return {}
    try:
        data = json.loads(PRINTS.read_text(encoding="utf-8"))
        if not all(isinstance(d["empreintes"], dict) and d["commit"] for d in data.values()):
            raise ValueError("une livraison n'a pas ses empreintes ou son commit")
        return data
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        fail(f"{PRINTS.name} illisible ({e}) : il donne les empreintes des livraisons précédentes")


def record_prints(before: dict, version: str, code: str, date: str, prints: dict):
    """Ajoute les empreintes de cette livraison à empreintes.json ; une nouvelle livraison de la même version remplace
    la précédente.
    Exigence : NXV_LIVR_REQ_003."""
    data = {**before, version: {"commit": code.split()[0], "date": date, "empreintes": prints}}
    PRINTS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log.info(f"{PRINTS.name} mis à jour : {len(prints)} empreintes de la livraison {version}")


def report_name(version: str) -> str:
    """Le nom du rapport des tests gardé pour une version du programme : rapport-des-tests-unitaires-1.6.2.html.
    Exigence : NXV_LIVR_REQ_010."""
    stem, _, extension = REPORT.rpartition(".")
    return f"{stem}-{version}.{extension}"


def record_report(version: str, content: bytes) -> Path:
    """Garde le rapport des tests de cette livraison dans REPORTS, sous le numéro de version ; une nouvelle livraison
    de la même version remplace le sien, ceux des autres versions ne sont jamais touchés. Renvoie le fichier écrit.
    Exigence : NXV_LIVR_REQ_010."""
    REPORTS.mkdir(exist_ok=True)
    path = REPORTS / report_name(version)
    path.write_bytes(content)
    log.info(f"rapport des tests gardé : {REPORTS.name}/{path.name}")
    return path


def journal_path(version: str, trial: bool) -> Path:
    """Le fichier du journal d'une construction : dans JOURNALS pour une livraison, dans OUT pour un essai, avec le
    suffixe de l'essai ; `version` est celle du programme (« version-inconnue » quand elle n'est pas encore lue).
    Exigences : NXV_LIVR_REQ_011, NXV_LIVR_REQ_012."""
    return OUT / f"construction-{version}-NON-LIVRABLE.log" if trial else JOURNALS / f"construction-{version}.log"


def record_delivery(version: str, code: str, date: str):
    """Note cette livraison dans derniere-livraison.json ; la précédente y est gardée (pour une nouvelle livraison de
    la même version).
    Exigence : NXV_LIVR_REQ_003."""
    try:
        old = json.loads(LAST.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    if old.get("version") == version:
        previous = old.get("precedente")
    else:
        previous = {k: old[k] for k in ("version", "commit", "date") if k in old} or None
    data = {"version": version, "commit": code.split()[0], "date": date, "precedente": previous}
    LAST.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    log.info(f"{LAST.name} mis à jour : livraison {version} ({code.split()[0]})")


def main():
    """Construit l'installeur ; une construction arrêtée (erreur ou exception) laisse son journal, avec la cause.
    Exigence : NXV_LIVR_REQ_011."""
    args = parse_arguments()
    JOURNAL.reset()
    try:
        build(args)
    except SystemExit as stop:
        if stop.code not in (0, None):
            stopped(args)
        raise
    except Exception:
        log.exception("Erreur inattendue")
        stopped(args)
        raise
    finally:
        JOURNAL.close()


def stopped(args):
    """Note l'arrêt de la construction et garde son journal, même quand la version n'a pas encore été lue.
    Exigence : NXV_LIVR_REQ_011."""
    if JOURNAL.path is None:
        JOURNAL.open(journal_path("version-inconnue", args.sans_git))
    log.error(f"Construction arrêtée ; journal : {JOURNAL.path}")


def parse_arguments():
    """Les options de la ligne de commande."""
    parser = argparse.ArgumentParser(description="Construit installer/livraison/installeur-nexus-v-<version>.pyz")
    parser.add_argument("--sans-git", action="store_true",
                        help="essai : ni contrôle des commits ni commit.txt ; fichier marqué NON-LIVRABLE")
    parser.add_argument("--sans-note", action="store_true",
                        help="avec --sans-git : pas de note de livraison (essais automatiques)")
    parser.add_argument("--oui", action="store_true", help="écrase sans demander un installeur déjà construit")
    args = parser.parse_args()
    if args.sans_note and not args.sans_git:
        parser.error("--sans-note ne va qu'avec --sans-git : une livraison a toujours sa note")
    return args


# Exigences : NXV_INSTALL_REQ_001, NXV_LIVR_REQ_001, NXV_LIVR_REQ_003, NXV_LIVR_REQ_008, NXV_LIVR_REQ_010,
# NXV_LIVR_REQ_011, NXV_LIVR_REQ_012, NXV_LIVR_REQ_015, NXV_LIVR_REQ_016.
def build(args):
    log.info(f"Construction de l'installeur de NEXUS-V depuis {ROOT}")
    version = schema_version()
    log.info(f"Version de la base : {version} (nexus_db.SCHEMA_VERSION, identique à programme/nexus-v-schema.sql)")
    program = program_version(version)
    log.info(f"Version du programme : {program} (indice de révision : nexus_db.REVISION)")
    suffix = "-NON-LIVRABLE" if args.sans_git else ""
    JOURNAL.open(journal_path(program, args.sans_git))
    log.info(f"Journal de la construction : {JOURNAL.path}")
    target = OUT / f"installeur-nexus-v-{program}{suffix}.pyz"
    confirm_overwrite(target, args.oui)
    if not DOCS.is_dir():
        fail(f"{DOCS} manque : la documentation est livrée avec l'installeur")
    if not TESTS.is_dir():
        fail(f"{TESTS} manque : les fichiers d'exemple sont livrés avec l'installeur")
    date = datetime.date.today().isoformat()
    check_creation_file()
    before = delivered_before()
    if args.sans_git:
        text = f"essai non livrable du {datetime.date.today():%d/%m/%Y}"   # pas de commit connu sans git
        log.warning("--sans-git : ni contrôle des commits ni commit.txt ; le fichier produit est NON LIVRABLE")
        proofs = check_unit_tests(f"{program}, {text}", trial=True)
    else:
        check_committed()
        text = commit_text()
        # Sur les fichiers commités, avant d'écrire quoi que ce soit.
        proofs = check_unit_tests(f"{program}, {text.split(' — ')[0]}", trial=False)
        (PROGRAM / "commit.txt").write_text(text + "\n", encoding="utf-8")
        log.info(f"commit.txt écrit : {text}")
    coverage = json.loads(proofs.pop(COUNTS, b"null"))
    survey = json.loads(proofs.pop(SURVEY, b"null"))
    log_code_coverage(survey)
    report = proofs.get(REPORT)   # gardé après la construction d'une livraison (NXV_LIVR_REQ_010)
    code = text.split(" — ")[0]   # hash et branche, sans la date d'écriture
    if args.sans_note:
        log.warning("--sans-note : aucune note de livraison livrée")
        note = None
    else:
        note = release_note(program, version, code, args.oui, with_git=not args.sans_git)
    with tempfile.TemporaryDirectory(prefix="nexus-v-livraison-") as tmp:
        stage = Path(tmp)
        log.info("Copie de l'installeur : installeur.py (point d'entrée), migrations.py, images/")
        shutil.copy2(HERE / "installeur.py", stage / "__main__.py")
        shutil.copy2(PROGRAM / "migrations.py", stage / "migrations.py")
        shutil.copytree(HERE / "images", stage / "images")
        log.info("Copie du programme : programme/ et nexus-v.py (sans " + ", ".join(NOT_DELIVERED) + ")")
        shutil.copytree(PROGRAM, stage / "nexus-v" / "programme", ignore=IGNORED)
        shutil.copy2(ROOT / "nexus-v.py", stage / "nexus-v" / "nexus-v.py")
        (stage / "nexus-v" / "programme" / "commit.txt").write_text(text + "\n", encoding="utf-8")
        if note is not None:
            shutil.copy2(note, stage / "nexus-v" / "programme" / "note-de-livraison.txt")
        files = sum(1 for p in (stage / "nexus-v").rglob("*") if p.is_file())
        log.info(f"  {files} fichiers livrés")
        log.info(f"Copie de la documentation : {DOCS}")
        shutil.copytree(DOCS, stage / "documentation", ignore=IGNORED)
        for name, content in proofs.items():   # les preuves de la suite lancée pour cette livraison
            (stage / "documentation" / "tests").mkdir(exist_ok=True)
            (stage / "documentation" / "tests" / name).write_bytes(content)
        docs = sum(1 for p in (stage / "documentation").rglob("*") if p.is_file())
        log.info(f"  {docs} documents : " + ", ".join(p.name for p in sorted((stage / "documentation").rglob("*"))
                                                    if p.is_file()))
        log.info(f"Copie des fichiers d'exemple : {TESTS} (installés seulement si on le demande)")
        shutil.copytree(TESTS, stage / "base-test", ignore=IGNORED)
        tests = sum(1 for p in (stage / "base-test").rglob("*") if p.is_file())
        log.info(f"  {tests} fichiers d'exemple")
        # Le journal livré s'arrête ici : les empreintes le comptent avec les documents (NXV_LIVR_REQ_012).
        log.info(f"Journal joint à la livraison, arrêté ici : documentation/tests/{DELIVERED_JOURNAL} (la suite est "
                 f"dans {JOURNAL.path.name})")
        (stage / "documentation" / "tests").mkdir(exist_ok=True)
        (stage / "documentation" / "tests" / DELIVERED_JOURNAL).write_text(JOURNAL.text(), encoding="utf-8")
        docs += 1
        prints = fingerprints(stage)
        log.info(f"  empreintes : {len(prints)} fichiers Python et documents (comparées à la livraison suivante)")
        (stage / "livraison.json").write_text(json.dumps({"version": version, "programme": program,
                                                          "commit": code, "date": date, "couverture": coverage,
                                                          "files": files, "docs": docs, "tests": tests,
                                                          "empreintes": prints},
                                                         ensure_ascii=False, indent=2), encoding="utf-8")
        (stage / PRINTS.name).write_text(json.dumps(before, ensure_ascii=False, indent=2), encoding="utf-8")
        log.info(f"  {PRINTS.name} : livraisons précédentes " + (", ".join(before) or "aucune"))
        OUT.mkdir(exist_ok=True)
        log.info(f"Écriture de l'archive : {target}")
        zipapp.create_archive(stage, target, compressed=True)
    if not args.sans_git:
        record_delivery(program, code, date)
        record_prints(before, program, code, date, prints)
        kept = record_report(program, report) if report is not None else None
        record_coverages(program, code, survey)
        log.warning(f"À commiter : {LAST.name}, {PRINTS.name}, {HISTORY.name}"
                    + (f", {REPORTS.name}/{kept.name}" if kept else "")
                    + f", {JOURNALS.name}/{JOURNAL.path.name}"
                    + (f" et notes-de-livraison/{note.name}" if note is not None else ""))
    log.info(f"Terminé : {target.name}, programme {program} ({code}), base {version}, {files} fichiers, "
          f"{target.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main()
