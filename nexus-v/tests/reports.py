#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Lecture d'un rapport de vérification avant import, pour les tests unitaires : ce que l'utilisateur y voit (synthèse,
couverture, problèmes), et non les valeurs internes du programme.

Exigence : NXV_CONC_REQ_033.
"""
import html
import re

REPLACE, COMPLEMENT = "Si le fichier écrase la base", "Si le fichier modifie la base"
BETWEEN, SUMMARY, COVERAGE = "Entre les fichiers", "Synthèse", "Couverture avant et après import"


def text_of(fragment):
    """Le texte d'un morceau de HTML."""
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def table_rows(fragment):
    """Les lignes des tableaux d'un morceau de HTML : [(classe, [(classe, texte) de chaque cellule])]."""
    found = []
    for attributes, body in re.findall(r"<tr([^>]*)>(.*?)</tr>", fragment, re.S):
        cells = re.findall(r"<td([^>]*)>(.*?)</td>", body, re.S)
        if cells:
            found.append((class_of(attributes), [(class_of(a), text_of(c)) for a, c in cells]))
    return found


def class_of(attributes):
    """La valeur de l'attribut class."""
    found = re.search(r'class="([^"]*)"', attributes)
    return found[1].strip() if found else ""


class Report:
    """Un rapport HTML, découpé en parties d'après ses titres."""

    def __init__(self, result):
        """result : ce que renvoie une méthode check_… de FileCheck."""
        self.html, self.summary = result["html"], result["summary"]
        pieces = re.split(r"<h2[^>]*>(.*?)</h2>", self.html)
        self.parts = [(text_of(title), body) for title, body in zip(pieces[1::2], pieces[2::2])]

    def part(self, title, index=0):
        """Le HTML de la partie de ce titre (la énième quand plusieurs fichiers ont le même nom), ou ""."""
        found = [body for name, body in self.parts if name == title]
        return found[index] if index < len(found) else ""

    @staticmethod
    def _problems(fragment):
        """Les problèmes d'un morceau de rapport : [(sévérité, texte, correction)]."""
        found = []
        for table in re.findall(r"<table><thead><tr><th>Sévérité</th>.*?</table>", fragment, re.S):
            found += [(cells[0][1], cells[1][1], cells[-1][1]) for _, cells in table_rows(table)]
        return found

    def problems(self, title, mode=None, index=0):
        """Les problèmes d'un fichier ou d'une partie ; `mode` : ceux d'un seul des deux imports d'exigences."""
        body = self.part(title, index)
        if mode is not None:
            body = next((b for t, b in self._modes(body) if t.startswith(mode)), "")
        return self._problems(body)

    @staticmethod
    def _modes(body):
        """Les sous-parties d'une partie : [(titre, HTML)]."""
        pieces = re.split(r"<h3>(.*?)</h3>", body)
        return [(text_of(t), b) for t, b in zip(pieces[1::2], pieces[2::2])]

    def severities(self, title, words, **options):
        """Les sévérités des problèmes dont le texte contient `words`."""
        return [severity for severity, text, _ in self.problems(title, **options) if words in text]

    def verdicts(self):
        """Le résultat de chaque fichier dans la synthèse : [(nom, [résultats])]."""
        return [(cells[0][1], [text for _, text in cells[2:-6]]) for _, cells in table_rows(self.part(SUMMARY))]

    def counts(self):
        """Les nombres de chaque fichier de la synthèse : [[bloquants, dérogations, à régler, ignorés, à vérifier,
        informations]]."""
        return [[int(text) for _, text in cells[-6:]] for _, cells in table_rows(self.part(SUMMARY))]

    def coverage(self, column=2):
        """La couverture : {étape: valeur} ; colonne 1 : avant import ; 2 : après ; 3 : après un complément."""
        return {cells[0][1]: cells[column][1] for _, cells in table_rows(self.part(COVERAGE))}

    def trends(self, column=2):
        """Le sens de variation montré pour chaque étape : {étape: « up », « down » ou ""}."""
        return {cells[0][1]: cells[column][0].replace("n", "", 1).strip()
                for _, cells in table_rows(self.part(COVERAGE))}
