"""Pages d'aide de NEXUS-V : les règles qu'un fichier doit respecter et les vérifications faites à sa vérification
avant import et à son import, d'après la configuration en cours (en-têtes, format des numéros, release, règles IADT /
MOC, référentiels). La page les ouvre par l'icône d'information de la boîte du fichier.

Les textes décrivent ce que font requirements_db.py (lecture, référence, import) et file_check.py (vérification avant
import) : une règle changée dans ces modules se change aussi ici.
"""
import html
from datetime import datetime

from configuration import headers_in_use, uses_moc
from requirements_db import QUALIFIED

STYLE = """
:root { --text:#1c2330; --muted:#5e6878; --border:#d8dce3; --head:#eef0f4;
  --ko:#b42318; --ko-bg:#fde8e6; --warn:#8a5a00; --warn-bg:#fdf1d6; --ok:#1d7a46; --ok-bg:#e2f4ea;
  --info:#1f5fbf; --info-bg:#e7f1fb; --rej:#6b2fb3; --rej-bg:#efe6fb; }
body { font-family: "Segoe UI", system-ui, sans-serif; color: var(--text); background: #fff; margin: 24px auto;
  max-width: 1100px; padding: 0 16px; font-size: 14px; line-height: 1.5; }
h1 { font-size: 1.6rem; margin: 0 0 4px; color: #0569a3; padding-bottom: 6px; border-bottom: 3px solid #10aed6; }
h2 { font-size: 1.15rem; margin: 30px 0 8px; padding: 7px 12px; color: #0569a3; background: #e8f4fb;
  border-left: 5px solid #0569a3; border-radius: 4px; }
.meta { color: var(--muted); margin: 0 0 16px; }
table { border-collapse: collapse; width: 100%; margin: 8px 0 12px; }
th, td { border: 1px solid var(--border); padding: 6px 8px; text-align: left; vertical-align: top; }
th { background: var(--head); font-weight: 600; }
code { font-family: Consolas, monospace; background: #f3f4f7; padding: 0 4px; border-radius: 4px; word-break: break-all; }
li { margin: 3px 0; }
.badge { display: inline-block; border-radius: 10px; padding: 1px 8px; font-size: .85em; font-weight: 600;
  white-space: nowrap; }
.bloquant { background: var(--ko-bg); color: var(--ko); } .regler { background: var(--warn-bg); color: var(--warn); }
.verifier { background: var(--info-bg); color: var(--info); } .info { background: var(--ok-bg); color: var(--ok); }
.rejete { background: var(--rej-bg); color: var(--rej); }
@media print { body { margin: 0; max-width: none; } h2 { break-after: avoid; } tr { break-inside: avoid; } }
"""
BADGES = {"Bloquant": "bloquant", "À régler": "regler", "Rejeté": "rejete", "À vérifier": "verifier",
          "Information": "info"}
FIELDS = {"id": "numéro de l'exigence", "title": "titre", "releases": "releases de la spécification",
          "validation": "validation", "iadt": "code IADT", "moc": "code MOC", "delegation": "délégation (plateforme)"}


def requirements_rules_html(config) -> str:
    """La page des règles et des vérifications d'un fichier d'exigences, d'après la configuration `config`."""
    e = lambda text: html.escape(str(text))
    code = lambda text: f"<code>{e(text)}</code>"
    badge = lambda label: f'<span class="badge {BADGES[label]}">{e(label)}</span>'
    get = config.get
    release = get("release") or "(non réglée)"
    moc = uses_moc(config)   # sans MOC utilisé, ni colonne MOC, ni règle IADT / MOC
    headers = headers_in_use(get("headers_requirements") or {}, config)
    by_field = {}
    for text, field in headers.items():
        by_field.setdefault(field, []).append(text)
    rules = get("iadt_moc_rules") or {}
    iadt, mocs, platforms = list(get("iadt") or {}), list(get("mocs") or {}), list(get("platforms") or [])
    separator = get("release_separator_regex")

    out = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Fichiers d'exigences : règles et vérifications</title>
<style>{STYLE}</style></head><body>
<h1>Fichiers d'exigences : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>
<li>Le format du fichier est Excel ({code(".xlsx")} ou {code(".xlsm")}). Ce fichier peut avoir plusieurs feuilles :
la feuille qui contient les exigences est choisie par l'utilisateur.</li>
<li><strong>Un fichier, un tome.</strong> Un fichier ne peut faire référence à plusieurs tomes. Le tome impacté
est choisi à l'import (un tome existant, ou un nouveau tome). Si une exigence est déjà dans un autre tome de la base, le fichier est refusé.</li>
<li>La ligne 1 de la feuille porte les en-têtes ; chaque ligne suivante est une exigence.</li>
</ul>

<h2>Les colonnes</h2>
<p>Les colonnes sont trouvées par leur en-tête, dans n'importe quel ordre : un en-tête est reconnu quand la cellule
contient le texte attendu, sans tenir compte des majuscules ni des accents. Chaque colonne ci-dessous est obligatoire ;
une autre colonne est ignorée. Les textes se règlent dans Configuration &gt; Exigences.</p>
<table><thead><tr><th>En-tête attendu</th><th>Contenu</th></tr></thead><tbody>"""]
    for field, label in FIELDS.items():
        texts = by_field.get(field)
        if texts:
            out.append(f"<tr><td>{' ou '.join(code(t) for t in texts)}</td><td>{e(label)}</td></tr>")
    out.append(f"""</tbody></table>

<h2>Chaque ligne</h2>
<ul>
<li><strong>Nom</strong> : obligatoire, l'expression régulière suivante {code(get("requirement_regex"))} recherche le nom de l'exigence.
  Un nom d'exigence hors de ce format est rejeté. Si un même numéro est présent sur plusieurs lignes,
  l'utilisateur choisira la ligne à garder.</li>
<li><strong>Titre</strong> : optionnel, une exigence sans titre est importée, mais signalée.</li>
<li><strong>Specification releases</strong> : les releases de l'exigence, séparées par {code(separator)}. Seules les
  lignes qui contiennent la release de la base ({e(release)}) sont importées ; les autres ne sont pas importées.</li>
<li><strong>Validation releases</strong> : donne la validation de l'exigence dans la release {e(release)}. NEXUS-V résout
la qualification de cette façon :
<ul>
  <li>{code(QUALIFIED)} écrit (quels que soient sa casse et son accent) considère l'exigence comme <em>déjà qualifiée</em></li>
  <li>la release {e(release)} citée considère l'exigence comme <em>à qualifier</em></li>
  <li>autre cas, l'exigence est considérée <em>hors scope</em>.</li>
  </ul>
  Seules les exigences à qualifier sont attendues dans les STDHL et les fiches d'essai.</li>
""")
    if moc:
        out.append(f"""<li><strong>IADT</strong> et <strong>MOC</strong> : obligatoire, les valeurs sont celles de la configuration
  (IADT : {e(", ".join(iadt)) or "aucun"} ; MOC : {e(", ".join(mocs)) or "aucun"}). Une valeur nulle est rejetée.  Le MOC
  doit être l'un de ceux que les règles IADT / MOC attendent pour l'IADT (tableau ci-dessous).
  <table><thead><tr><th>IADT</th><th>MOC attendus</th></tr></thead><tbody>""")
        out += [f"<tr><td>{e(k)}</td><td>{e(' ou '.join(v))}</td></tr>" for k, v in rules.items()]
        if not rules:
            out.append('<tr><td colspan="2">aucune règle : tout MOC de la configuration est accepté</td></tr>')
        out.append("</tbody></table></li>")
    else:
        out.append(f"""<li><strong>IADT</strong> : obligatoire, les valeurs sont celles de la configuration
  (IADT : {e(", ".join(iadt)) or "aucun"}). Une valeur nulle est rejetée. Le MOC n'est pas utilisé (Configuration &gt;
  Paramètres généraux) : la colonne MOC n'est ni recherchée ni lue.</li>""")
    out.append(f"""<li><strong>Délégation</strong> : obligatoire, une seule plateforme. Une plateforme absente de la configuration
  (aujourd'hui : {e(", ".join(platforms)) or "aucune"}) est ajoutée à l'import, et signalée. Les exigences déléguées à
  la plateforme de niveau système ({e(get("system_platform") or "non réglée")}) sont celles que les STDHL doivent
  citer.</li>
</ul>


<h2>L'import</h2>
<ul>
<li>Dans un tome qui a déjà des exigences, l'utilisateur choisit le <strong>remplacement</strong> (le tome devient
  exactement le fichier : ses exigences absentes du fichier sont retirées, avec leur couverture) ou le
  <strong>complément</strong> (les exigences du fichier sont ajoutées ou mises à jour, rien n'est retiré). Les
  différences sont montrées avant d'approuver l'import.</li>
<li>Les exigences supprimées ou modifiées à la main dans la page Exigences par tome sont remplacées par le fichier, qui
  reste la référence ; les faits techniques associés aux exigences sont gardés.</li>
<li>Après l'import, le plan d'acceptation du tome est à recharger, et les STDHL et les fiches d'essai sont relus.</li>
</ul>

<h2>Les vérifications</h2>
<p>Chaque problème a une criticité :</p>
<ul>
  <li><strong>Bloquant</strong> : le fichier est refusé (rien n'est importé)</li>
  <li><strong>À régler</strong> : un choix est demandé à l'import</li>
  <li><strong>Rejeté</strong> : des lignes sont écartées</li>
  <li><strong>À vérifier</strong> : importé, à contrôler ; <strong>Information</strong> : pour mémoire</li>
</ul>

<table><thead><tr><th>Criticité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>""")
    checks = [
        ("Bloquant", "Classeur illisible (pas un classeur Excel .xlsx ou .xlsm).", "Enregistrer le fichier en .xlsx."),
        ("Bloquant", "En-tête non conforme : une colonne attendue manque en ligne 1.",
         "Mettre en ligne 1 les en-têtes attendus (tableau des colonnes)."),
        ("Bloquant", "Référence fausse : IADT ou MOC vide, absent de la configuration ou à plusieurs valeurs, MOC non "
                     "attendu pour l'IADT, délégation vide ou à plusieurs plateformes (chaque ligne est citée)."
         if moc else "Référence fausse : IADT vide, absent de la configuration ou à plusieurs valeurs, délégation vide "
                     "ou à plusieurs plateformes (chaque ligne est citée).",
         "Corriger les lignes citées, ou la configuration (référentiels, règles IADT / MOC)." if moc
         else "Corriger les lignes citées, ou la configuration (référentiels)."),
        ("Bloquant", f"Aucune exigence en release {release}.",
         f"Vérifier la colonne « Specification releases » et la release de la base."),
        ("Bloquant", "Exigences de plusieurs tomes : une exigence du fichier est déjà dans un autre tome de la base.",
         "Un fichier d'exigences ne porte qu'un tome : le scinder, une partie par tome."),
        ("Rejeté", f"Lignes hors de la release {release} (« Specification releases » sans {release})",
         "Rien à faire si c'est voulu ; elles ne sont pas importées."),
        ("Rejeté", "Numéros hors du format des exigences.", "Corriger les numéros."),
        ("À régler", "Numéro présent sur plusieurs lignes.",
         "Ne garder qu'une ligne dans le fichier, ou choisir la ligne à l'import."),
        ("À régler", "Plusieurs fichiers vérifiés ensemble : un même tome concerné par plusieurs fichiers (en "
                     "remplacement, seul le dernier importé resterait) ; une exigence dans plusieurs fichiers.",
         "Réunir les fichiers d'un tome, ou importer les suivants en complément ; retirer l'exigence de l'un des "
         "fichiers."),
        ("À vérifier", "Nouvelle plateforme : une délégation absente de la configuration.",
         "Vérifier son nom : elle est ajoutée à la configuration à l'import."),
        ("À vérifier", "Exigences sans titre.", "Renseigner la colonne Titre."),
        ("À vérifier", "En remplacement : exigences du tome absentes du fichier.",
         "Elles seront retirées de la base, avec leur couverture ; les ajouter au fichier si elles doivent rester."),
        ("Information", "Classeur de plusieurs feuilles : la feuille vérifiée est nommée.",
         "À l'import, choisir la même feuille."),
        ("Information", "Exigences nouvelles (absentes de la base) ; exigences de la base modifiées (titre, release, "
                        + ("IADT, MOC, " if moc else "IADT, ") + "délégation, validation), par champ.", "—"),
    ]
    out += [f"<tr><td>{badge(level)}</td><td>{e(what)}</td><td>{e(fix)}</td></tr>" for level, what, fix in checks]
    out.append(f"""</tbody></table>
<p class="meta">Le rapport donne aussi la couverture avant et après l'import (plan d'acceptation, STDHL, fiches
d'essai) et la répartition des exigences par IADT, {"MOC " if moc else ""}et validation.</p>
</body></html>""")
    return "".join(out)
