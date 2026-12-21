"""Enregistrement des classeurs Excel des générateurs du jeu de test, avec des dates fixes : openpyxl met l'heure de la
sauvegarde dans les propriétés du document et dans les entrées du zip, si bien qu'un classeur au contenu inchangé
changerait à chaque génération."""
import re
import zipfile

FIXED_DATE = "2026-01-01T00:00:00Z"
FIXED_ZIP_TIME = (2026, 1, 1, 0, 0, 0)


def save_workbook(wb, path):
    """Enregistre le classeur `wb` dans `path` avec des dates fixes (propriétés du document et entrées du zip).
    Exigence : NXV_JEU_REQ_004."""
    wb.save(path)
    with zipfile.ZipFile(path) as z:
        entries = [(info, z.read(info.filename)) for info in z.infolist()]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as w:
        for info, data in entries:
            if info.filename == "docProps/core.xml":
                data = re.sub(r"(<dcterms:(?:created|modified)[^>]*>)[^<]*", rf"\g<1>{FIXED_DATE}",
                              data.decode("utf-8")).encode("utf-8")
            info.date_time = FIXED_ZIP_TIME
            w.writestr(info, data)
