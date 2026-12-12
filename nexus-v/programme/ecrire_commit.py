#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Écrit programme/commit.txt, le commit du code montré par la fenêtre À propos.

À lancer depuis le dépôt git, juste avant de copier le code pour le déployer (la copie déployée n'est pas sous git) :

    python programme/ecrire_commit.py

Le fichier contient le hash du commit, la branche, une mention quand des fichiers suivis par git sont modifiés sans
être enregistrés dans un commit (le code déployé n'est alors pas exactement celui du commit), et la date d'écriture :

    0f973ccc275ee080a6b848d1e0798033b7c89728 (branche main) — écrit le 12/12/2026 15:30

Le serveur lit ce fichier tel quel (serveur.code_commit) ; sans lui, il lit le dossier .git, sinon il montre « inconnu ».
"""

import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent   # programme/
COMMIT_FILE = ROOT / "commit.txt"


def git(*args: str) -> str:
    """Sortie d'une commande git lancée dans programme/ ; RuntimeError si git manque ou échoue."""
    try:
        done = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    except OSError as e:
        raise RuntimeError(f"git introuvable : {e}") from None
    if done.returncode != 0:
        raise RuntimeError(done.stderr.strip() or f"git {' '.join(args)} a échoué")
    return done.stdout.strip()


def commit_text(now: datetime) -> str:
    """Le texte de commit.txt : hash, branche, modifications non enregistrées, date d'écriture."""
    sha = git("rev-parse", "HEAD")
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    details = [f"branche {branch}" if branch != "HEAD" else "HEAD détachée"]
    # Seuls les fichiers suivis comptent : un fichier non suivi n'est pas du code du dépôt.
    if git("status", "--porcelain", "--untracked-files=no"):
        details.append("avec des modifications non enregistrées dans un commit")
    return f"{sha} ({', '.join(details)}) — écrit le {now:%d/%m/%Y %H:%M}"


def main() -> int:
    try:
        text = commit_text(datetime.now())
    except RuntimeError as e:
        print(f"commit.txt non écrit : {e}", file=sys.stderr)
        return 1
    COMMIT_FILE.write_text(text + "\n", encoding="utf-8")
    print(f"{COMMIT_FILE} : {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
