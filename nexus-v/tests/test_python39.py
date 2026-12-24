#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Contrôle de la syntaxe Python 3.9 du code livré, que l'option feature_version d'ast.parse ne voit pas en entier : les
f-strings écrites comme l'accepte Python 3.12 (sur plusieurs lignes, mêmes guillemets ou barre oblique inverse dans une
expression, commentaire dans une expression) font refuser tout le module par Python 3.9, et le serveur ne démarre pas.
Lu avec le tokenize du Python des tests (3.12 ou plus récent), qui découpe les f-strings.
Exigence : NXV_CONC_REQ_001."""
import ast
import io
import sys
import tokenize
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# Le code livré : le lanceur, le programme et l'installeur (sans le dossier de construction).
DELIVERED = sorted([ROOT / "nexus-v.py", *(ROOT / "programme").rglob("*.py"), *(ROOT / "installer").glob("*.py")])
DELIVERED = [p for p in DELIVERED if "__pycache__" not in p.parts]


def refused_fstrings(text):
    """Les f-strings de `text` que Python 3.9 refuse : [(ligne, raisons)]."""
    found, stack = [], []
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type == tokenize.FSTRING_START:
            stack.append((token, []))
        elif token.type == tokenize.FSTRING_END:
            start, inner = stack.pop()
            quote = start.string.lstrip("rRfFbBuU")
            triple = quote.startswith(('"""', "'''"))
            why = set()
            if token.end[0] != start.start[0] and not triple:
                why.add("plusieurs lignes")
            for x in inner:
                if x.type == tokenize.COMMENT:
                    why.add("commentaire")
                elif x.type != tokenize.FSTRING_MIDDLE:
                    if (quote[:3] if triple else quote[0]) in x.string:
                        why.add("mêmes guillemets")
                    if "\\" in x.string:
                        why.add("barre oblique inverse")
            if why:
                found.append((start.start[0], sorted(why)))
            if stack:
                stack[-1][1].append(token)
        elif stack:
            stack[-1][1].append(token)
    return found


@pytest.mark.skipif(sys.version_info < (3, 12), reason="tokenize ne découpe les f-strings que depuis Python 3.12")
def test_the_check_finds_the_fstrings_refused_by_python_3_9():
    """Le contrôle trouve chaque forme refusée, et laisse celles que Python 3.9 accepte.
    Exigence : NXV_CONC_REQ_001."""
    refused = ['f"{x(1,\n 2)}"\n', "f\"{d[\"a\"]}\"\n", 'f"{chr(92) + \'\\n\'}"\n', 'f"{x  # note\n}"\n']
    accepted = ['f"{d[\'a\']}"\n', 'f"""{d["a"]}\n"""\n', 'f"{x}" "suite"\n', '(f"{x}"\n "y")\n']
    assert [bool(refused_fstrings(t)) for t in refused] == [True] * len(refused)
    assert [refused_fstrings(t) for t in accepted] == [[]] * len(accepted)


@pytest.mark.skipif(sys.version_info < (3, 12), reason="tokenize ne découpe les f-strings que depuis Python 3.12")
@pytest.mark.parametrize("path", DELIVERED, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_the_delivered_code_is_python_3_9(path):
    """Chaque fichier livré se lit en Python 3.9 : grammaire de la 3.9 (ast) et f-strings de la 3.9.
    Exigence : NXV_CONC_REQ_001."""
    text = path.read_text(encoding="utf-8")
    ast.parse(text, filename=str(path), feature_version=(3, 9))
    assert refused_fstrings(text) == []
