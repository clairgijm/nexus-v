#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Tests de la règle « un seul import à la fois » du serveur (serveur.ImportGuard). Le serveur n'est pas lancé.
Exigence : NXV_GEN_REQ_016."""
import threading

import serveur


def test_a_second_import_is_refused_while_one_is_running():
    """Tant qu'un import a la main, un second est refusé aussitôt, sans attendre ; ensuite, il est accepté.
    Exigence : NXV_GEN_REQ_016."""
    guard = serveur.ImportGuard()
    assert guard.take()
    assert not guard.take()
    guard.release()
    assert guard.take()
    guard.release()


def test_an_import_from_another_request_is_refused():
    """Un import venu d'une autre requête (autre onglet, autre poste : un autre fil du serveur) est refusé pendant le
    premier.
    Exigence : NXV_GEN_REQ_016."""
    guard = serveur.ImportGuard()
    taken, release, answers = threading.Event(), threading.Event(), []

    def first():
        answers.append(guard.take())
        taken.set()
        release.wait(5)
        guard.release()
    running = threading.Thread(target=first)
    running.start()
    taken.wait(5)
    answers.append(guard.take())
    release.set()
    running.join(5)
    assert answers == [True, False]
    assert guard.take()


def test_the_refusal_says_what_to_do():
    """Le refus dit qu'un autre import est en cours et ce qu'il faut faire.
    Exigences : NXV_GEN_REQ_016, NXV_GEN_REQ_015."""
    assert "autre import est en cours" in serveur.IMPORT_BUSY and "recommencer" in serveur.IMPORT_BUSY
