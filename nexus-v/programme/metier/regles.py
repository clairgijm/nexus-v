#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Pages d'aide de NEXUS-V : les règles qu'un fichier doit respecter et les vérifications faites à sa vérification
avant import et à son import, d'après la configuration en cours (en-têtes, format des numéros, release, règles IADT /
MOC, référentiels). La page les ouvre par l'icône d'information de la boîte du fichier.

Les textes décrivent ce que font requirements_db.py (lecture, référence, import) et file_check.py (vérification avant
import) : une règle changée dans ces modules se change aussi ici.
"""
import html

from donnees.configuration import HEADER_FIELDS, headers_in_use, uses_moc
from metier.couleurs import report_css
from donnees.requirements_db import QUALIFIED

# Les couleurs des états viennent de couleurs.report_css, d'après le jeu choisi.
STYLE = """
:root { --text:#1c2330; --muted:#5e6878; --border:#d8dce3; --head:#eef0f4; }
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
@media print { body { margin: 0; max-width: none; } h2 { break-after: avoid; } tr { break-inside: avoid; } }
"""
BADGES = {"Bloquant": "bloquant", "Dérogation": "derogation", "À régler": "regler", "Ignoré": "ignore",
          "À vérifier": "verifier",
          "Information": "info"}


def row(level) -> str:
    """L'ouverture d'une ligne du tableau des vérifications : en orange clair pour une dérogation.
    Exigences : NXV_VERIF_REQ_010, NXV_VERIF_REQ_013."""
    return '<tr class="waived">' if level == "Dérogation" else "<tr>"


FIELDS = {"id": "numéro de l'exigence", "title": "titre", "releases": "releases de la spécification",
          "validation": "validation", "iadt": "code IADT", "moc": "code MOC", "delegation": "délégation (plateforme)",
          "is_key": "exigence clé (facultative)", "is_special": "exigence spéciale (facultative)"}


def requirements_rules_html(config) -> str:
    """La page des règles et des vérifications d'un fichier d'exigences, d'après la configuration `config`.
    Exigence : NXV_VERIF_REQ_010."""
    e = lambda value: html.escape(str(value))
    code = lambda value: f"<code>{e(value)}</code>"
    badge = lambda kind: f'<span class="badge {BADGES[kind]}">{e(kind)}</span>'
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
<style>{STYLE}{report_css(config)}</style></head><body>
<h1>Fichiers d'exigences : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>
<li>Le format du fichier est Excel ({code(".xlsx")} ou {code(".xlsm")}). Ce fichier peut avoir plusieurs feuilles :
la feuille qui contient les exigences est choisie par l'utilisateur.</li>
<li><strong>Un fichier, un tome.</strong> Un fichier ne peut faire référence à plusieurs tomes. Le tome impacté
est choisi à l'import (un tome existant, ou un nouveau tome). Si une exigence est déjà dans un autre tome de la base, le fichier est rejeté.</li>
<li>La ligne 1 de la feuille porte les en-têtes ; chaque ligne suivante est une exigence.</li>
</ul>

<h2>Les colonnes</h2>
<p>Les colonnes sont trouvées par leur en-tête, dans n'importe quel ordre : un en-tête est reconnu quand la cellule
contient le texte attendu, sans tenir compte des majuscules ni des accents. Chaque colonne ci-dessous est obligatoire,
sauf celles marquées facultatives ; une autre colonne est ignorée. Les textes se règlent dans Configuration &gt; Exigences.</p>
<table><thead><tr><th>En-tête attendu</th><th>Contenu</th></tr></thead><tbody>"""]
    for field, label in FIELDS.items():
        texts = by_field.get(field) or []
        if texts:
            out.append(f"<tr><td>{' ou '.join(map(code, texts))}</td><td>{e(label)}</td></tr>")
    out.append(f"""</tbody></table>

<h2>Chaque ligne</h2>
<ul>
<li><strong>Nom</strong> : obligatoire, l'expression régulière suivante {code(get("requirement_regex"))} recherche le nom de l'exigence.
  Un nom d'exigence hors de ce format est ignoré. Si un même numéro est présent sur plusieurs lignes,
  l'utilisateur choisira la ligne à garder.</li>
<li><strong>Titre</strong> : obligatoire ; une ligne sans nom ou sans titre est ignorée, et signalée.</li>
<li><strong>Specification releases</strong> : les releases de l'exigence, séparées par {code(separator)}. Seules les
  lignes qui contiennent la release de la base ({e(release)}) sont importées ; les autres ne sont pas importées.</li>
<li><strong>Validation releases</strong> : donne la validation de l'exigence dans la release {e(release)}. NEXUS-V résout
la qualification de cette façon :
<ul>
  <li>{code(QUALIFIED)} écrit (quels que soient sa casse et son accent) considère l'exigence comme <em>déjà qualifiée</em></li>
  <li>la release {e(release)} citée considère l'exigence comme <em>à qualifier</em></li>
  <li>autre cas, l'exigence est considérée <em>hors scope</em>.</li>
  </ul>
  Seules les exigences à qualifier sont attendues dans les STDHL et les fichiers de résultats.</li>
""")
    if moc:
        out.append(f"""<li><strong>IADT</strong> et <strong>MOC</strong> : obligatoire, les valeurs sont celles de la configuration
  (IADT : {e(", ".join(iadt)) or "aucun"} ; MOC : {e(", ".join(mocs)) or "aucun"}). Une valeur nulle est rejetée.  Le MOC
  doit être l'un de ceux que les règles IADT / MOC attendent pour l'IADT (tableau ci-dessous).
  <table><thead><tr><th>IADT</th><th>MOC attendus</th></tr></thead><tbody>""")
        # Chaque IADT de la configuration a au moins un MOC attendu (NXV_IMPORT_REQ_065) ; un IADT sans règle, d'une
        # configuration ancienne, est montré : ses exigences sont rejetées.
        out += [f"<tr><td>{e(k)}</td><td>{e(' ou '.join(rules.get(k) or [])) or 'aucun : exigence rejetée'}</td></tr>"
                for k in iadt]
        out.append("</tbody></table></li>")
    else:
        out.append(f"""<li><strong>IADT</strong> : obligatoire, les valeurs sont celles de la configuration
  (IADT : {e(", ".join(iadt)) or "aucun"}). Une valeur nulle est rejetée. Le MOC n'est pas utilisé (Configuration &gt;
  Général) : la colonne MOC n'est ni recherchée ni lue.</li>""")
    out.append(f"""<li><strong>Délégation</strong> : obligatoire, une seule plateforme. Une plateforme absente de la configuration
  (aujourd'hui : {e(", ".join(platforms)) or "aucune"}) est ajoutée à l'import, et signalée. Les exigences déléguées à
  la plateforme de niveau système ({e(get("system_platform") or "non réglée")}) sont celles que les STDHL doivent
  citer.</li>
<li><strong>Clé</strong> et <strong>Spéciale</strong> : facultatives. L'exigence est clé (ou spéciale) quand la cellule
  contient {code("oui")}, quelle que soit sa casse ; elle ne l'est pas pour une cellule vide ou toute autre valeur, ni
  quand la colonne est absente du fichier (signalé à la vérification).</li>
</ul>


<h2>L'import</h2>
<ul>
<li>Dans un tome qui a déjà des exigences, le fichier <strong>remplace</strong> le tome : ses exigences absentes du
  fichier sont retirées, avec leur couverture. Les différences sont montrées avant d'approuver l'import.</li>
<li>Les corrections faites à la main dans la page Exigences (exigence modifiée ou supprimée) sont remplacées par le
  fichier et signalées. Les exigences ajoutées à la main absentes du fichier sont gardées, sauf si l'utilisateur choisit
  de les supprimer à l'import. Les faits techniques associés aux exigences qui restent dans le tome sont gardés.</li>
<li>Après l'import, le plan d'acceptation du tome est à réimporter, et les STDHL et les fichiers de résultats sont
  relus.</li>
</ul>

<h2>Les vérifications</h2>
<p>Chaque problème a une sévérité :</p>
<ul>
  <li><strong>Bloquant</strong> : le fichier est rejeté (rien n'est importé)</li>
  <li><strong>À régler</strong> : un choix est demandé à l'import</li>
  <li><strong>Ignoré</strong> : des lignes ne sont pas importées</li>
  <li><strong>À vérifier</strong> : importé, à contrôler ; <strong>Information</strong> : pour mémoire</li>
</ul>

<table><thead><tr><th>Sévérité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>""")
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
        ("Ignoré", f"Lignes hors de la release {release} (« Specification releases » sans {release})",
         "Rien à faire si c'est voulu ; elles ne sont pas importées."),
        ("Ignoré", "Numéros hors du format des exigences.", "Corriger les numéros."),
        ("Ignoré", "Lignes sans ID ou sans titre.", "Renseigner l'ID et le titre."),
        ("À régler", "Numéro présent sur plusieurs lignes.",
         "Ne garder qu'une ligne dans le fichier, ou choisir la ligne à l'import."),
        ("À régler", "Plusieurs fichiers vérifiés ensemble : un même tome concerné par plusieurs fichiers (seul le "
                     "dernier importé resterait) ; une exigence dans plusieurs fichiers.",
         "Réunir les fichiers d'un tome ; retirer l'exigence de l'un des fichiers."),
        ("À régler", "Exigences ajoutées à la main dans la base et absentes du fichier.",
         "À l'import, choisir de les garder (par défaut) ou de les supprimer."),
        ("À vérifier", "Nouvelle plateforme : une délégation absente de la configuration.",
         "Vérifier son nom : elle est ajoutée à la configuration à l'import."),
        ("À vérifier", "Exigences sans titre.", "Renseigner la colonne Titre."),
        ("À vérifier", "Colonne « Clé » ou « Spéciale » absente du fichier.",
         "La valeur est « non » pour toutes ses exigences ; ajouter la colonne si certaines sont clés ou spéciales."),
        ("À vérifier", "Exigences du tome absentes du fichier.",
         "Elles seront retirées de la base, avec leur couverture ; les ajouter au fichier si elles doivent rester."),
        ("À vérifier", "Corrections faites à la main dans la base (exigence modifiée, supprimée, ou ajoutée et présente "
                       "dans le fichier), remplacées par le fichier.",
         "Refaire la correction dans le fichier, ou de nouveau à la main après l'import."),
        ("Information", "Classeur de plusieurs feuilles : la feuille vérifiée est nommée.",
         "À l'import, choisir la même feuille."),
        ("Information", "Exigences nouvelles (absentes de la base) ; exigences de la base modifiées (titre, release, "
                        + ("IADT, MOC, " if moc else "IADT, ") + "délégation, validation, clé, spéciale), par champ.", "—"),
    ]
    out += [f"{row(level)}<td>{badge(level)}</td><td>{e(what)}</td><td>{e(fix)}</td></tr>" for level, what, fix in checks]
    out.append(f"""</tbody></table>
<p class="meta">Le rapport donne aussi la couverture avant et après l'import (plan d'acceptation, STDHL,
résultats) et la répartition des exigences par IADT, {"MOC " if moc else ""}et validation.</p>
</body></html>""")
    return "".join(out)



PLAN_FIELDS = {"exigence": "numéros des exigences (le titre n'est pas lu ; une cellule peut en citer plusieurs)",
               "iadt": "code IADT", "moc": "code MOC", "delegation": "délégation (plateforme)",
               "validation": "validation de l'exigence"}


def plans_rules_html(config) -> str:
    """La page des règles et des vérifications d'un plan d'acceptation, d'après la configuration `config`. Elle décrit
    ce que font plans_db.py (lecture, comparaison, import) et file_check.check_plans (vérification avant import).
    Exigence : NXV_VERIF_REQ_010."""
    e = lambda value: html.escape(str(value))
    code = lambda value: f"<code>{e(value)}</code>"
    badge = lambda kind: f'<span class="badge {BADGES[kind]}">{e(kind)}</span>'
    get = config.get
    moc = uses_moc(config)   # sans MOC utilisé, la colonne MOC n'est ni recherchée ni comparée
    every = get("headers_plan") or {}
    headers = headers_in_use(every, config)
    by_field = {}
    for text, field in headers.items():
        by_field.setdefault(field, []).append(text)
    checked = [t for t, f in every.items() if f == "check"]
    ignored = [t for t, f in every.items() if f == "ignore"]
    compared = "IADT, MOC, délégation et validation" if moc else "IADT, délégation et validation"

    out = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Plans d'acceptation : règles et vérifications</title>
<style>{STYLE}{report_css(config)}</style></head><body>
<h1>Plans d'acceptation : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>
<li>Le format du fichier est Word ({code(".docx")} ou {code(".docm")}).</li>
<li><strong>Vérification seule.</strong> Un plan est comparé aux exigences de son tome, et
  rejeté à la moindre différence. Accepté, NEXUS-V garde sa copie, son rapport et sa traçabilité (pour chaque exigence,
  ses lignes dans le document).</li>
<li><strong>Un plan est associé à un tome.</strong> Le tome est déduit des exigences de la base que le plan cite.</li>
<li>Avant d'importer un plan : la release de la base est réglée, le plan d'acceptation est retenu dans le processus
  (Configuration &gt; Général) et les exigences de son tome sont importées.</li>
</ul>

<h2>Les tableaux</h2>
<p>Un tableau qui comporte une <strong>première ligne</strong> avec l'en-tête de la colonne des exigences et au moins un autre colonne prévue est lu.
Les colonnes sont trouvées dans n'importe quel ordre, sans tenir compte des majuscules ni des accents ; les textes attendus des en-têtes se
règlent dans Configuration &gt; Plan d'acceptation. Un tableau de plan auquel il manque une colonne attendue est rejeté.</p>
<table><thead><tr><th>En-tête attendu</th><th>Contenu</th></tr></thead><tbody>"""]
    for field, label in PLAN_FIELDS.items():
        texts = by_field.get(field) or []
        if texts:
            out.append(f"<tr><td>{' ou '.join(map(code, texts))}</td><td>{e(label)}</td></tr>")
    out += [f"<tr><td>{code(t)}</td><td>colonne attendue, non lue</td></tr>" for t in checked]
    out.append("</tbody></table>")
    if ignored:
        out.append(f'<p class="meta">Colonnes documentées, ni attendues ni lues : {", ".join(code(t) for t in ignored)}.'
                   "</p>")
    moc_text = " et <strong>MOC</strong>" if moc else ""
    out.append(f"""
<h2>Chaque ligne</h2>
<ul>
<li>Les lignes vides et les lignes d'en-tête répétées dans le tableau sont sautées.</li>
<li><strong>Exigence</strong> : les numéros d'exigence de la cellule, au format {code(get("requirement_regex"))}.</li>
<li><strong>IADT</strong>{moc_text} : les codes, en majuscules, séparés par {code(get("code_separator_regex"))}.</li>
<li><strong>Délégation</strong> : la plateforme, telle qu'écrite.</li>
<li><strong>Validation</strong> : {code(get("plan_validation_to_qualify"))} pour une exigence à qualifier,
  {code(get("plan_validation_qualified"))} pour une exigence déjà qualifiée, {code(get("plan_validation_out_of_scope"))}
  pour une exigence hors scope (sans tenir compte des majuscules ni des accents).</li>
<li><strong>Une exigence n'apparaît qu'une fois</strong> : citée sur plusieurs fois même avec les mêmes valeurs, le plan est rejeté.</li>
</ul>

<h2>La comparaison avec les exigences du tome</h2>
<p>Le fichier d'exigences est la référence : le plan doit le reproduire exactement pour son tome. <strong>Chaque
écart ci-dessous est Bloquant</strong> : le plan est rejeté.</p>
<ul>
<li><strong>Toutes les exigences du tome</strong> sont dans le plan : une exigence du tome absente est Bloquant (les
  exigences supprimées à la main dans la page Exigences par tome ne sont pas exigées).</li>
<li>Un numéro qui n'est pas une exigence de la base, ou une exigence d'un autre tome, est Bloquant.</li>
<li>Les valeurs sont comparées au fichier d'exigences ({compared}), une seule valeur par cellule.
  La délégation est comparée sans tenir compte des majuscules ni des accents. La validation
  comparée est celle du fichier d'exigences : une exigence à qualifier associée à un fait technique reste « à
  qualifier » dans le plan.</li>
</ul>

<h2>L'import</h2>
<ul>
<li>Accepté, le plan remplace toutes les données de son tome, quel que soit leur nom ; l'étape Plan est OK pour
  toutes les exigences du tome.</li>
<li>Si le fichier référence des exigences de différents plans, il est rejeté.</li>
<li>Quand les exigences du tome changent (import, modification à la main, fichier d'exigences retiré), le plan est
  <strong>à réimporter</strong> : le tome revient à l'étape des exigences jusqu'à l'import d'un plan cohérent.</li>
</ul>

<h2>Les vérifications</h2>
<p>Chaque problème a une sévérité : <strong>Bloquant</strong>, le plan est rejeté (rien n'est importé) ;
<strong>À régler</strong>, un choix est à faire ; <strong>Information</strong>, pour mémoire.</p>
<table><thead><tr><th>Sévérité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>""")
    checks = [
        ("Bloquant", "Fichier illisible, ou aucun tableau de plan valide.",
         "Mettre en première ligne d'un tableau les en-têtes attendus (tableau ci-dessus)."),
        ("Bloquant", "Tableau de plan incomplet : une colonne attendue manque à son en-tête.",
         "Compléter les en-têtes du tableau, ou le retirer s'il ne fait pas partie du plan."),
        ("Bloquant", "Aucune exigence du plan dans la base.",
         "Importer d'abord les exigences du tome, ou corriger les numéros."),
        ("Bloquant", "Numéros qui ne sont pas des exigences de la base.", "Retirer ces lignes, ou corriger les numéros."),
        ("Bloquant", "Exigences d'un autre tome : un plan a toutes les exigences d'un tome et uniquement de ce tome.",
         "Retirer ces lignes : elles vont dans le plan de leur tome."),
        ("Bloquant", "Exigences citées plus d'une fois dans le plan (plusieurs lignes, ou deux fois dans une "
                     "cellule), même avec les mêmes valeurs.",
         "Ne garder qu'une ligne par exigence."),
        ("Bloquant", "Exigences du tome absentes du plan.",
         "Ajouter une ligne pour chacune, avec la référence du fichier d'exigences."),
        ("Bloquant", f"{compared[0].upper()}{compared[1:]} différents de ceux du fichier d'exigences, ou plusieurs "
                     "valeurs dans une cellule (chaque exigence et sa ligne sont citées).",
         "Mettre la valeur du fichier d'exigences, une seule par cellule."),
        ("Bloquant", "Un tome concerné par plusieurs plans de la même sélection.", "N'en importer qu'un."),
        ("À régler", "Le même fichier sélectionné plusieurs fois.", "N'en garder qu'un."),
        ("Information", "Le plan remplace le plan du tome déjà importé.", "—"),
    ]
    out += [f"{row(level)}<td>{badge(level)}</td><td>{e(what)}</td><td>{e(fix)}</td></tr>" for level, what, fix in checks]
    out.append("""</tbody></table>
<p class="meta">Le rapport donne aussi le tome du plan, le nombre d'exigences lues et la couverture avant et après le
import.</p>
</body></html>""")
    return "".join(out)



def stdhl_rules_html(config) -> str:
    """La page des règles et des vérifications d'un STDHL, d'après la configuration `config`. Elle décrit ce que font
    stdhl_db.py (lecture des formats 1 et 2, import) et file_check.check_stdhl (vérification avant import).
    Exigence : NXV_VERIF_REQ_010."""
    e = lambda value: html.escape(str(value))
    code = lambda value: f"<code>{e(value)}</code>"
    badge = lambda kind: f'<span class="badge {BADGES[kind]}">{e(kind)}</span>'
    get = config.get
    every = get("headers_stdhl") or {}
    requirements_header = [t for t, f in every.items() if f == "requirements"]
    checked = [t for t, f in every.items() if f == "check"]
    ignored = [t for t, f in every.items() if f == "ignore"]
    system = get("system_platform") or ""
    system_text = e(system) if system else "(non réglée : Configuration &gt; Général)"
    skip_gaps = bool(get("stdhl2_skip_gaps"))
    gaps_level = "Dérogation" if skip_gaps else "Bloquant"
    # Options (les deux formats) : exigence inconnue et exigence d'une autre plateforme seulement signalées, et non
    # importées.
    skip_unknown = bool(get("stdhl_skip_unknown"))
    skip_other = bool(get("stdhl_skip_other_platform"))
    ticked = lambda on: "coché" if on else "décoché"

    out = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>STDHL : règles et vérifications</title>
<style>{STYLE}{report_css(config)}</style></head><body>
<h1>STDHL : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>
<li>Le format du fichier est Word ({code(".docx")} ou {code(".docm")}). Deux formats sont reconnus : le format 1
  (des tableaux, un document par tome) et le format 2 (un document pour tous les tomes, en texte).</li>
<li>Ce sont les exigences qu'il cite qui le relient aux tomes. Il s'applique à la release de la base.</li>
<li>Un STDHL spécifie les exigences de la <strong>plateforme de niveau système</strong> ({system_text}) : pour chaque
  exigence citée, NEXUS-V mémorise le test demandé.</li>
<li>Avant d'importer un STDHL : la release de la base et la plateforme de niveau système sont réglées, le STDHL est
  retenu dans le processus (Configuration &gt; Général) et les exigences sont importées. Sans plateforme de
  niveau système, le STDHL est rejeté.</li>
</ul>

<h2>Format 1 : un document STDHL par fonction</h2>
<ul>
<li><strong>Les tests</strong> : un paragraphe reconnu par {code(get("fiche_regex"))} ouvre un test (fiche SYS_) ;
  chaque tableau qui suit appartient à ce test, jusqu'au suivant.</li>
<li><strong>Les tableaux</strong> : un tableau est reconnu quand sa <strong>première ligne</strong> porte
  l'en-tête de la colonne des exigences ({" ou ".join(code(t) for t in requirements_header)}). Il doit alors avoir
  toutes les colonnes attendues{(" (" + ", ".join(code(t) for t in checked) + ")") if checked else ""} ; sinon il est
  laissé de côté et signalé, sans arrêter la lecture. Les en-têtes sont trouvés dans n'importe quel ordre, sans tenir
  compte des majuscules ni des accents (Configuration &gt; STDHL).{(" Colonnes documentées, ni attendues ni lues : "
  + ", ".join(code(t) for t in ignored) + ".") if ignored else ""}</li>
<li><strong>Chaque ligne</strong> : les numéros d'exigence de la cellule des exigences, au format
  {code(get("requirement_regex"))}, sont enregistrés avec le test qui précède le tableau.</li>
<li>Un tableau placé avant tout test, ou un tableau sans aucun numéro d'exigence reconnu, est une anomalie du document
  (signalée, pas un refus).</li>
</ul>

<h2>Format 2 : un document pour tous les STDHL</h2>
<ul>
<li><strong>Les tests</strong> : un titre reconnu par {code(get("stdhl2_test_regex"))} ouvre un test, un nom de test répété est signalé.</li>
<li><strong>Les exigences associées</strong> : la liste qui suit le libellé {code(get("stdhl2_requirements_label"))} ;
  la fin de la liste la termine.</li>
<li><strong>Les test cases</strong> : un paragraphe reconnu par {code(get("stdhl2_test_case_regex"))} ouvre un test
  case ; les exigences citées dans ses phases sont sa couverture. La couverture d'un test est l'ensemble des exigences
  de ses test cases sont enregistrés.</li>
<li><strong>La cohérence</strong> : On vérifie la cohérence entre les exigences associées d'un test et celles de ses test cases.
  Un écart est considéré comme <strong>{e(gaps_level)}</strong> (
  {"le fichier est importé" if skip_gaps else "le fichier est rejeté"} ;
  réglage « Ne pas bloquer sur un écart », Configuration &gt; STDHL, {"coché" if skip_gaps else "décoché"}).</li>
<li>Les test cases du STDHL sont ceux que l'on attend dans les fichiers de résultats de la plateforme de niveau
  système :
  à l'import d'un fichier de résultats, un test case que le STDHL ne demande pas pour ce test est importé, et
  signalé dans le
  rapport du fichier (Information).</li>
</ul>

<h2>Les exigences citées</h2>
<ul>
<li>Un numéro qui n'est pas une exigence de la base fait rejeter le fichier, sauf avec le réglage « Ignorer les exigences
  inconnues » (Configuration &gt; STDHL, {ticked(skip_unknown)}, les deux formats) : le numéro
  est alors signalé (Dérogation) et n'est pas importé.</li>
<li>Une exigence déléguée à une autre plateforme que la plateforme de niveau système fait rejeter le fichier, sauf avec le
  réglage « Ignorer les exigences d'une autre plateforme » (Configuration &gt; STDHL, {ticked(skip_other)}, les deux
  formats) : l'exigence est alors signalée (Dérogation) et n'est pas importée.</li>
<li>Une exigence qualifiée ou hors scope n'est pas attendue dans un STDHL : elle est signalée.</li>
<li>Toute exigence à qualifier déléguée à la plateforme de niveau système doit être citée par un STDHL : celles qui ne
  le seraient par aucun sont signalées, tome par tome.</li>
<li>Une exigence peut être spécifiée dans plusieurs STDHL : rien n'est signalé. Les tests demandés par chaque STDHL
  s'additionnent : chacun doit être trouvé dans les fichiers de résultats.</li>
</ul>

<h2>L'import</h2>
<ul>
<li>Le STDHL s'ajoute aux STDHL de la base ; un fichier STDHL de même nom est remplacé.</li>
<li>Dans la page STDHL, une ligne peut être modifiée, supprimée (gardée barrée) ou rétablie à la main ; une ligne ne
  s'ajoute pas à la main. Ces changements sont gardés quand le fichier est relu.</li>
<li>Quand un STDHL est importé, retiré ou modifié à la main, les fichiers de résultats déjà importés sont relus avec ses
  règles (tests et test cases demandés).</li>
</ul>

<h2>Les vérifications</h2>
<p>Chaque problème a une sévérité : <strong>Bloquant</strong>, le STDHL est rejeté (rien n'est importé) ;
<strong>Dérogation</strong>, règle bloquante dont la configuration lève le rejet : signalée, et le fichier n'est pas rejeté
pour cette règle ;
<strong>À régler</strong>, un choix est à faire ; <strong>À vérifier</strong>, importé, à contrôler ;
<strong>Information</strong>, pour mémoire.</p>
<table><thead><tr><th>Sévérité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>"""]
    checks = [
        ("Bloquant", "Fichier illisible, ou format 1 ou 2 non trouvé.",
         "Vérifier les en-têtes des tableaux, ou les réglages du format 2 (Configuration > STDHL)."),
        ("Bloquant", "Plateforme de niveau système non réglée (vérification et import rejetés).",
         "La choisir dans Configuration > Général."),
        ("Dérogation" if skip_unknown else "Bloquant",
         "Exigences inconnues de la base"
         + (", non importées (réglage « Ignorer les exigences inconnues » coché)." if skip_unknown else "."),
         "Corriger les numéros, ou importer d'abord ces exigences."),
        ("Dérogation" if skip_other else "Bloquant",
         "Exigences déléguées à une autre plateforme que la plateforme de niveau système"
         + (", non importées (réglage « Ignorer les exigences d'une autre plateforme » coché)." if skip_other else "."),
         "Les retirer du STDHL, ou corriger la délégation dans le fichier d'exigences."),
        (gaps_level, "Format 2 : exigences associées d'un test absentes de ses test cases, ou citées dans ses test "
                     "cases mais absentes des exigences associées.",
         "Mettre dans les exigences associées exactement les exigences des test cases."),
        ("À régler", "Le même fichier sélectionné plusieurs fois.", "N'en garder qu'un."),
        ("À vérifier", "Anomalies du document : tableau laissé de côté (colonne manquante), tableau sans test avant lui, "
                       "aucun numéro d'exigence reconnu, nom de test répété, test sans exigence.",
         "Corriger le document."),
        ("À vérifier", "Exigences sans test SYS_ (format 1 : tableau placé avant tout test).",
         "Placer le tableau sous le paragraphe de son test."),
        ("À vérifier", "Exigences de la plateforme de niveau système citées dans aucun STDHL, ou qui ne le seraient plus "
                       "après l'import (le fichier remplace un STDHL de même nom qui les citait).",
         "Les ajouter à ce STDHL ou à un autre."),
        ("Information", "Exigences qualifiées ou hors scope citées par ce STDHL.", "Les retirer si elles ne sont pas à "
                                                                                     "spécifier."),
        ("Information", "Un fichier STDHL de même nom est déjà importé : l'import le remplacera.", "—"),
        ("Information", "Exigences citées par ce fichier et par aucun STDHL déjà importé ; exigences de la base "
                        "au test "
                        "demandé modifié.", "—"),
    ]
    out += [f"{row(level)}<td>{badge(level)}</td><td>{e(what)}</td><td>{e(fix)}</td></tr>" for level, what, fix in checks]
    out.append("""</tbody></table>
<p class="meta">Le rapport donne aussi le format reconnu, le nombre de tests, de test cases et d'exigences, les tomes
concernés et la couverture avant et après l'import.</p>
</body></html>""")
    return "".join(out)


# noinspection DuplicatedCode
def robot_rules_html(config) -> str:
    """La page des règles et des vérifications d'une fiche Robot, d'après la configuration `config`. Elle décrit ce
    que font robot_db.py (lecture, import) et file_check.check_robot (vérification avant import).
    Exigence : NXV_VERIF_REQ_010."""
    e = lambda value: html.escape(str(value))
    code = lambda value: f"<code>{e(value)}</code>"
    badge = lambda kind: f'<span class="badge {BADGES[kind]}">{e(kind)}</span>'
    get = config.get
    system = get("system_platform") or ""
    system_text = e(system) if system else "(non réglée : Configuration &gt; Général)"
    skip_unknown = bool(get("robot_skip_unknown"))
    skip_other = bool(get("robot_skip_other_platform"))
    skip_gaps = bool(get("robot_skip_gaps"))
    with_stdhl = bool(get("process_stdhl"))
    ticked = lambda on: "coché" if on else "décoché"
    tag = get("robot_requirements_tag")
    keyword = get("robot_documentation_keyword")
    param = (get("robot_requirements_param") or "") + "="
    example = (f"*** Settings ***\n{keyword}    @title: Synchronisation au démarrage\n"
               f"...    {tag} ${{liste_1}},\n...    SSS_TOME1_REQ_015\n\n"
               f"{get('robot_variables_section')}\n${{liste_1}}    SSS_TOME1_REQ_004, SSS_TOME1_REQ_012\n\n"
               f"{get('robot_test_cases_section')}\nSynchronisation au démarrage\n"
               f"    Démarrer le système    {param}${{liste_1}}    timeout=30\n"
               f"    Vérifier l'horloge\n    ...    {param}SSS_TOME1_REQ_015")

    out = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Fiches Robot : règles et vérifications</title>
<style>{STYLE}{report_css(config)}</style></head><body>
<h1>Fiches Robot : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>
<li>Une fiche Robot est un fichier Robot Framework ({code(".robot")}) : le code qui produit les fichiers de
  résultats XML.
  C'est l'étape Robot du processus, entre le STDHL et les fichiers de résultats ; elle est facultative
  (Configuration &gt;
  Général).</li>
<li>Une fiche Robot est un <strong>test</strong> de la <strong>plateforme de niveau système</strong> ({system_text}) :
  son nom est celui du fichier, sans {code(".robot")} (une date en tête est laissée de côté :
  {code(get("robot_test_name_regex"))}, groupe 1).</li>
<li>Avant d'importer une fiche Robot : la release de la base et la plateforme de niveau système sont réglées, l'étape
  Robot est retenue dans le processus et les exigences sont importées.</li>
</ul>

<h2>Lecture</h2>
<ul>
<li><strong>La syntaxe</strong> est celle de Robot Framework : les mots d'une ligne sont séparés par deux espaces ou
  plus, ou par une tabulation ; une ligne de suite commence par {code("...")} suivi d'un séparateur.</li>
<li><strong>Les exigences de la fiche</strong> (déclarées) sont dans la documentation de la section
  {code("*** Settings ***")} : le réglage {code(keyword)} et ses lignes de suite. Elle porte des balises
  {code("@nom:")} ; seule {code(tag)} est lue : ses exigences sont les mots qui la suivent, jusqu'à la balise suivante.
  La documentation d'un test case n'est pas lue. C'est la liste que la traçabilité retient.</li>
<li><strong>Les test cases</strong> sont dans la section {code(get("robot_test_cases_section"))}, jusqu'à la section
  suivante : une ligne qui commence au début de la ligne ouvre un test case, les lignes décalées sont son code.</li>
<li><strong>Les exigences codées</strong> d'un test case sont celles de l'argument {code(param + "…")} de ses appels
  de mots clés, sur la ligne de l'appel ou une de ses lignes de suite ; sans espace avant le signe =, comme le veut
  Robot Framework. Les test cases d'une exigence sont ceux qui la codent.</li>
<li><strong>Les exigences</strong> sont écrites en clair, ou par des variables {code("${nom}")} de la section
  {code(get("robot_variables_section"))} du même fichier. Une variable contient des exigences et d'autres variables,
  séparées par des virgules ou des espaces ; ses noms ignorent la casse, les espaces et les « _ ».</li>
<li>Une exigence codée par plusieurs test cases du fichier est comptée une fois.</li>
</ul>
<pre>{e(example)}</pre>

<h2>L'import</h2>
<ul>
<li>La fiche Robot s'ajoute à celles de la base ; la fiche Robot du même test est remplacée (le test est le nom du fichier sans la date : <code>2026-02-01_SYS_COM_FCT1_001.robot</code> remplace <code>2026-01-01_SYS_COM_FCT1_001.robot</code>).</li>
<li>Une exigence inconnue de la base est signalée (Dérogation) et non importée (réglage « Ignorer les exigences inconnues »,
  Configuration &gt; Robot, {ticked(skip_unknown)} ; décoché, elle fait rejeter le fichier).</li>
<li>Une exigence déléguée à une autre plateforme que la plateforme de niveau système est signalée (Dérogation) et non importée
  (réglage « Ignorer les exigences d'une autre plateforme », Configuration &gt; Robot, {ticked(skip_other)} ; décoché,
  elle fait rejeter le fichier).</li>
<li>Un écart entre exigences déclarées et codées est signalé (Dérogation) et la fiche est importée (réglage « Ne pas
  bloquer sur un écart », Configuration &gt; Robot, {ticked(skip_gaps)} ; décoché, il fait rejeter le fichier).</li>
<li>Dans la vérification, une exigence à qualifier de la plateforme de niveau système est OK à l'étape Robot quand une
  fiche Robot la cite. {"Avec le STDHL dans le processus, chaque test qu'il demande pour elle doit avoir sa fiche Robot "
  "qui la cite : sinon PARTIEL." if with_stdhl else "Le STDHL ne fait pas partie du processus retenu : les tests "
  "qu'il demande ne sont pas comparés aux fiches Robot."}</li>
</ul>

<h2>Les vérifications</h2>
<p>Chaque problème a une sévérité : <strong>Bloquant</strong>, la fiche Robot est rejetée (rien n'est importé) ;
<strong>Dérogation</strong>, règle bloquante dont la configuration lève le rejet : signalée, et le fichier n'est pas rejeté
pour cette règle ;
<strong>À régler</strong>, un choix est à faire ; <strong>À vérifier</strong>, importée, à contrôler ;
<strong>Information</strong>, pour mémoire.</p>
<table><thead><tr><th>Sévérité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>"""]
    checks = [
        ("Bloquant", "Fichier vide, sans section des test cases ou sans test case, ou nom de fichier dont le test ne se "
                     "déduit pas.", "Corriger le fichier ou son nom (Configuration > Robot)."),
        ("Bloquant", "Plateforme de niveau système non réglée (vérification et import rejetés).",
         "La choisir dans Configuration > Général."),
        ("Dérogation" if skip_unknown else "Bloquant",
         "Exigences inconnues de la base" + (", non importées." if skip_unknown else "."),
         "Corriger les numéros, ou importer d'abord ces exigences."),
        ("Dérogation" if skip_other else "Bloquant",
         "Exigences déléguées à une autre plateforme que la plateforme de niveau système"
         + (", non importées." if skip_other else "."),
         "Les retirer de la fiche Robot, ou corriger la délégation dans le fichier d'exigences."),
        ("À régler", "Le même fichier sélectionné plusieurs fois.", "N'en garder qu'un."),
        ("À vérifier", f"Anomalies du document : pas de balise {tag} dans la documentation de *** Settings ***, "
                       "aucune exigence déclarée, variable non définie, variables qui se citent l'une l'autre, mot qui "
                       "n'est ni une exigence ni une variable.", "Corriger la fiche Robot."),
        ("Dérogation" if skip_gaps else "Bloquant",
         f"Écart entre exigences déclarées et codées : exigence de la documentation codée par aucun test case, ou "
         f"codée ({param}) sans être dans la documentation (réglage « Ne pas bloquer sur un écart », Configuration > "
         f"Robot, {ticked(skip_gaps)}).", "Déclarer les exigences codées, et coder les exigences déclarées."),
        ("À vérifier", "Avec le STDHL : exigences demandées par le STDHL pour ce test et citées par aucun test case.",
         "Les déclarer dans la documentation et les coder dans un test case."),
        ("À vérifier", "Exigences à qualifier de la plateforme de niveau système citées par aucune fiche Robot après "
                       "l'import, ou qui ne le seraient plus.", "Les ajouter à une fiche Robot."),
        ("À vérifier", "Le même test donné par plusieurs fichiers sélectionnés.", "N'en garder qu'un."),
        ("Information", "Avec le STDHL : test demandé par aucun STDHL ; exigences que le STDHL ne demande pas pour ce "
                        "test.", "—"),
        ("Information", "Exigences qualifiées ou hors scope citées par cette fiche Robot.", "Les retirer si elles ne "
                                                                                            "sont pas à tester."),
        ("Information", "La fiche Robot du même test est déjà importée : l'import la remplacera.", "—"),
        ("À vérifier", "La fiche Robot du même test déjà importée est plus récente (date au début du nom) : l'import "
                       "la remplacerait par une version plus ancienne.", "Vérifier la version de la fiche Robot."),
    ]
    out += [f"{row(level)}<td>{badge(level)}</td><td>{e(what)}</td><td>{e(fix)}</td></tr>" for level, what, fix in checks]
    out.append("""</tbody></table>
<p class="meta">Le rapport donne aussi le test, le nombre de test cases et d'exigences (et celles citées par plusieurs
test cases), les tomes concernés et la couverture avant et après l'import.</p>
</body></html>""")
    return "".join(out)


# noinspection DuplicatedCode
def fiches_rules_html(config) -> str:
    """La page des règles et des vérifications d'un fichier de résultats, d'après la configuration `config`. Elle
    décrit ce que font fiches_db.py (lecture de l'export de l'outil de campagne, règles de l'import)
    et file_check.check_fiches (vérification avant import).
    Exigence : NXV_VERIF_REQ_010."""
    e = lambda value: html.escape(str(value))
    code = lambda value: f"<code>{e(value)}</code>"
    badge = lambda kind: f'<span class="badge {BADGES[kind]}">{e(kind)}</span>'
    get = config.get
    system = get("system_platform") or ""
    system_text = e(system) if system else "(non réglée : Configuration &gt; Général)"
    with_stdhl = bool(get("process_stdhl"))
    skip_delegated = bool(get("skip_non_delegated_req"))
    ticked = lambda on: "coché" if on else "décoché"
    stdhl_text = ("Le STDHL fait partie du processus retenu : elles s'appliquent."
                  if with_stdhl else "Le STDHL ne fait pas partie du processus retenu : elles ne s'appliquent pas "
                                     "pour l'instant.")

    out = [f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Résultats : règles et vérifications</title>
<style>{STYLE}{report_css(config)}</style></head><body>
<h1>Résultats : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>
<li>Un fichier de résultats est l'export XML de l'outil de campagne ({code(".xml")}). Les noms de ses balises et de ses
  propriétés se règlent dans Configuration &gt; Résultats ; ceux en vigueur sont donnés ci-dessous.</li>
<li>Chaque fichier vient d'une <strong>plateforme</strong>, choisie à l'import parmi celles de la configuration
  (obligatoire) : une exigence n'est couverte que par un fichier de la plateforme à laquelle elle est déléguée.</li>
<li>Un fichier n'est rattaché à aucun tome : ce sont les exigences qu'il cite qui le relient aux tomes ; le tome
  nommé dans le nom du fichier n'est pas utilisé. Il s'applique à la release de la base.</li>
<li>Les exigences doivent être importées avant d'importer des résultats : tant que la base n'a aucune exigence, un
  fichier de résultats est rejeté.</li>
<li>Un XML mal formé, ou un fichier où aucun numéro d'exigence n'est trouvé, est rejeté.</li>
</ul>

<h2>La lecture du fichier</h2>
<ul>
<li><strong>Les tests</strong> : chaque balise {code(get("test_tag"))} est un test, nommé par son attribut
  {code("name")}, sinon par sa propriété {code(get("title_property"))}.</li>
<li><strong>Les test cases</strong> : chaque balise {code(get("test_case_tag"))} d'un test est un test case, nommé par
  sa propriété {code(get("title_property"))} ; un test case sans nom est ignoré.</li>
<li><strong>Les exigences</strong> : la propriété {code(get("requirement_property"))} des étapes
  ({code(get("step_tag"))}) du test case, du test case lui-même et de son test ; les numéros sont reconnus au format
  {code(get("requirement_regex"))}.</li>
<li><strong>Le résultat</strong> d'un test case, d'après la propriété {code(get("result_property"))} de ses étapes :
  FAILED si l'une a échoué, PASSED si toutes celles exécutées sont passées, NOT RUN sinon. Un autre
  résultat est traité comme NOT RUN, et signalé.</li>
<li>Une propriété est une balise {code('<Property name="…">')} d'un bloc {code("<Properties>")} de l'élément. Balises
  et noms de propriétés sont reconnus sans tenir compte des majuscules ni de l'espace de noms.</li>
<li>Le nom de la campagne et la configuration de l'outil ne sont pas lus.</li>
</ul>

<h2>Les exigences citées</h2>
<ul>
<li>Un numéro qui n'est pas une exigence de la base fait rejeter les fichiers de la <strong>plateforme de niveau
  système</strong> ({system_text}) ; dans les fichiers d'une autre plateforme, il est seulement signalé (Information)
  et ses données sont ignorées.</li>
<li>Une exigence déléguée à une autre plateforme que celle du fichier fait rejeter le fichier, sauf avec le réglage
  « Exigences non déléguées » (Configuration &gt; Résultats, {ticked(skip_delegated)}) : l'exigence est
  alors signalée (Dérogation) et n'est pas importée.</li>
<li>Une exigence qualifiée ou hors scope n'est pas attendue dans les fichiers de résultats : elle est signalée.</li>
<li>Une exigence peut être citée par plusieurs test cases, plusieurs tests et plusieurs fichiers : elle est couverte
  dès qu'un fichier de sa plateforme de délégation la cite.</li>
</ul>

<h2>Les règles du STDHL</h2>
<p>Ces règles ne valent que pour les fichiers de la <strong>plateforme de niveau système</strong> ({system_text}), et
seulement quand le STDHL fait partie du processus retenu. {stdhl_text} Dans les fichiers des autres plateformes, rien
n'est signalé.</p>
<ul>
<li>Fichiers de la plateforme de niveau système : un test qu'aucun STDHL ne demande est importé, avec ses test cases ;
  une information le signale.</li>
<li>Fichiers de la plateforme de niveau système : pour un test d'un STDHL « unique » (format 2), un test case que ce
  STDHL ne demande pas est importé ; une information le signale.</li>
<li>Fichiers de la plateforme de niveau système : une exigence citée par aucun STDHL est importée, et signalée.</li>
<li>Exigences déléguées à la plateforme de niveau système : chaque test que le STDHL leur associe doit les citer dans
  les fichiers de résultats ; sinon l'exigence est PARTIEL à la vérification. Des tests en plus sont acceptés.</li>
</ul>

<h2>L'import</h2>
<ul>
<li>Le fichier s'ajoute aux fichiers de la base ; un fichier de même nom est remplacé.</li>
<li>Dans la page Résultats, le résultat d'un test case se corrige à la main (PASSED, FAILED, NOT RUN) ; ce
  résultat est gardé quand le fichier est relu.</li>
<li>Quand un STDHL est importé, retiré ou modifié, ou que le STDHL entre dans le processus ou en sort, les fichiers déjà
  importés sont relus avec ses règles.</li>
</ul>

<h2>Les vérifications</h2>
<p>Chaque problème a une sévérité : <strong>Bloquant</strong>, le fichier est rejeté (rien n'est importé) ;
<strong>Dérogation</strong>, règle bloquante dont la configuration lève le rejet : signalée, et le fichier n'est pas rejeté
pour cette règle ;
<strong>À régler</strong>, un choix est à faire ; <strong>À vérifier</strong>, importé, à contrôler ;
<strong>Information</strong>, pour mémoire.</p>
<table><thead><tr><th>Sévérité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>"""]
    checks = [
        ("Bloquant", "Aucune exigence dans la base.", "Importer d'abord les exigences."),
        ("Bloquant", "XML mal formé, ou aucun numéro d'exigence trouvé dans les balises et propriétés attendues.",
         "Corriger le fichier, ou les balises et propriétés (Configuration > Résultats)."),
        ("Bloquant", "Plateforme non choisie, ou absente de la configuration.",
         "Choisir la plateforme d'où vient le fichier."),
        ("Bloquant", "Fichiers de la plateforme de niveau système : numéros absents de la base des exigences.",
         "Corriger les numéros, ou importer d'abord ces exigences."),
        ("Dérogation" if skip_delegated else "Bloquant",
         "Exigences déléguées à une autre plateforme que celle du fichier"
         + (", non importées (réglage « Exigences non déléguées » coché)." if skip_delegated else "."),
         "Corriger la délégation dans le fichier d'exigences, ou cocher « Exigences non déléguées »."),
        ("À régler", "Le même fichier sélectionné plusieurs fois.", "N'en garder qu'un."),
        ("À vérifier", "Exigences sans tous les tests demandés par le STDHL après l'import (PARTIEL).",
         "Ajouter les tests manquants dans un fichier de résultats."),
        ("À vérifier", "Résultats inconnus (autres que PASSED, FAILED ou NOT RUN), traités comme NOT RUN.",
         "Corriger le résultat dans le fichier."),
        ("Information", "Fichiers d'une autre plateforme : numéros absents de la base des exigences, ignorés.",
         "Corriger les numéros, ou importer d'abord ces exigences."),
        ("Information", "Fichiers de la plateforme de niveau système : tests qu'aucun STDHL ne demande, test cases "
                        "absents du STDHL de leur test (importés).", "—"),
        ("Information", "Test cases sans nom, ignorés.", "—"),
        ("Information", "Fichiers de la plateforme de niveau système : exigences citées par aucun STDHL (importées).",
         "Les ajouter à un STDHL."),
        ("Information", "Exigences qualifiées ou hors scope citées par ces fichiers.",
         "Les retirer, ou corriger leur validation."),
        ("Information", "Test cases FAILED, test cases non exécutés.", "—"),
        ("Information", "Exigences sans résultat dans la base, couvertes par ce fichier ; un fichier de même nom "
                        "déjà importé, qui sera remplacé.", "—"),
    ]
    out += [f"{row(level)}<td>{badge(level)}</td><td>{e(what)}</td><td>{e(fix)}</td></tr>" for level, what, fix in checks]
    out.append("""</tbody></table>
<p class="meta">Le rapport donne aussi la plateforme, le format reconnu, le nombre de tests, de test cases et
d'exigences importées, les tomes concernés et la couverture avant et après l'import.</p>
</body></html>""")
    return "".join(out)


def workbook_rules_html(config, title, file_rules, import_rules, checks) -> str:
    """La page des règles et des vérifications d'un classeur de justificatifs ou de faits techniques : ce qu'est le
    fichier et son import (listes HTML), et les vérifications [(sévérité, texte, correction)].
    Exigence : NXV_VERIF_REQ_010."""
    e = lambda value: html.escape(str(value))
    lines = "".join(f'{row(level)}<td><span class="badge {BADGES[level]}">{e(level)}</span></td><td>{e(what)}</td>'
                    f"<td>{e(fix)}</td></tr>" for level, what, fix in checks)
    items = lambda rules: "".join(f"<li>{rule}</li>" for rule in rules)
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)} : règles et vérifications</title>
<style>{STYLE}{report_css(config)}</style></head><body>
<h1>{e(title)} : règles et vérifications</h1>
<h2>Le fichier</h2>
<ul>{items(file_rules)}</ul>
<h2>L'import</h2>
<ul>{items(import_rules)}</ul>
<h2>Les vérifications</h2>
<p>Chaque problème a une sévérité : <strong>Bloquant</strong>, le fichier est rejeté (rien n'est importé) ;
<strong>À régler</strong>, un choix est à faire ; <strong>À vérifier</strong>, importé, à contrôler ;
<strong>Information</strong>, pour mémoire.</p>
<table><thead><tr><th>Sévérité</th><th>Vérification</th><th>Correction</th></tr></thead><tbody>{lines}</tbody></table>
<p class="meta">Le rapport donne aussi la feuille lue, le nombre de lignes et d'exigences, les tomes concernés et la
couverture avant et après l'import.</p>
</body></html>"""


def columns_rule(config, setting) -> str:
    """La phrase qui donne les colonnes attendues d'un classeur, d'après son réglage d'en-têtes.
    Exigences : NXV_VERIF_REQ_010, NXV_CONF_REQ_011."""
    names = ", ".join(f"<strong>{html.escape(text)}</strong> ({html.escape(HEADER_FIELDS[setting].get(field, field))})"
                      for text, field in config.get(setting).items() if field in HEADER_FIELDS[setting])
    return (f"Ses colonnes sont trouvées par leur en-tête, en ligne 1, dans n'importe quel ordre : {names}. Une "
            "colonne en trop est ignorée.")


WORKBOOK_RULE = ("C'est un classeur Excel (<code>.xlsx</code> ou <code>.xlsm</code>). La feuille lue est celle qui a "
                 "toutes les colonnes attendues ; si plusieurs les ont, le fichier est rejeté.")
KNOWN_RULE = "Les exigences doivent être importées avant : un ID absent de la base fait rejeter le fichier."
OWNED_RULE = ("Supprimer le fichier supprime ce qui en vient, même modifié à la main depuis, et ce qui y a été rattaché "
              "en l'ajoutant à la main ; ce qu'un autre fichier importé donne aussi reste.")
COMMON_CHECKS = (
    ("Bloquant", "Aucune exigence dans la base.", "Importer d'abord les exigences."),
    ("Bloquant", "Classeur illisible, aucune feuille avec toutes les colonnes attendues, ou plusieurs.",
     "Corriger le fichier, ou les en-têtes attendus (Configuration)."),
    ("Bloquant", "ID absents de la base des exigences (une exigence supprimée à la main en est absente).",
     "Corriger les ID, ou importer d'abord ces exigences."))


def justifs_rules_html(config) -> str:
    """La page des règles et des vérifications d'un fichier de justificatifs, d'après la configuration `config`. Elle
    décrit ce que font justifs_db.py (lecture, import) et file_check.check_justifs (vérification avant import).
    Exigences : NXV_VERIF_REQ_010, NXV_JUSTIF_REQ_002."""
    return workbook_rules_html(config, "Justificatifs", [
        "Un justificatif dit qu'une exigence à vérifier par <strong>Analyse</strong> ou <strong>Inspection</strong> "
        "l'a été, par quel document, et avec quelle conclusion.",
        WORKBOOK_RULE, columns_rule(config, "headers_justifs"),
        "Une ligne par exigence et par document ; chaque valeur est obligatoire.",
        "La <strong>méthode</strong> s'écrit Analyse ou Inspection, ou A ou I ; la <strong>conclusion</strong>, "
        "conforme ou non conforme ; la <strong>date</strong> est une date Excel ou un texte JJ/MM/AAAA."], [
        KNOWN_RULE,
        "Un justificatif de même exigence et de même référence est remplacé, même corrigé à la main ; un fichier de "
        "même nom est remplacé. Un justificatif ne s'ajoute pas à la main : il s'importe.",
        "Un justificatif conforme donne à l'exigence le résultat <strong>PASSED</strong>, un justificatif non conforme "
        "<strong>FAILED</strong> ; si des tests la couvrent aussi, le résultat le plus défavorable est retenu.",
        "Un réimport du tome garde les justificatifs de ses exigences ; si le titre ou l'IADT d'une exigence a changé, "
        "son justificatif est <strong>à revoir</strong>.", OWNED_RULE], [
        *COMMON_CHECKS,
        ("Bloquant", "Valeur obligatoire vide ; méthode, conclusion ou date non reconnue.",
         "Corriger les lignes citées."),
        ("Bloquant", "Même exigence et même référence de document sur plusieurs lignes.", "N'en garder qu'une."),
        ("À régler", "Le même fichier sélectionné plusieurs fois.", "N'en garder qu'un."),
        ("À vérifier", "Exigence à vérifier par Test ou Démonstration : son justificatif est importé, mais ne la "
                       "couvre pas.", "Le retirer, ou corriger l'IADT dans le fichier d'exigences."),
        ("À vérifier", "Méthode différente du code IADT de l'exigence (Analyse au lieu d'Inspection, ou l'inverse).",
         "Corriger la méthode, ou l'IADT dans le fichier d'exigences."),
        ("À vérifier", "Justificatif corrigé à la main, ou venu d'un autre fichier, remplacé par ce fichier.",
         "Vérifier que ce fichier donne la bonne version."),
        ("Information", "Exigences qualifiées ou hors scope citées par ce fichier.",
         "Les retirer, ou corriger leur validation."),
        ("Information", "Justificatifs non conformes ; un fichier de même nom déjà importé, qui sera remplacé.", "—")])


def faits_rules_html(config) -> str:
    """La page des règles et des vérifications d'un fichier de faits techniques, d'après la configuration `config`. Elle
    décrit ce que font faits_db.py (lecture, import) et file_check.check_faits (vérification avant import).
    Exigences : NXV_VERIF_REQ_010, NXV_FT_REQ_001, NXV_FT_REQ_008, NXV_FT_REQ_009."""
    return workbook_rules_html(config, "Faits techniques", [
        "Un fait technique a un <strong>numéro</strong>, unique sans tenir compte des majuscules ni des accents, une "
        "<strong>description</strong> et une <strong>sévérité</strong> : Bloquant, Majeur ou Mineur (majuscules et "
        "accents ignorés) ; il peut concerner plusieurs exigences.",
        WORKBOOK_RULE, columns_rule(config, "headers_faits"),
        "Une ligne par fait technique ; ses exigences sont dans une seule cellule, séparées par une virgule, un "
        "point-virgule ou un retour à la ligne. La cellule peut être vide."], [
        KNOWN_RULE,
        "Le classeur <strong>remplace la liste</strong> des faits techniques, quel que soit son nom : un fait déjà "
        "dans la base prend la description, la sévérité et les exigences du fichier ; les anciens classeurs sont "
        "retirés, et les faits qu'ils donnaient et que celui-ci ne contient plus sont supprimés avec leurs "
        "associations. Un fait que le classeur contient prend ses valeurs, même corrigé à la main (la correction perdue "
        "est signalée). Un fait ajouté à la main absent du classeur est gardé, rattaché au nouveau classeur, sauf si "
        "l'utilisateur le supprime à l'import ; les associations faites à la main restent.",
        "Une exigence à qualifier associée à un fait technique est <strong>hors scope</strong> tant qu'elle en a un, "
        "quelle que soit sa sévérité.",
        "Un réimport du tome garde les faits techniques de ses exigences ; si le remplacement d'un tome laisse un fait "
        "sans exigence, l'import demande s'il faut le supprimer.", OWNED_RULE], [
        *COMMON_CHECKS,
        ("Bloquant", "Fait technique sans numéro, ou numéro sur plusieurs lignes ; description vide ; sévérité vide "
                     "ou autre que Bloquant, Majeur ou Mineur.", "Corriger les lignes citées."),
        ("À régler", "Faits techniques ajoutés à la main et absents du classeur.",
         "À l'import, les garder (par défaut) ou les supprimer."),
        ("À régler", "Le même fichier sélectionné plusieurs fois.", "N'en garder qu'un."),
        ("À vérifier", "Fait technique de la base dont la description ou la sévérité change.",
         "Vérifier que le fichier donne la bonne valeur."),
        ("À vérifier", "Correction faite à la main (fait modifié, supprimé, ou ajouté et présent dans le classeur) "
                       "remplacée par le classeur.", "Refaire la correction dans le fichier, ou de nouveau à la main."),
        ("Information", "Nouveaux faits techniques ; faits techniques sans exigence.", "—"),
        ("Information", "Faits techniques absents du classeur, supprimés à l'import avec leurs associations.", "—"),
        ("Information", "Exigences à qualifier qui seront hors scope après l'import ; exigences hors scope par fait "
                        "technique qui redeviendront à qualifier.", "—"),
        ("Information", "La liste des faits techniques importée d'un autre classeur sera remplacée.", "—")])
