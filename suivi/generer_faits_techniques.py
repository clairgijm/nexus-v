#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Classeur des faits techniques du suivi de NEXUS-V par lui-même : un fait technique par lot, qui cite les exigences
encore absentes ou partielles de ce lot dans l'état du code
(nexus-v/documentation/etat-du-code-par-exigence-NEXUS-V.xlsx, colonnes Statut et Lot).
Les exigences « Non vérifiée » ne sont pas citées : elles ne manquent pas.

Le classeur s'importe dans la boîte Faits techniques de la base de suivi : il remplace la liste précédente, un lot
terminé disparaît donc au prochain import. Ni ce script ni la base de suivi ne sont livrés.

Lancement, depuis ce dossier : python generer_faits_techniques.py
Exigences : NXV_CONC_REQ_044, NXV_FT_REQ_001, NXV_FT_REQ_008, NXV_FT_REQ_009.
"""
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font

HERE = Path(__file__).resolve().parent
STATE = HERE.parent / "nexus-v" / "documentation" / "etat-du-code-par-exigence-NEXUS-V.xlsx"
OUT = HERE / "faits-techniques-NEXUS-V.xlsx"
UNMET = ("Absente", "Partielle")
HEADERS = ["Numéro", "Description", "Sévérité", "Exigences"]   # en-têtes par défaut de headers_faits
# Lot de l'état du code : (numéro du fait technique, description, sévérité). Aucun n'est Bloquant : aucun manque
# n'empêche d'utiliser NEXUS-V.
FACTS = {
    "3": ("FT-NXV-LOT03", "Option exigences clés et spéciales absente", "Mineur"),
    "6": ("FT-NXV-LOT06", "Corrections à la main des STDHL et des résultats : renommage, marque, corrections perdues "
                          "sans être signalées", "Majeur"),
    "7": ("FT-NXV-LOT07", "Exports incomplets, résultats Excel des autres plateformes non importés", "Majeur"),
    "8": ("FT-NXV-LOT08", "Configuration et tables de la base : configuration invalide, dossier déplacé, import SQL, "
                          "sauvegarde à la demande", "Majeur"),
    "9": ("FT-NXV-LOT09", "Installeur et livraison : purge, désinstallation, contrôles, note de livraison", "Majeur"),
    "10": ("FT-NXV-LOT10", "Conception du code : une classe par table, SQL hors des classes de données", "Mineur"),
    "11": ("FT-NXV-LOT11", "Preuves : analyses et inspections", "Majeur"),
    "12": ("FT-NXV-LOT12", "Générateur du jeu de test : paramètres et page avec graphiques", "Mineur"),
    "13": ("FT-NXV-LOT13", "Aide en ligne absente", "Mineur"),
    "14": ("FT-NXV-LOT14", "Statistiques du code absentes", "Mineur"),
    "1.6.0": ("FT-NXV-JUSTIF", "Justificatifs : saisie, conservation et suivi incomplets (zone masquée en 1.6.0)",
              "Majeur"),
    "À voir": ("FT-NXV-GEN018", "Information encore portée par la seule couleur à quelques endroits", "Mineur"),
    "1.8.0": ("FT-NXV-180", "Démarrage (port déjà pris, avancement non affiché, bannière sans couleur), fenêtre "
                            "de rédaction de la note de livraison (défilement des parties, texte des commits), "
                            "fichiers de référence du suivi ni produits à la construction ni installés, base "
                            "déplacée sans recherche de dossier ni identifiant de base, et faits techniques absents "
                            "de l'évolution (nombre par sévérité non gardé dans les relevés, ni courbe ni axe à "
                            "droite) ; accueil sans titre ni icône ; tableaux sans filtres par colonne hors des "
                            "pages Exigences et STDHL",
              "Mineur"),
}
# Anomalies trouvées dans une livraison, sans lien avec l'état du code : (numéro, description, sévérité,
# exigences). Une anomalie corrigée est retirée de cette liste.
ANOMALIES = [
    ("FT-NXV-170-001", "Page Exigences : le numéro et l'étiquette de sévérité d'un fait technique ne passent pas "
                       "à la ligne ; la colonne Faits techniques s'élargit et les boutons modifier / supprimer "
                       "sortent de l'écran (défilement horizontal). À corriger dans la 1.8.0.",
     "Mineur", ["NXV_FT_REQ_010"]),
    ("FT-NXV-170-002", "Vérification avant import : environ une requête sur vingt est coupée par le serveur "
                       "(WinError 10054) pendant la lecture de la réponse, alors qu'il a répondu en entier ; "
                       "refaite, elle passe. Cause à chercher.",
     "Mineur", ["NXV_VERIF_REQ_001"]),
    ("FT-NXV-170-003", "STDHL au format 1 lu sans qu'aucune fiche ne soit reconnue (format des fiches de la "
                       "configuration qui ne correspond pas aux noms des tests) : l'import réussit sans message "
                       "visible, aucune ligne n'a de test demandé, et le contrôle des tests demandés est faussé "
                       "(test manquant invisible, résultat NOT RUN au lieu de PARTIALLY PASSED). À corriger dans "
                       "la 1.8.0.",
     "Majeur", ["NXV_IMPORT_REQ_076", "NXV_TRACE_REQ_011"]),
]


def unmet_by_lot(path):
    """{lot: [ID]} des exigences absentes ou partielles de l'état du code, dans l'ordre du classeur.
    Exigence : NXV_CONC_REQ_044."""
    book = openpyxl.load_workbook(path, read_only=True)
    found = {}
    try:
        for row in list(book["Exigences"].iter_rows(values_only=True))[1:]:
            if row[0] and row[3] in UNMET:
                found.setdefault(str(row[6]), []).append(row[0])
    finally:
        book.close()   # un classeur en lecture seule garde son fichier ouvert jusque-là
    return found


def main(state=STATE, out=OUT):
    """Écrit le classeur out d'après l'état du code state (par défaut, celui de documentation/ et le classeur de
    ce dossier) ; un lot de l'état du code sans fait technique prévu arrête le script.
    Exigence : NXV_CONC_REQ_044."""
    found = unmet_by_lot(state)
    unknown = sorted(set(found) - set(FACTS))
    if unknown:
        raise SystemExit(f"lots sans fait technique prévu : {', '.join(unknown)} — compléter FACTS")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Faits techniques"
    ws.append(HEADERS)
    for lot, (number, text, severity) in FACTS.items():
        if found.get(lot):   # un lot terminé n'a plus de fait technique
            ws.append([number, text, severity, ", ".join(found[lot])])
    for number, text, severity, ids in ANOMALIES:
        ws.append([number, text, severity, ", ".join(ids)])
    for col, width in zip("ABCD", (18, 60, 12, 70)):
        ws.column_dimensions[col].width = width
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    wb.properties.creator = wb.properties.lastModifiedBy = "Simone & Marcel Software"
    wb.save(out)
    print(f"{out.name} : {ws.max_row - 1} faits techniques, {sum(len(v) for v in found.values())} exigences")


if __name__ == "__main__":
    main()
