#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""NEXUS-V — lancement de l'application.

À lancer avec n'importe quel Python 3 (double-clic sur le fichier, ou « py nexus-v.py », ou « python nexus-v.py ») :
quand ce Python n'a pas les modules nécessaires (requirements.txt) et que l'environnement du projet (.venv) existe,
le serveur est relancé avec le Python de cet environnement. Les options sont transmises au serveur, par exemple :
py nexus-v.py --port 8001 --sans-navigateur

Dans une fenêtre de console, le serveur tourne dans un processus enfant et la fenêtre attend une commande :
« r » puis Entrée relance le serveur (le code modifié est relu, sans fermer la fenêtre), « q » puis Entrée ou Ctrl+C
l'arrête. Lancé hors console (service, redirection), le serveur tourne dans ce processus, comme avant.

Exigences : NXV_GEN_REQ_001, NXV_GEN_REQ_002.
"""
import os
import signal
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROGRAM_DIR = ROOT / "programme"   # le code ; la racine ne contient que ce fichier et les dossiers de données
VENV_PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
CHILD = "--serveur-enfant"   # option interne : ce processus est le serveur lancé par la fenêtre de commande
WINDOWS = os.name == "nt"


def has_modules():
    """True quand le Python en cours a les modules dont NEXUS-V a besoin.
    Exigence : NXV_CONC_REQ_002."""
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        return False
    return True


def wait_if_double_clicked():
    """Garde la fenêtre ouverte sur une erreur, pour que le message puisse être lu quand le fichier a été lancé par
    un double-clic."""
    # Seulement dans une fenêtre de console : lancé depuis un terminal ou un service, rien n'attend.
    if sys.stdin is not None and sys.stdin.isatty():
        try:
            input("Appuyer sur Entrée pour fermer.")
        except EOFError:
            pass


def in_console():
    """True quand NEXUS-V tourne dans une fenêtre de console où l'on peut taper des commandes."""
    return sys.stdin is not None and sys.stdin.isatty()


def stop(child):
    """Arrête le serveur enfant comme un Ctrl+C (il trace son arrêt dans le journal), de force s'il ne répond pas.
    Exigence : NXV_GEN_REQ_003."""
    if child.poll() is not None:
        return
    try:
        # Sous Windows, l'enfant est dans son propre groupe de processus : il reçoit Ctrl+Pause, qu'il traite comme Ctrl+C.
        child.send_signal(signal.CTRL_BREAK_EVENT if WINDOWS else signal.SIGINT)
        child.wait(timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        child.kill()
        child.wait()


def supervise(args):
    """Fenêtre de commande : lance le serveur dans un processus enfant, puis attend « r » (relancer) ou « q »
    (arrêter). Au redémarrage, le navigateur n'est pas rouvert : la page déjà ouverte se recharge (Ctrl+F5).
    Exigence : NXV_GEN_REQ_003."""
    options = list(args)
    while True:
        # L'enfant a son propre groupe de processus (Windows) : un Ctrl+C dans la fenêtre n'arrive qu'ici, qui l'arrête.
        child = subprocess.Popen([sys.executable, str(ROOT / "nexus-v.py"), CHILD, *options],
                                 creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if WINDOWS else 0)
        print("Commandes : r + Entrée pour relancer le serveur, q + Entrée (ou Ctrl+C) pour l'arrêter.", flush=True)
        while True:
            try:
                command = input().strip().lower()
            except (KeyboardInterrupt, EOFError):
                command = "q"
            if command in ("r", "q"):
                break
            if command:
                print("Commande inconnue : r pour relancer, q pour arrêter.", flush=True)
        stop(child)
        if command == "q":
            return
        print("\nRedémarrage du serveur…\n", flush=True)
        if "--sans-navigateur" not in options:
            options.append("--sans-navigateur")


def run_server(child=False):
    """Le serveur dans ce processus. Enfant de la fenêtre de commande : Ctrl+Pause (envoyé par stop) l'arrête comme
    Ctrl+C, et une erreur ne fait pas attendre (la fenêtre de commande reste ouverte)."""
    if child and WINDOWS:
        def interrupt(*_):
            raise KeyboardInterrupt
        signal.signal(signal.SIGBREAK, interrupt)
    # Le code est dans programme/ : il est mis en tête du chemin d'import, puis le serveur tourne dans ce processus.
    sys.path.insert(0, str(PROGRAM_DIR))
    try:
        import serveur
        serveur.main()
    except SystemExit as e:
        # Un arrêt normal passe ; un message d'erreur du serveur est montré et la fenêtre attend.
        if e.code in (None, 0):
            raise
        print(e.code if isinstance(e.code, str) else f"Arrêt (code {e.code}).", flush=True)
        if not child:
            wait_if_double_clicked()
        sys.exit(1)


def main():
    """Lance le serveur avec ce Python, ou avec celui de .venv quand celui-ci n'a pas les modules.
    Exigence : NXV_GEN_REQ_002."""
    # Les chemins relatifs (base, fichiers-references) partent du dossier de NEXUS-V, d'où qu'il ait été lancé.
    os.chdir(ROOT)
    if not has_modules():
        # Relancé avec le Python de .venv, avec les mêmes options ; son code de sortie devient le nôtre. La vérification
        # du chemin évite de le relancer sans fin si .venv lui-même n'a pas les modules.
        if VENV_PYTHON.is_file() and Path(sys.executable).resolve() != VENV_PYTHON.resolve():
            code = subprocess.call([str(VENV_PYTHON), str(ROOT / "nexus-v.py"), *sys.argv[1:]])
            sys.exit(code)
        print("Module openpyxl introuvable pour ce Python :", sys.executable)
        print("L'installer : py -m pip install -r programme/requirements.txt")
        print(f"(ou créer l'environnement du projet : py -m venv .venv puis {VENV_PYTHON} -m pip install -r "
              "programme/requirements.txt)")
        wait_if_double_clicked()
        sys.exit(1)
    if CHILD in sys.argv:
        sys.argv.remove(CHILD)   # le serveur ne connaît pas cette option
        run_server(child=True)
    elif in_console():
        supervise(sys.argv[1:])
    else:
        run_server()


if __name__ == "__main__":
    main()
