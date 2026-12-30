#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Note de livraison de NEXUS-V, préparée par construire_installeur.py : fenêtre de rédaction (une zone par partie,
les commits depuis la livraison précédente à ajouter d'un clic), puis fenêtre de revue (la note mise en forme, à
approuver ou à rééditer). La note est un fichier texte :

    NEXUS-V 1.6.0 — note de livraison
    =================================

    Version du programme : 1.6.0
    Version de la base : 1.6
    Programme : 0f973cc (branche main)
    Date : 13/12/2026
    Livraison précédente : 1.5 (f0331d1)
    Approuvée le 13/12/2026 à 15:30               (ou « Statut : brouillon, à approuver »)

    Résumé
    ------
    …

puis Nouveautés, Corrections, Base et configuration, Installation (les parties vides sont omises) et, au choix, la
liste des commits. Le constructeur la met dans le programme livré (programme/note-de-livraison.txt), que la fenêtre
À propos de NEXUS-V montre. Bibliothèque standard seulement (tkinter pour les fenêtres), Python 3.9 ou plus récent.

Exigences : NXV_CONC_REQ_003, NXV_LIVR_REQ_004, NXV_LIVR_REQ_006 ; fenêtres de rédaction et de revue :
NXV_LIVR_REQ_019 à NXV_LIVR_REQ_025.
"""
import datetime
import os
import re
from pathlib import Path

IMAGES = Path(__file__).resolve().parent / "images"

# Les parties de la note, dans l'ordre, avec leur consigne (montrée dans la fenêtre, jamais écrite dans la note).
SECTIONS = [
    ("Résumé", "Ce qui change pour les utilisateurs, en quelques lignes."),
    ("Nouveautés", "Une ligne par nouveauté (« - … ») ; les commits de droite s'ajoutent d'un clic."),
    ("Corrections", "Une ligne par correction (« - … »)."),
    ("Base et configuration", "Migration de la base faite par l'installeur, réglages ajoutés ou retirés."),
    ("Installation", "Points d'attention : sauvegarde, version de Python, vérifications après la mise à jour…"),
]
COMMITS_TITLE = "Commits depuis la livraison"
APPROVED = "Approuvée le "                         # la ligne d'approbation, dans l'en-tête de la note
DRAFT = "Statut : brouillon, à approuver"


def commits(git, since: str) -> list:
    """Les commits depuis `since` (exclu), du plus ancien au plus récent : [(date, hash court, titre, corps)] ; git est
    la fonction du constructeur qui lance une commande git et renvoie sa sortie."""
    out = git("log", "--no-merges", "--reverse", "--date=short", "--format=%x1e%ad%x1f%h%x1f%s%x1f%b",
              f"{since}..HEAD")
    found = []
    for record in out.split("\x1e"):
        if record.strip():
            date, sha, subject, body = (record.split("\x1f") + ["", "", "", ""])[:4]
            found.append((date.strip(), sha.strip(), subject.strip(), body.strip()))
    return found


# --------------------------------------------------------------------------- #
# La note : texte <-> parties
# --------------------------------------------------------------------------- #

def underlined(title: str, char: str) -> list:
    return [title, char * len(title)]


def compose(info: dict, parts: dict, found: list, with_commits: bool, struck: "set[str] | None" = None) -> str:
    """Le texte de la note : en-tête, parties remplies (les vides sont omises), commits si demandé, sauf ceux biffés
    (struck : leurs hash courts).
    Exigence : NXV_LIVR_REQ_006."""
    found = [c for c in found if c[1] not in (struck or set())]
    title = f"NEXUS-V {info['version']} — note de livraison"
    lines = underlined(title, "=") + [
        "",
        f"Version du programme : {info['version']}",
        f"Version de la base : {info['base']}",
        f"Programme : {info['head']}",
        f"Date : {info['date']}",
        f"Livraison précédente : {info['previous']} ({info['since']})",
        f"{APPROVED}{info['approved']}" if info.get("approved") else DRAFT,
    ]
    for name, _ in SECTIONS:
        text = parts.get(name, "").strip()
        if text:
            lines += [""] + underlined(name, "-") + text.splitlines()
    if with_commits:
        lines += [""] + underlined(f"{COMMITS_TITLE} {info['previous']} ({len(found)})", "-")
        for date, sha, subject, body in found:
            lines.append(f"- {date} {sha} {subject}")
            lines += [f"    {line}".rstrip() for line in body.splitlines()]
        if not found:
            lines.append("(aucun commit)")
    return "\n".join(lines).rstrip() + "\n"


def approval(text: str) -> str:
    """L'approbation d'une note déjà écrite (« nom, le date »), ou "" pour un brouillon.
    Exigence : NXV_LIVR_REQ_004."""
    m = re.search(rf"^{re.escape(APPROVED)}(.+)$", text, re.M)
    return m[1].strip() if m else ""


def parse(text: str) -> dict:
    """Les parties d'une note déjà écrite : {nom de partie: texte} (titre souligné de « - »)."""
    lines = text.splitlines()
    parts, current = {}, None
    k = 0
    while k < len(lines):
        if k + 1 < len(lines) and lines[k].strip() and re.fullmatch(r"-{3,}", lines[k + 1].strip()):
            name = lines[k].strip()
            current = name if any(name == n for n, _ in SECTIONS) else None
            if current:
                parts[current] = []
            k += 2
            continue
        if current:
            parts[current].append(lines[k])
        k += 1
    return {n: "\n".join(v).strip() for n, v in parts.items()}


# --------------------------------------------------------------------------- #
# Fenêtre de rédaction
# --------------------------------------------------------------------------- #

def bring_to_front(root):
    """Met la fenêtre au premier plan à son ouverture : lancée depuis une console ou PyCharm, Windows la laisserait
    derrière la fenêtre active. Elle est « toujours au-dessus » un court instant, puis redevient normale."""
    root.lift()
    root.attributes("-topmost", True)
    root.after(600, lambda: root.attributes("-topmost", False))
    root.after(50, root.focus_force)


def editor_window(info: dict, parts: dict, found: list, struck: "set[str] | None" = None
                  ) -> "tuple[dict, bool, set[str]] | None":
    """La fenêtre de rédaction ; renvoie (parties, joindre les commits, commits biffés), ou None si la livraison est
    abandonnée (bouton, ou fenêtre fermée sans enregistrer)."""
    struck = set(struck or ())
    import tkinter as tk
    from tkinter import ttk

    blue, grey, light, green = "#0d6efd", "#6c757d", "#f5f7fa", "#198754"
    root = tk.Tk()
    root.title(f"NEXUS-V — note de livraison {info['version']}")
    root.geometry("1180x760")
    root.minsize(900, 600)
    root.configure(bg="white")
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    style.configure("TFrame", background="white")
    style.configure("Side.TFrame", background=light)
    style.configure("TLabel", background="white", font=("Segoe UI", 10))
    style.configure("Side.TLabel", background=light, font=("Segoe UI", 10))
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
    style.configure("Sub.TLabel", foreground=grey, font=("Segoe UI", 10))
    style.configure("H.TLabel", font=("Segoe UI", 11, "bold"))
    style.configure("SideH.TLabel", background=light, font=("Segoe UI", 11, "bold"))
    style.configure("Hint.TLabel", foreground=grey, font=("Segoe UI", 9, "italic"))
    style.configure("SideHint.TLabel", background=light, foreground=grey, font=("Segoe UI", 9, "italic"))
    style.configure("TCheckbutton", background="white", font=("Segoe UI", 10))
    style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
    style.configure("Treeview", font=("Segoe UI", 9), rowheight=22)
    style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
    result: dict = {}

    # En-tête
    header = ttk.Frame(root, padding=(16, 12, 16, 8))
    header.pack(fill="x")
    logo_file = IMAGES / "logo-nexus-v.png"
    if logo_file.is_file():
        logo = tk.PhotoImage(file=str(logo_file))
        root.logo = logo   # gardé : sinon l'image disparaît
        ttk.Label(header, image=logo).pack(side="left", padx=(0, 12))
    titles = ttk.Frame(header)
    titles.pack(side="left", fill="x")
    ttk.Label(titles, text=f"Note de livraison — NEXUS-V {info['version']}", style="Title.TLabel").pack(anchor="w")
    ttk.Label(titles, text=f"Programme {info['head']}  ·  {info['date']}  ·  livraison précédente "
                           f"{info['previous']} ({info['since']})", style="Sub.TLabel").pack(anchor="w")
    tk.Frame(root, height=2, bg=blue).pack(fill="x")

    panes = ttk.PanedWindow(root, orient="horizontal")
    panes.pack(fill="both", expand=True)

    # Gauche : les parties de la note, une sous l'autre, dans une zone qui défile.
    left = ttk.Frame(panes)
    panes.add(left, weight=3)
    canvas = tk.Canvas(left, bg="white", highlightthickness=0)
    scroll = ttk.Scrollbar(left, orient="vertical", command=canvas.yview)
    form = ttk.Frame(canvas, padding=(16, 10, 12, 10))
    form.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    window_id = canvas.create_window((0, 0), window=form, anchor="nw")
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window_id, width=e.width))
    canvas.configure(yscrollcommand=scroll.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")
    canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-e.delta // 120, "units")
                    if str(e.widget).startswith(str(canvas)) else None)

    boxes = {}
    for name, hint in SECTIONS:
        ttk.Label(form, text=name, style="H.TLabel").pack(anchor="w", pady=(8, 0))
        ttk.Label(form, text=hint, style="Hint.TLabel").pack(anchor="w")
        box = tk.Text(form, height=6 if name != "Nouveautés" else 9, wrap="word", font=("Segoe UI", 10),
                      relief="solid", borderwidth=1, highlightthickness=1, highlightcolor=blue,
                      highlightbackground="#d0d5dd", padx=8, pady=6, undo=True)
        box.pack(fill="x", pady=(4, 0))
        box.insert("1.0", parts.get(name, ""))
        boxes[name] = box

    # Droite : les commits.
    right = ttk.Frame(panes, style="Side.TFrame", padding=(12, 10, 16, 10))
    panes.add(right, weight=2)
    ttk.Label(right, text=f"Commits depuis la {info['previous']} ({len(found)})", style="SideH.TLabel").pack(anchor="w")
    ttk.Label(right, text="Cliquer pour lire le message ; ajouter le titre à une partie avec les boutons ; "
                          "cliquer ✔ pour biffer un commit (✘ : il ne sera pas publié).",
              style="SideHint.TLabel", wraplength=420).pack(anchor="w", pady=(0, 6))
    tree_box = ttk.Frame(right, style="Side.TFrame")
    tree_box.pack(fill="both", expand=True)
    tree = ttk.Treeview(tree_box, columns=("date", "titre", "ajout"), show="tree headings", selectmode="extended")
    tree.heading("#0", text="Publié")
    tree.column("#0", width=58, stretch=False, anchor="center")
    tree.heading("date", text="Date")
    tree.column("date", width=86, stretch=False)
    tree.heading("titre", text="Titre")
    tree.column("titre", width=300)
    tree.heading("ajout", text="Ajouté")
    tree.column("ajout", width=56, stretch=False, anchor="center")
    tree.tag_configure("struck", foreground="#c62828", font=("Segoe UI", 9, "overstrike"))
    tree_scroll = ttk.Scrollbar(tree_box, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=tree_scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    tree_scroll.pack(side="right", fill="y")
    def paint(iid):
        """La marque et l'aspect d'un commit : ✔ publié, ✘ biffé (barré et grisé)."""
        off = found[int(iid)][1] in struck
        tree.item(iid, text="✘" if off else "✔", tags=("struck",) if off else ())

    for k, (date, sha, subject, _) in enumerate(found):
        tree.insert("", "end", iid=str(k), text="", values=(date, subject, ""))
        paint(str(k))

    def toggle(event):
        """Un clic sur la case biffe le commit, ou le publie de nouveau."""
        if tree.identify_column(event.x) != "#0" or tree.identify_region(event.x, event.y) not in ("tree", "cell"):
            return None
        iid = tree.identify_row(event.y)
        if not iid:
            return None
        sha = found[int(iid)][1]
        struck.symmetric_difference_update({sha})
        paint(iid)
        return "break"

    tree.bind("<Button-1>", toggle, add="+")
    detail = tk.Text(right, height=7, wrap="word", font=("Consolas", 9), relief="flat", bg="white", padx=8, pady=6)
    detail.pack(fill="x", pady=(8, 6))
    detail.configure(state="disabled")

    def show(_event=None):
        detail.configure(state="normal")
        detail.delete("1.0", "end")
        for iid in tree.selection()[:1]:
            date, sha, subject, body = found[int(iid)]
            detail.insert("end", f"{sha}  {date}\n{subject}\n\n{body}")
        detail.configure(state="disabled")

    def add_to(name):
        box = boxes[name]
        for iid in tree.selection():
            subject = found[int(iid)][2]
            current = box.get("1.0", "end-1c")
            box.insert("end", ("" if not current or current.endswith("\n") else "\n") + f"- {subject}\n")
            tree.set(iid, "ajout", "✓")
        box.see("end")

    tree.bind("<<TreeviewSelect>>", show)
    buttons = ttk.Frame(right, style="Side.TFrame")
    buttons.pack(fill="x")
    ttk.Button(buttons, text="→ Nouveautés", command=lambda: add_to("Nouveautés")).pack(side="left")
    ttk.Button(buttons, text="→ Corrections", command=lambda: add_to("Corrections")).pack(side="left", padx=6)

    # Bas : options et boutons.
    tk.Frame(root, height=1, bg="#d0d5dd").pack(fill="x")
    bottom = ttk.Frame(root, padding=(16, 10))
    bottom.pack(fill="x")
    with_commits = tk.BooleanVar(value=True)
    ttk.Checkbutton(bottom, variable=with_commits, text="Joindre la liste des commits à la note").pack(side="left")
    status = ttk.Label(bottom, text="", foreground=green)
    status.pack(side="left", padx=16)

    def save():
        result["parts"] = {name: box.get("1.0", "end-1c") for name, box in boxes.items()}
        result["commits"] = with_commits.get()
        root.destroy()

    ttk.Button(bottom, text="Enregistrer la note", style="Accent.TButton", command=save).pack(side="right")
    ttk.Button(bottom, text="Abandonner la livraison", command=root.destroy).pack(side="right", padx=8)
    root.bind("<Control-s>", lambda e: save())
    boxes["Résumé"].focus_set()
    if os.environ.get("NOTE_ESSAI_CAPTURE"):   # essai automatique : fermeture après la capture d'écran
        root.after(int(os.environ["NOTE_ESSAI_CAPTURE"]), root.destroy)
    bring_to_front(root)
    root.mainloop()
    return (result["parts"], result["commits"], struck) if result else None


def review_window(info: dict, text: str) -> "tuple[str, str]":
    """Présente la note pour revue ; renvoie "approuver", "rééditer", ou "fermer" (livraison abandonnée : bouton, ou
    fenêtre fermée sans choisir)."""
    import tkinter as tk
    from tkinter import ttk

    blue, grey, green, red = "#0d6efd", "#6c757d", "#198754", "#c62828"
    root = tk.Tk()
    root.title(f"NEXUS-V — revue de la note de livraison {info['version']}")
    root.geometry("900x760")
    root.minsize(700, 500)
    root.configure(bg="white")
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    style.configure("TFrame", background="white")
    style.configure("TLabel", background="white", font=("Segoe UI", 10))
    style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
    style.configure("Sub.TLabel", foreground=grey, font=("Segoe UI", 10))
    style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
    answer = {"choice": "fermer"}

    header = ttk.Frame(root, padding=(16, 12, 16, 8))
    header.pack(fill="x")
    logo_file = IMAGES / "logo-nexus-v.png"
    if logo_file.is_file():
        logo = tk.PhotoImage(file=str(logo_file))
        root.logo = logo
        ttk.Label(header, image=logo).pack(side="left", padx=(0, 12))
    titles = ttk.Frame(header)
    titles.pack(side="left", fill="x")
    ttk.Label(titles, text=f"Revue de la note de livraison — NEXUS-V {info['version']}",
              style="Title.TLabel").pack(anchor="w")
    ttk.Label(titles, text="Relire la note, puis l'approuver ou la rééditer.", style="Sub.TLabel").pack(anchor="w")
    tk.Frame(root, height=2, bg=blue).pack(fill="x")

    # La note mise en forme, en lecture seule.
    page = ttk.Frame(root, padding=(16, 10, 16, 0))
    page.pack(fill="both", expand=True)
    view = tk.Text(page, wrap="word", font=("Segoe UI", 10), relief="flat", padx=24, pady=16, bg="#fbfcfd",
                   spacing1=2, spacing3=2)
    bar = ttk.Scrollbar(page, orient="vertical", command=view.yview)
    view.configure(yscrollcommand=bar.set)
    view.pack(side="left", fill="both", expand=True)
    bar.pack(side="right", fill="y")
    view.tag_configure("title", font=("Segoe UI", 18, "bold"), spacing3=8)
    view.tag_configure("section", font=("Segoe UI", 12, "bold"), foreground=blue, spacing1=14, spacing3=4)
    view.tag_configure("meta", foreground=grey)
    view.tag_configure("draft", foreground=red, font=("Segoe UI", 10, "bold"))
    view.tag_configure("approved", foreground=green, font=("Segoe UI", 10, "bold"))
    view.tag_configure("bullet", lmargin1=12, lmargin2=26)
    view.tag_configure("commit", font=("Consolas", 9), foreground="#344054")
    view.tag_configure("body", font=("Consolas", 9), foreground=grey, lmargin1=24, lmargin2=24)
    lines = text.splitlines()
    in_commits = False
    k = 0
    while k < len(lines):
        line = lines[k]
        under = lines[k + 1].strip() if k + 1 < len(lines) else ""
        if line.strip() and re.fullmatch(r"=+", under):
            view.insert("end", line + "\n", "title")
            k += 2
            continue
        if line.strip() and re.fullmatch(r"-{3,}", under):
            in_commits = line.startswith(COMMITS_TITLE)
            view.insert("end", line + "\n", "section")
            k += 2
            continue
        if line.startswith(APPROVED):
            view.insert("end", "✔ " + line + "\n", "approved")
        elif line == DRAFT:
            view.insert("end", "● " + line + "\n", "draft")
        elif in_commits:
            view.insert("end", line + "\n", "body" if line.startswith("    ") else "commit")
        elif re.match(r"^[^:]{3,30} : ", line) and not line.startswith("- "):
            view.insert("end", line + "\n", "meta")
        elif line.startswith("- "):
            view.insert("end", "•  " + line[2:] + "\n", "bullet")
        else:
            view.insert("end", line + "\n")
        k += 1
    view.configure(state="disabled")

    # Bas : approuver ou rééditer.
    tk.Frame(root, height=1, bg="#d0d5dd").pack(fill="x", pady=(10, 0))
    bottom = ttk.Frame(root, padding=(16, 10))
    bottom.pack(fill="x")

    def choose(choice):
        answer["choice"] = choice
        root.destroy()

    approve = ttk.Button(bottom, text="Approuver", style="Accent.TButton", command=lambda: choose("approuver"))
    approve.pack(side="right")
    ttk.Button(bottom, text="Rééditer", command=lambda: choose("rééditer")).pack(side="right", padx=8)
    ttk.Button(bottom, text="Abandonner la livraison", command=lambda: choose("fermer")).pack(side="left")
    # Aucun bouton n'a le focus : une touche (espace, Entrée) tapée au moment où la fenêtre s'ouvre ne doit pas
    # approuver la note sans qu'on l'ait relue ; la note elle-même prend le focus.
    view.focus_set()
    if os.environ.get("NOTE_ESSAI_CAPTURE"):   # essai automatique : fermeture après la capture d'écran
        root.after(int(os.environ["NOTE_ESSAI_CAPTURE"]), root.destroy)
    bring_to_front(root)
    root.mainloop()
    return answer["choice"]


def prepare(note: Path, info: dict, found: list) -> bool:
    """Rédaction puis revue de la note `note` (reprise si elle existe) ; renvoie True si elle est approuvée.
    info : version, head (commit et branche), date, previous et since (la livraison précédente).
    Exigence : NXV_LIVR_REQ_004."""
    old = note.read_text(encoding="utf-8") if note.exists() else ""
    parts = parse(old)
    with_commits = COMMITS_TITLE in old or not old
    struck: "set[str]" = set()   # commits biffés : gardés le temps de la rédaction seulement
    while True:
        edited = editor_window(info, parts, found, struck)
        if edited is None:
            return False
        parts, with_commits, struck = edited
        info.pop("approved", None)                     # toute modification retire l'approbation
        note.parent.mkdir(parents=True, exist_ok=True)
        note.write_text(compose(info, parts, found, with_commits, struck), encoding="utf-8")
        choice = review_window(info, note.read_text(encoding="utf-8"))
        if choice == "approuver":
            info["approved"] = f"{datetime.datetime.now():%d/%m/%Y à %H:%M}"
            note.write_text(compose(info, parts, found, with_commits, struck), encoding="utf-8")
            return True
        if choice == "fermer":
            return False
