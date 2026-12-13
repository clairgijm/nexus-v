#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Fabrique le fichier unique d'installation et de mise à jour de NEXUS-V : installer/livraison/installeur-nexus-v-
<version>.pyz, une archive que Python exécute directement (py installeur-nexus-v-1.5.pyz, ou double-clic).

Elle contient installeur.py (son point d'entrée, __main__.py), migrations.py (les migrations de la base), les
images de la fenêtre (images/), le programme à installer (nexus-v/programme, avec son
nexus-v-schema.sql, et nexus-v/nexus-v.py) et livraison.json (version de la base, commit, date).

Règles de construction :
  - tout doit être commité : git status ne doit montrer aucun fichier modifié ni non suivi dans programme/, installer/
    et nexus-v.py (hors fichiers que le .pyz ne livre pas : compilés, quarantaine de l'antivirus, livraison/,
    commit.txt) ; sinon la construction s'arrête en listant les fichiers ;
  - programme/config_default.json (config.json d'une installation neuve) doit donner chaque réglage, sans release ni
    plateforme de niveau système, toutes les options à true et aucune courbe masquée (configuration.creation_problems) ;
  - commit.txt (hash du commit, branche, date d'écriture) est écrit dans programme/ et dans le programme livré ; la
    fenêtre À propos de NEXUS-V le montre (serveur.code_commit). Il remplace programme/ecrire_commit.py.

Usage (depuis n'importe où) : python installer/construire_installeur.py
    --sans-git   pour un essai seulement : ni contrôle ni commit.txt (git n'est pas lancé) ; le fichier produit
                 s'appelle installeur-nexus-v-<version>-NON-LIVRABLE.pyz.
Ne demande que la bibliothèque standard (Python 3.9 ou plus récent) et git.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipapp
from pathlib import Path

HERE = Path(__file__).resolve().parent         # installer/
ROOT = HERE.parent                             # le dossier de NEXUS-V : programme/, nexus-v.py
PROGRAM = ROOT / "programme"
OUT = HERE / "livraison"
# Ce qui n'est pas livré : fichiers compilés, quarantaine de l'antivirus, commit.txt (réécrit).
# Les fichiers et dossiers cachés (.git, .gitignore, .gitattributes, .idea…) ne sont jamais livrés.
NOT_DELIVERED = ("__pycache__", "*.pyc", "_avast_", "commit.txt", ".*")
IGNORED = shutil.ignore_patterns(*NOT_DELIVERED)
# Ce que le contrôle des commits regarde, et ce qu'il laisse de côté (ce qui n'est pas livré, et ce qui est produit).
CHECKED = ("programme", "installer", "nexus-v.py")
NOT_CHECKED = [f":(exclude,glob)**/{p}" for p in NOT_DELIVERED] + [f":(exclude,glob)**/{p}/**" for p in NOT_DELIVERED] \
    + [":(exclude)installer/livraison"]


def schema_version():
    """La version de la base du programme (nexus_db.SCHEMA_VERSION), vérifiée avec celle de son schéma."""
    code = (PROGRAM / "nexus_db.py").read_text(encoding="utf-8")
    m = re.search(r'^SCHEMA_VERSION = "([^"]+)"', code, re.M)
    if not m:
        sys.exit("SCHEMA_VERSION introuvable dans programme/nexus_db.py")
    schema = PROGRAM / "nexus-v-schema.sql"
    if not schema.is_file():
        sys.exit(f"{schema} manque : le schéma est livré avec le programme")
    s = re.search(r"^--\s*version\s*:\s*(\S+)", schema.read_text(encoding="utf-8"), re.M)
    if not s or s[1] != m[1]:
        sys.exit(f"{schema} est en version {s[1] if s else '?'}, nexus_db.SCHEMA_VERSION vaut {m[1]}")
    return m[1]


def git(*args):
    """Sortie d'une commande git lancée à la racine de NEXUS-V ; arrêt avec le message de git en cas d'échec."""
    try:
        done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    except OSError as e:
        sys.exit(f"git introuvable : {e}")
    if done.returncode != 0:
        sys.exit(f"git {' '.join(args)} a échoué : {done.stderr.strip()}")
    return done.stdout


def check_committed():
    """Arrête la construction quand un fichier livré n'est pas commité (modifié, ajouté, supprimé ou non suivi)."""
    print("Contrôle des commits (git status) : " + ", ".join(CHECKED) + "…")
    pending = [line for line in git("status", "--porcelain", "--untracked-files=all", "--", *CHECKED,
                                    *NOT_CHECKED).splitlines() if line.strip()]
    if pending:
        sys.exit("Tout doit être commité avant de construire l'installeur. Fichiers en attente :\n"
                 + "\n".join(f"  {line}" for line in pending))
    print("  tout est commité")


def check_creation_file():
    """Arrête la construction quand programme/config_default.json ne respecte pas ses règles. Le contrôle est celui du
    programme (configuration.creation_problems), lancé dans programme/ par ce même Python."""
    print("Contrôle de programme/config_default.json…")
    done = subprocess.run([sys.executable, "-c", "import json, configuration; "
                           "print(json.dumps(configuration.creation_problems()))"],
                          cwd=PROGRAM, capture_output=True, text=True, encoding="utf-8",
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8"})
    if done.returncode != 0:
        sys.exit(f"contrôle de config_default.json impossible : {done.stderr.strip()}")
    problems = json.loads(done.stdout)
    if problems:
        sys.exit("config_default.json ne convient pas à une installation neuve :\n"
                 + "\n".join(f"  {p}" for p in problems))
    print("  conforme")


def commit_text():
    """Le texte de commit.txt, lu par la fenêtre À propos : hash, branche et date d'écriture, par exemple
    0f973ccc275ee080a6b848d1e0798033b7c89728 (branche main) — écrit le 12/12/2026 15:30
    (tout est commité : check_committed passe avant)."""
    sha = git("rev-parse", "HEAD").strip()
    branch = git("rev-parse", "--abbrev-ref", "HEAD").strip()
    where = f"branche {branch}" if branch != "HEAD" else "HEAD détachée"
    return f"{sha} ({where}) — écrit le {datetime.datetime.now():%d/%m/%Y %H:%M}"


def main():
    parser = argparse.ArgumentParser(description="Construit installer/livraison/installeur-nexus-v-<version>.pyz")
    parser.add_argument("--sans-git", action="store_true",
                        help="essai : ni contrôle des commits ni commit.txt ; fichier marqué NON-LIVRABLE")
    args = parser.parse_args()
    print(f"Construction de l'installeur de NEXUS-V depuis {ROOT}")
    version = schema_version()
    print(f"Version de la base : {version} (nexus_db.SCHEMA_VERSION, identique à programme/nexus-v-schema.sql)")
    date = datetime.date.today().isoformat()
    check_creation_file()
    if args.sans_git:
        text, suffix = f"non vérifié (construit sans git le {date})", "-NON-LIVRABLE"
        print("--sans-git : ni contrôle des commits ni commit.txt ; le fichier produit est NON LIVRABLE")
    else:
        check_committed()
        text, suffix = commit_text(), ""
        (PROGRAM / "commit.txt").write_text(text + "\n", encoding="utf-8")
        print(f"commit.txt écrit : {text}")
    code = text.split(" — ")[0]   # hash et branche, sans la date d'écriture
    with tempfile.TemporaryDirectory(prefix="nexus-v-livraison-") as tmp:
        stage = Path(tmp)
        print("Copie de l'installeur : installeur.py (point d'entrée), migrations.py, images/")
        shutil.copy2(HERE / "installeur.py", stage / "__main__.py")
        shutil.copy2(HERE / "migrations.py", stage / "migrations.py")
        shutil.copytree(HERE / "images", stage / "images")
        print("Copie du programme : programme/ et nexus-v.py (sans " + ", ".join(NOT_DELIVERED) + ")")
        shutil.copytree(PROGRAM, stage / "nexus-v" / "programme", ignore=IGNORED)
        shutil.copy2(ROOT / "nexus-v.py", stage / "nexus-v" / "nexus-v.py")
        (stage / "nexus-v" / "programme" / "commit.txt").write_text(text + "\n", encoding="utf-8")
        files = sum(1 for p in (stage / "nexus-v").rglob("*") if p.is_file())
        print(f"  {files} fichiers livrés")
        (stage / "livraison.json").write_text(json.dumps({"version": version, "commit": code, "date": date,
                                                          "files": files}, ensure_ascii=False, indent=2),
                                              encoding="utf-8")
        OUT.mkdir(exist_ok=True)
        target = OUT / f"installeur-nexus-v-{version}{suffix}.pyz"
        print(f"Écriture de l'archive : {target}")
        zipapp.create_archive(stage, target, compressed=True)
    print(f"Terminé : {target.name}, base {version}, programme {code}, {files} fichiers, "
          f"{target.stat().st_size // 1024} Ko")


if __name__ == "__main__":
    main()
