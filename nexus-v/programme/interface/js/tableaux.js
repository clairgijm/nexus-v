/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Tableau commun : filtres par colonne, recherches.
// Exigence : NXV_CONC_REQ_047.
import {$, EMPTY_VALUE, escapeHtml, fold, plural, sortedNames} from "./etat.js";

const FUNNEL_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 4h18l-7 8.5V19l-4 2v-8.5z"/></svg>';

// Filtre d'une colonne, comme celui d'Excel, pour les tableaux de données (TableFilters) : un champ Rechercher,
// « (Sélectionner tout) », une case par valeur (son nombre de lignes), puis OK et Annuler ; les cases ne s'appliquent
// qu'à OK. La liste est placée sous le bouton, au-dessus de la page : le cadre défilant du tableau ne la coupe pas ; elle
// se ferme (comme Annuler) par Échap, par un clic ailleurs ou quand la page ou le tableau défile.
// `table` : sélecteur du tableau ; `popup` : id de la liste (placée dans l'en-tête du tableau) ; `label(colonne)` ;
// `info()` : {colonne: [{value, count}]} ; `hidden` : {colonne: Set des valeurs décochées} ; `render()` redessine. Aucune
// info-bulle : les éléments du filtre n'ont qu'un aria-label.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034.
export function columnFilters({table, popup, label, info, hidden, render}) {
    let column = null;   // colonne dont le filtre est ouvert
    let draft = null;    // valeurs cochées dans le filtre ouvert, appliquées par OK
    const $table = $(table);
    function open(col) {
        const $filter = $(`#${popup}`);
        if (!$filter) return;
        for (const b of $table.querySelectorAll("[data-filter-open]")) b.setAttribute("aria-expanded", String(b.dataset.filterOpen === col));
        column = col;
        if (!col) {
            $filter.hidden = true;
            return;
        }
        draft = new Set(info()[col].map(v => v.value).filter(v => !hidden()[col]?.has(v)));
        $filter.setAttribute("aria-label", `Filtre de la colonne ${label(col)}`);
        $filter.innerHTML = `<input type="search" class="col-filter-search" placeholder="Rechercher" aria-label="Rechercher une valeur" spellcheck="false">
      <div class="col-filter-list"></div>
      <div class="col-filter-buttons"><button type="button" class="small" data-filter-ok>OK</button>
        <button type="button" class="small" data-filter-cancel>Annuler</button></div>`;
        list();
        const at = $table.querySelector(`[data-filter-open="${col}"]`).getBoundingClientRect();
        $filter.hidden = false;
        $filter.style.top = `${at.bottom + 4}px`;
        $filter.style.left = `${Math.max(8, Math.min(at.left - 8, innerWidth - $filter.offsetWidth - 8))}px`;
        $filter.querySelector(".col-filter-search").focus();
    }
    // Les cases du filtre ouvert, d'après sa recherche : « (Sélectionner tout) » coche ou décoche les valeurs montrées.
    function list() {
        const $filter = $(`#${popup}`);
        const words = fold($filter.querySelector(".col-filter-search").value).split(" ").filter(Boolean);
        const listed = info()[column].filter(v => words.every(w => fold(v.value).includes(w)));
        const picked = listed.filter(v => draft.has(v.value)).length;
        $filter.querySelector(".col-filter-list").innerHTML = listed.length ? `<label class="check all"><input type="checkbox" data-filter-all ${picked && picked === listed.length ? "checked" : ""}> (Sélectionner tout)</label>`
            + listed.map(v => `<label class="check"><input type="checkbox" data-filter-pick="${escapeHtml(v.value)}" ${draft.has(v.value) ? "checked" : ""}> ${escapeHtml(v.value)} <span class="n">(${v.count})</span></label>`).join("")
            : `<span class="hint">Aucune valeur ne correspond.</span>`;
        const $all = $filter.querySelector("[data-filter-all]");
        if ($all) $all.indeterminate = picked > 0 && picked < listed.length;
        // OK n'est possible qu'avec au moins une valeur cochée (comme Excel).
        $filter.querySelector("[data-filter-ok]").disabled = draft.size === 0;
    }
    $table.addEventListener("click", e => {
        const button = e.target.closest("[data-filter-open]");
        if (button) open(column === button.dataset.filterOpen ? null : button.dataset.filterOpen);
        else if (e.target.closest("[data-filter-cancel]")) open(null);
        else if (e.target.closest("[data-filter-ok]")) {
            hidden()[column] = new Set(info()[column].map(v => v.value).filter(v => !draft.has(v)));
            open(null);
            render();
        }
    });
    $table.addEventListener("change", e => {
        if (e.target.matches("[data-filter-all]")) {
            for (const box of $(`#${popup}`).querySelectorAll("[data-filter-pick]")) {
                if (e.target.checked) draft.add(box.dataset.filterPick); else draft.delete(box.dataset.filterPick);
            }
        } else if (e.target.matches("[data-filter-pick]")) {
            if (e.target.checked) draft.add(e.target.dataset.filterPick); else draft.delete(e.target.dataset.filterPick);
        } else return;
        list();
    });
    // La recherche du filtre (elle ne filtre que sa liste de valeurs) ; Entrée vaut OK.
    $table.addEventListener("input", e => {
        if (e.target.matches(".col-filter-search")) list();
    });
    $table.addEventListener("keydown", e => {
        if (e.target.matches(".col-filter-search") && e.key === "Enter") $(`#${popup} [data-filter-ok]:not(:disabled)`)?.click();
    });
    document.addEventListener("click", e => {
        if (column && !e.target.closest(`#${popup}, ${table} [data-filter-open]`)) open(null);
    });
    document.addEventListener("keydown", e => {
        if (e.key === "Escape" && column) open(null);
    });
    document.addEventListener("scroll", e => {
        if (column && !e.target.closest?.(`#${popup}`)) open(null);
    }, true);
}

// Bouton d'un filtre : « Tous », ou un entonnoir et le nombre de valeurs montrées quand des valeurs sont masquées
// (comme Excel) ; la flèche ▾ à droite.
export function filterButton($open, label, off, n) {
    $open.classList.toggle("active", off > 0);
    $open.innerHTML = `<span>${off ? `${FUNNEL_ICON} ${n - off}/${n}` : "Tous"}</span><span class="arrow">▾</span>`;
    $open.setAttribute("aria-label", off ? `Filtre ${label} : ${n - off} valeurs montrées sur ${n}` : `Filtrer la colonne ${label}`);
}

// Ligne en cours de modification : amenée à l'écran, le curseur dans son premier champ.
export function showEditedRow(selector) {
    const row = document.querySelector(selector);
    if (!row) return;
    row.scrollIntoView({block: "nearest"});
    row.querySelector("input, select")?.focus();
}

// Filtres d'un tableau de données, les mêmes dans toutes les pages : sous chaque en-tête, un filtre par valeurs
// (columnFilters) ou une recherche dans la colonne, ou rien ; le nombre de lignes affichées sur le total ; un bouton
// « Effacer le filtre » qui retire tous les filtres et toutes les recherches. Rien n'est mémorisé.
// `table` : sélecteur du tableau ; `popup` : id de la liste des valeurs ; `columns` : [{key, label, cls, filter, text,
// values}] où filter vaut "values", "search" ou "" (aucun filtre), text(ligne) donne le texte de la colonne et
// values(ligne), pour une colonne à plusieurs valeurs par ligne, la liste de ses valeurs ; `counter` : sélecteur du
// compteur ; `nouns` : [singulier, pluriel] des lignes affichées ; `render()` redessine la page ; `clear` : sélecteur
// du bouton « Effacer le filtre » d'un tableau sans colonne de boutons (placé près du compteur).
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
export class TableFilters {
    constructor({table, popup, columns, counter, nouns, render, clear = null}) {
        Object.assign(this, {table, popup, columns, counter, nouns, render, clearButton: clear});
        this.hidden = {};      // colonne -> Set des valeurs décochées
        this.search = {};      // colonne -> texte recherché
        this.info = {};        // colonne -> [{value, count}] : les valeurs de chaque filtre
        this.filtering = false;
        columnFilters({
            table, popup, label: key => this.column(key).label, info: () => this.info, hidden: () => this.hidden, render
        });
        const $table = $(table);
        $table.classList.add("filter-table");
        $table.addEventListener("input", e => {
            if (!e.target.matches("[data-col-search]")) return;
            this.search[e.target.dataset.colSearch] = e.target.value;
            render();
        });
        $table.addEventListener("click", e => {
            if (!e.target.closest("[data-filter-clear]")) return;
            this.clear();
            render();
        });
        if (clear) $(clear).addEventListener("click", () => {
            this.clear();
            render();
        });
    }

    column(key) {
        return this.columns.find(c => c.key === key);
    }

    // Valeurs d'une ligne dans une colonne à filtre : « (Vides) » quand elle n'en a pas.
    valuesOf(column, row) {
        const values = column.values ? column.values(row) : [column.text(row)];
        const named = values.filter(v => v !== "" && v !== null && v !== undefined);
        return named.length ? named.map(String) : [EMPTY_VALUE];
    }

    // Les lignes montrées : celles qui passent les filtres et les recherches des colonnes montrées (`shown(clé)`), et
    // toujours celles que `keep` retient (ligne en cours d'ajout ou de modification). Les valeurs de chaque filtre
    // viennent de toutes les lignes, avec leur nombre de lignes comptées (`counted`, les non supprimées) ; `order` donne
    // pour une colonne ses valeurs dans leur ordre (présentes ou non), les autres sont triées par nom, « (Vides) » à la
    // fin.
    apply(rows, {keep = () => false, counted = row => !row.deleted, order = {}, shown = () => true} = {}) {
        const used = this.columns.filter(c => c.filter && shown(c.key));
        this.info = {};
        for (const c of this.columns.filter(c => c.filter === "values")) {
            const counts = new Map((order[c.key] ?? []).map(v => [v, 0]));
            for (const row of rows) {
                for (const v of this.valuesOf(c, row)) counts.set(v, (counts.get(v) ?? 0) + (counted(row) ? 1 : 0));
            }
            const named = [...counts.keys()].filter(v => v !== EMPTY_VALUE);
            const values = (order[c.key] ? named : sortedNames(named)).concat(counts.has(EMPTY_VALUE) ? [EMPTY_VALUE] : []);
            this.info[c.key] = values.map(v => ({value: v, count: counts.get(v)}));
        }
        const words = Object.fromEntries(used.filter(c => c.filter === "search")
            .map(c => [c.key, fold(this.search[c.key] ?? "").split(" ").filter(Boolean)]).filter(([, w]) => w.length));
        const hiding = used.filter(c => c.filter === "values" && this.off(c.key));
        this.filtering = Object.keys(words).length > 0 || hiding.length > 0;
        this.total = rows.length;
        this.shown = rows.filter(row => keep(row)
            || hiding.every(c => this.valuesOf(c, row).some(v => !this.hidden[c.key].has(v)))
            && Object.entries(words).every(([k, ws]) => ws.every(w => fold(this.column(k).text(row)).includes(w))));
        return this.shown;
    }

    // Nombre de valeurs présentes décochées dans le filtre d'une colonne.
    off(key) {
        return (this.info[key] ?? []).filter(v => this.hidden[key]?.has(v.value)).length;
    }

    // Seconde ligne de l'en-tête : le bouton de chaque filtre par valeurs (la liste des valeurs, une pour tout le
    // tableau, dans la première colonne), le champ de chaque recherche, puis « Effacer le filtre » au-dessus des
    // boutons des lignes. `actions` : le tableau a une colonne de boutons (sinon, le bouton est hors du tableau).
    headRow(actions = true) {
        const first = this.columns.find(c => c.filter === "values")?.key;
        const cells = this.columns.map(c => {
            const inner = c.filter === "values" ? `<button type="button" class="col-filter-open" data-filter-open="${c.key}"
          aria-haspopup="true" aria-expanded="false"></button>${c.key === first ? `<div class="col-filter" id="${this.popup}" role="dialog" hidden></div>` : ""}`
                : c.filter === "search" ? `<input type="search" data-col-search="${c.key}" value="${escapeHtml(this.search[c.key] ?? "")}"
          aria-label="Rechercher dans la colonne ${escapeHtml(c.label)}" spellcheck="false">` : "";
            return `<th class="${c.cls ?? ""}">${inner}</th>`;
        }).join("");
        const clear = `<button type="button" class="small" data-filter-clear hidden>Effacer le filtre</button>`;
        return `<tr class="col-search">${cells}${actions ? `<th class="actions">${clear}</th>` : ""}</tr>`;
    }

    // Dessine le tableau : l'en-tête (titres `head`, puis la ligne des filtres) seulement quand il manque ou que `key`
    // change, pour garder la saisie en cours d'une recherche et la liste des valeurs ouverte ; puis le corps `body` et
    // update(). `actions` : le tableau a une colonne de boutons.
    draw(body, {head = null, actions = false, key = ""} = {}) {
        const $table = $(this.table);
        if (!$table.tHead || $table.dataset.head !== key) {
            $table.dataset.head = key;
            const titles = head ?? this.columns.map(c => `<th class="${c.cls ?? ""}">${escapeHtml(c.label)}</th>`).join("");
            $table.innerHTML = `<thead><tr>${titles}${actions ? "<th></th>" : ""}</tr>${this.headRow(actions)}</thead><tbody></tbody>`;
        }
        $table.tBodies[0].innerHTML = body;
        this.update();
    }

    // Après le dessin du tableau : hauteur de la ligne des titres, boutons des filtres (entonnoir quand des valeurs
    // sont décochées), « Effacer le filtre » montré pendant un filtre ou une recherche, compteur des lignes affichées
    // sur le total.
    update() {
        const $table = $(this.table);
        // La ligne des filtres reste visible au défilement, juste sous celle des titres (une ou deux lignes de texte).
        // Arrondi vers le bas : les deux lignes se recouvrent d'une fraction de pixel plutôt que de laisser un jour.
        const titles = Math.floor($table.tHead?.rows[0]?.getBoundingClientRect().height ?? 0);
        if (titles) $table.style.setProperty("--titles-height", `${titles}px`);
        for (const c of this.columns.filter(c => c.filter === "values")) {
            const $open = $table.querySelector(`[data-filter-open="${c.key}"]`);
            if ($open) filterButton($open, c.label, this.off(c.key), this.info[c.key].length);
        }
        for (const $clear of $table.querySelectorAll("[data-filter-clear]")) $clear.hidden = !this.filtering;
        if (this.clearButton) $(this.clearButton).hidden = !this.filtering;
        if (this.counter) $(this.counter).textContent = this.filtering ? `${plural(this.shown.length, ...this.nouns)} sur ${this.total}` : "";
    }

    // Retire tous les filtres et toutes les recherches.
    clear() {
        this.hidden = {};
        for (const key of Object.keys(this.search)) delete this.search[key];
        for (const input of $(this.table).querySelectorAll("[data-col-search]")) input.value = "";
    }
}
