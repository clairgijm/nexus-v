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
import {$, escapeHtml, fold, plural} from "./etat.js";

const FUNNEL_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 4h18l-7 8.5V19l-4 2v-8.5z"/></svg>';

// Filtre d'une colonne, comme celui d'Excel, pour les tableaux des pages Exigences et STDHL : un champ Rechercher,
// « (Sélectionner tout) », une case par valeur (son nombre de lignes), puis OK et Annuler ; les cases ne s'appliquent
// qu'à OK. La liste est placée sous le bouton, au-dessus de la page : le cadre défilant du tableau ne la coupe pas ; elle
// se ferme (comme Annuler) par Échap, par un clic ailleurs ou quand la page ou le tableau défile.
// `table` : sélecteur du tableau ; `popup` : id de la liste (placée dans l'en-tête du tableau) ; `label(colonne)` ;
// `info()` : {colonne: [{value, count, title}]} ; `hidden` : {colonne: Set des valeurs décochées} ; `render()` redessine.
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
            + listed.map(v => `<label class="check"${v.title ? ` title="${escapeHtml(v.title)}"` : ""}><input type="checkbox" data-filter-pick="${escapeHtml(v.value)}" ${draft.has(v.value) ? "checked" : ""}> ${escapeHtml(v.value)} <span class="n">(${v.count})</span></label>`).join("")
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
    $open.title = off ? `Filtre ${label} : ${n - off} valeurs montrées sur ${n}` : `Filtrer la colonne ${label}`;
}

// Ligne en cours de modification : amenée à l'écran, le curseur dans son premier champ.
export function showEditedRow(selector) {
    const row = document.querySelector(selector);
    if (!row) return;
    row.scrollIntoView({block: "nearest"});
    row.querySelector("input, select")?.focus();
}

// Lignes de la page `key` (robot, fiches) qui contiennent chaque mot de son champ de recherche (casse et accents
// ignorés), et l'état de sa barre de recherche : montrée quand la page a des lignes, compte et bouton d'effacement
// pendant une recherche.
export function searched(lines, key, fields) {
    const words = fold($(`#${key}-search`).value).split(" ").filter(Boolean);
    const kept = words.length ? lines.filter(l => {
        const text = fold(fields(l).join(" "));
        return words.every(w => text.includes(w));
    }) : lines;
    $(`#${key}-filters`).hidden = !lines.length && !words.length;
    $(`#${key}-filter-clear`).hidden = !words.length;
    $(`#${key}-filter-count`).textContent = words.length ? `${plural(kept.length, "ligne affichée", "lignes affichées")} sur ${lines.length}` : "";
    return kept;
}

// Champ de recherche d'une page (robot, fiches) : chaque saisie redessine la page ; le bouton d'effacement vide le
// champ.
export function searchField(key, render) {
    $(`#${key}-search`).addEventListener("input", render);
    $(`#${key}-filter-clear`).addEventListener("click", () => {
        $(`#${key}-search`).value = "";
        render();
    });
}
