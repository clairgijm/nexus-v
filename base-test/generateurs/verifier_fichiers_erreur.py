"""Vérifie les fichiers erronés (generer_fichiers_erreur.py) : chacun passe par la vérification avant import d'un
serveur NEXUS-V où le scénario de couverture partielle est importé, et son rapport doit donner la sévérité et les
messages attendus (erreurs/cas.json). Rien n'est importé. Exigence : NXV_JEU_REQ_018.

Usage : python verifier_fichiers_erreur.py <adresse de l'api, ex. http://127.0.0.1:8000/api> <dossier base-test>
"""
import html
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

API, BASE = sys.argv[1].rstrip("/"), Path(sys.argv[2])
STEP = {"exigences": "requirements", "plans": "plans", "stdhl": "stdhl", "robot": "robot", "fiches": "fiches",
        "justificatifs": "justifs", "faits-techniques": "faits"}
fold = lambda s: " ".join(s.casefold().split())


def check(c):
    """Le rapport de la loupe pour un fichier : (ses problèmes [(sévérité, texte)], son texte), ou l'erreur du
    serveur.
    Exigence : NXV_JEU_REQ_018."""
    content = (BASE / "erreurs" / c["file"]).read_bytes()
    manifest = [{"name": Path(c["file"]).name, "size": len(content), "platform": c["platform"]}]
    head = json.dumps(manifest).encode("utf-8")
    request = urllib.request.Request(f"{API}/check/{STEP[c['type']]}?manifest_size={len(head)}", head + content,
                                     method="POST")
    try:
        result = json.loads(urllib.request.urlopen(request).read())
    except urllib.error.HTTPError as e:
        return None, None, e.read().decode("utf-8", "replace")
    page = result["html"]
    # Chaque problème est une ligne : un badge pour sa sévérité, puis son texte.
    rows = [(html.unescape(sev), html.unescape(re.sub(r"<[^>]+>", " ", txt))) for sev, txt in
            re.findall(r'<tr[^>]*><td><span class="badge [^"]*">([^<]*)</span></td><td[^>]*>(.*?)</td>', page, re.S)]
    return rows, html.unescape(re.sub(r"<[^>]+>", " ", page)), None


failures = 0
for c in json.loads((BASE / "erreurs" / "cas.json").read_text(encoding="utf-8")):
    rows, text, error = check(c)
    if error is not None:
        print(f"ÉCHEC  {c['file']} : le serveur a refusé la vérification : {error[:200]}")
        failures += 1
        continue
    # Chaque message attendu doit être le texte d'un problème de la sévérité attendue.
    missing = [f"« {e} » ({sev})" for e, sev in c["expected"]
               if not any(fold(e) in fold(txt) and fold(s) == fold(sev) for s, txt in rows)]
    # Un fichier Bloquant est rejeté à l'import, et seulement lui : une erreur moins grave ne doit pas en cacher une
    # bloquante.
    refused = "rejeté à l'import" in fold(text)
    refused_ok = refused == (c["severity"] == "Bloquant")
    if missing or not refused_ok:
        failures += 1
        found = "; ".join(f"{s} : {t[:90]}" for s, t in rows) or "aucun problème"
        print(f"ÉCHEC  {c['file']} : " + "; ".join(([f"attendu {', '.join(missing)}"] if missing else [])
                                                  + ([("rejeté à l'import alors qu'il n'est pas Bloquant" if refused
                                                       else "pas « Rejeté à l'import »")] if not refused_ok else []))
              + f"\n       trouvé : {found}")
    else:
        print(f"ok     {c['file']} — {c['severity']}")
print(f"\n{failures} échec(s)" if failures else "\ntous les rapports sont conformes")
sys.exit(1 if failures else 0)
