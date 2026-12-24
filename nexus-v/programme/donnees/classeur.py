#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Lecture des classeurs Excel importés : ouverture, texte d'une cellule, lignes d'un tableau dont les colonnes sont
trouvées par leur en-tête. Utilisé par les exigences (requirements_db), les justificatifs (justifs_db) et les faits
techniques (faits_db).
"""
import io
from typing import Any

import openpyxl

from donnees.configuration import match_header, plural

# Caractères que Word / Excel mettent à la place des espaces et des tirets ordinaires.
# Un numéro d'exigence collé depuis Word ou une page web porte souvent de tels caractères : il ne correspondrait pas.
NORMALIZATION = str.maketrans({"\u00a0": " ", "\u202f": " ", "\u2011": "-", "\u2010": "-", "\u2013": "-",
                               "\u00ad": ""})


def cell_text(value: Any) -> str:
    """Texte d'une cellule Excel (un nombre entier est écrit sans décimales)."""
    if value is None:
        return ""
    # Excel garde chaque nombre en flottant : 12 se lirait « 12.0 ».
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).translate(NORMALIZATION)


# Un fichier Office protégé par un mot de passe (chiffré) ou d'un ancien format (.xls, .doc) est un fichier composé OLE,
# reconnu à sa signature ; chiffré, il contient le flux « EncryptedPackage » (nom écrit en UTF-16) au lieu de l'archive.
OLE_SIGNATURE = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
ENCRYPTED_STREAM = "EncryptedPackage".encode("utf-16-le")


class UnreadableError(ValueError):
    """Un fichier illisible : sa cause (le message) et ce que l'utilisateur peut faire (`fix`), repris dans la colonne
    des corrections du rapport.
    Exigence : NXV_IMPORT_REQ_059."""

    def __init__(self, message, fix):
        super().__init__(message)
        self.fix = fix


def empty_file():
    """L'erreur d'un fichier vide.
    Exigence : NXV_IMPORT_REQ_059."""
    return UnreadableError("fichier vide : fichier non importé", "choisir le bon fichier : celui-ci ne contient rien")


def office_cause(content, what, old, extension, application):
    """La cause d'un fichier Office illisible quand elle est connue (UnreadableError), sinon None : fichier vide,
    protégé par un mot de passe, ou d'un ancien format. `what` : « classeur Excel » ou « document Word » ; `old` :
    l'ancien format (« Excel 97-2003 (.xls) ») ; `extension` : le format attendu (« .xlsx ») ; `application` : Excel
    ou Word.
    Exigence : NXV_IMPORT_REQ_059."""
    if not content:
        return empty_file()
    if content.startswith(OLE_SIGNATURE):
        if ENCRYPTED_STREAM in content:
            return UnreadableError(f"{what} protégé par un mot de passe : NEXUS-V ne peut pas le lire",
                                   f"retirer le mot de passe dans {application} (Fichier > Informations > Protéger "
                                   + ("le classeur" if application == "Excel" else "le document")
                                   + " > Chiffrer avec mot de passe : vider le mot de passe), enregistrer, puis "
                                   "recommencer l'import")
        return UnreadableError(f"{what} au format {old}, non pris en charge",
                               f"l'ouvrir dans {application} et l'enregistrer au format {extension}")
    return None


def open_workbook(content):
    """Ouvre un classeur à partir de ses octets. ValueError quand ce n'est pas un fichier Excel lisible, avec la cause
    quand elle est connue (office_cause).
    Exigences : NXV_IMPORT_REQ_058, NXV_IMPORT_REQ_059."""
    cause = office_cause(content, "classeur Excel", "Excel 97-2003 (.xls)", ".xlsx", "Excel")
    if cause:
        raise cause
    try:
        return openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True)
    except Exception:   # pas un classeur .xlsx / .xlsm
        raise UnreadableError("classeur Excel illisible (formats .xlsx et .xlsm) : fichier abîmé, protégé ou d'un "
                              "autre format ; l'enregistrer à nouveau au format .xlsx",
                              "l'ouvrir dans Excel et l'enregistrer au format .xlsx ; s'il ne s'ouvre pas, le fichier "
                              "est abîmé") from None


def missing_columns(sheet, missing):
    """Le message d'une feuille dont la ligne 1 n'a pas toutes les colonnes attendues.
    Exigence : NXV_IMPORT_REQ_013."""
    return (f"en-tête non conforme (ligne 1 de la feuille « {sheet} ») : "
            + ("colonnes manquantes" if len(missing) > 1 else "colonne manquante") + " : "
            + ", ".join(f"« {m} »" for m in missing))


def read_table(content, headers) -> dict[str, Any]:
    """Lit le tableau d'un classeur : la feuille dont la ligne 1 contient chaque en-tête attendu (`headers`, texte ->
    champ), dans n'importe quel ordre ; une colonne en trop est ignorée, une ligne vide aussi. Renvoie {"sheet" : la
    feuille lue, "rows" : [{champ: valeur de la cellule, "row": numéro de la ligne}]}. ValueError quand aucune feuille
    n'a les colonnes, ou quand plusieurs les ont (laquelle lire ne se devine pas).
    Exigences : NXV_JUSTIF_REQ_002, NXV_FT_REQ_001, NXV_CONF_REQ_011."""
    workbook = open_workbook(content)
    try:
        found = []
        for name in workbook.sheetnames:
            first = next(workbook[name].iter_rows(max_row=1, values_only=True), ())
            cols, missing = match_header([cell_text(v) for v in first], headers)
            found.append((len(missing), name, cols, missing))
        good = [f for f in found if not f[0]]
        if not good:
            _, name, _, missing = min(found, key=lambda f: f[0])
            raise ValueError(missing_columns(name, missing))
        if len(good) > 1:
            raise ValueError(f"{len(good)} feuilles du classeur ont les colonnes attendues ("
                             + ", ".join(f"« {f[1]} »" for f in good) + ") : n'en garder qu'une")
        _, name, cols, _ = good[0]
        rows = []
        for number, line in enumerate(workbook[name].iter_rows(min_row=2, values_only=True), start=2):
            row = {field: line[k] if k < len(line) else None for field, k in cols.items()}
            if any(cell_text(v).strip() for v in row.values()):
                rows.append({**row, "row": number})
        if not rows:
            raise ValueError(f"aucune ligne à importer dans la feuille « {name} »")
        return {"sheet": name, "rows": rows}
    finally:
        workbook.close()


def at_lines(numbers):
    """« ligne 4 », « lignes 4, 7 » : où sont les lignes d'un problème."""
    numbers = list(dict.fromkeys(numbers))
    return f"ligne{'s' if len(numbers) > 1 else ''} " + ", ".join(str(n) for n in numbers)


def blocking(text, correction, lines=()):
    """Un problème qui fait rejeter le fichier : ce qui ne va pas, la correction et ses lignes. L'import et la
    vérification avant import donnent les mêmes.
    Exigences : NXV_VERIF_REQ_001, NXV_VERIF_REQ_005."""
    return {"text": text, "correction": correction, "place": at_lines(lines) if lines else ""}


def refusal(errors):
    """Le message du rejet d'un fichier, un problème par ligne ; None quand il n'y en a pas.
    Exigence : NXV_IMPORT_REQ_011."""
    if not errors:
        return None
    return (f"{plural(len(errors), 'problème bloquant', 'problèmes bloquants')} : fichier non importé\n"
            + "\n".join(e["text"] + (f" ({e['place']})" if e["place"] else "") for e in errors))
