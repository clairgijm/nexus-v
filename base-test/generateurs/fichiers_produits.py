"""Liste des fichiers écrits par un générateur du jeu de test, gardée d'une génération à l'autre : la suivante ne retire
que ces fichiers, jamais ceux que l'utilisateur a ajoutés à côté (exemples réels, gabarits, essais).

La liste est un fichier JSON à côté des générateurs (fichiers-produits.json, fichiers-produits-erreurs.json) : les
chemins, relatifs au dossier base-test. Sans elle, rien n'est retiré : les fichiers de même nom sont seulement réécrits.
"""
import json
from pathlib import Path


class ProducedFiles:
    """Les fichiers d'un générateur : `clear` retire ceux de la génération précédente, `add` note chaque fichier
    écrit, `save` enregistre la nouvelle liste.
    Exigence : NXV_JEU_REQ_008."""

    def __init__(self, base, name):
        self.base = Path(base).resolve()
        self.path = self.base / "generateurs" / name
        self.files = set()

    def clear(self):
        """Retire les fichiers de la génération précédente. Un chemin hors du dossier base-test est laissé de côté.
        Exigence : NXV_JEU_REQ_008."""
        if not self.path.is_file():
            return
        for name in json.loads(self.path.read_text(encoding="utf-8")):
            old = (self.base / name).resolve()
            if self.base in old.parents:
                old.unlink(missing_ok=True)

    def add(self, path):
        """Note un fichier que le générateur va écrire (son dossier est créé) et renvoie son chemin."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        self.files.add(path.resolve().relative_to(self.base).as_posix())
        return path

    def save(self):
        """Enregistre la liste des fichiers écrits, dans l'ordre alphabétique."""
        self.path.write_text(json.dumps(sorted(self.files), ensure_ascii=False, indent=1) + "\n", encoding="utf-8",
                             newline="\n")
