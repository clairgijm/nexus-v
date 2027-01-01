/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page STDHL.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, EMPTY_VALUE, escapeHtml, fold, inSelection, plural, registerPage, selectionNote, sortedNames, state,
    traceLink} from "./etat.js";
import {jsonOptions, request} from "./serveur.js";
import {refresh} from "./chargement.js";
import {columnFilters, filterButton, showEditedRow} from "./tableaux.js";

// Page STDHL : un seul tableau, tous STDHL. Les colonnes STDHL et Tome ont un filtre comme celui d'une colonne Excel ;
// Exigence, Titre et Test demandé, un champ de recherche. Rien n'est mémorisé.
// La colonne STDHL (nom du fichier, classe col-doc) est cachée sauf si son interrupteur, dans l'en-tête, est mis.
const STDHL_COLUMNS = [["tome", "Tome", "narrow"], ["doc", "STDHL", "col-doc narrow"], ["id", "Exigence", ""],
    ["title", "Titre (base des exigences)", ""], ["test", "Test demandé", ""]];
const STDHL_FILTERS = ["tome", "doc"];
let stdhlExport = [];        // lignes montrées (non supprimées), pour l'export Excel
// Exigence : NXV_STDHL_REQ_003.
let stdhlShowDoc = false;    // colonne STDHL montrée (interrupteur de l'en-tête, non mémorisé)
// Filtres appliqués : celui de la colonne STDHL seulement quand elle est montrée.
const stdhlFilters = () => STDHL_FILTERS.filter(k => k !== "doc" || stdhlShowDoc);
let stdhlHidden = {};        // colonne -> valeurs décochées
const stdhlSearch = {};      // colonne -> texte recherché
let stdhlFilterInfo = {};    // colonne -> [{value, count, title}]
try {
    localStorage.removeItem("nexus-v-stdhl-tab");   // onglet mémorisé par la version précédente de la page
} catch { /* stockage indisponible */
}

// ==================================================================================================================
// PAGES STDHL ET FICHES D'ESSAI : tableaux, recherche, résultats modifiés
// ==================================================================================================================
// Dessine la page STDHL : toutes les lignes des STDHL en un tableau, puis les anomalies des documents montrés.
// Exigences : NXV_STDHL_REQ_001, NXV_GEN_REQ_033.
function renderStdhl() {
    // Documents dans l'ordre alphabétique des noms, les numéros dans l'ordre naturel (FCT2 avant FCT10).
    const docs = state.stdhl.filter(d => inSelection(d.releases)).sort((a, b) => byName(a.name, b.name));
    const docName = d => d.name.replace(/\.docx$/i, "");
    $("#stdhl-count").textContent = docs.length || "";
    document.querySelector('.nav-item[data-tab="stdhl"]').title = "STDHL" + (docs.length ? ` : ${plural(docs.length, "document")}` : "");
    // Les titres et les tomes ne sont pas enregistrés avec le STDHL : ils sont pris dans les exigences.
    const known = new Map();
    for (const r of state.requirements) if (!known.has(r.id)) known.set(r.id, r);
    const all = docs.flatMap(d => d.rows.flatMap(row => row.requirements.map(id => ({
        file: d.id, doc: docName(d), id, title: known.get(id)?.title ?? "", tome: known.get(id)?.tome ?? "",
        test: row.test, deleted: row.deleted, manual: row.manual
    }))));
    const columnText = {doc: l => l.doc, tome: l => l.tome, id: l => l.id, title: l => l.title, test: l => l.test};
    const valueOf = (k, l) => columnText[k](l) || EMPTY_VALUE;
    const tomeOrder = sortedNames(Object.keys(state.reqDb.tomes ?? {}));
    stdhlFilterInfo = Object.fromEntries(STDHL_FILTERS.map(k => {
        const counts = new Map(k === "doc" ? docs.map(d => [docName(d), 0]) : []);
        for (const l of all) counts.set(valueOf(k, l), (counts.get(valueOf(k, l)) ?? 0) + (l.deleted ? 0 : 1));
        const named = [...counts.keys()].filter(v => v !== EMPTY_VALUE);
        const values = (k === "tome" ? named.sort((a, b) => (tomeOrder.indexOf(a) + 1 || 1e9) - (tomeOrder.indexOf(b) + 1 || 1e9) || byName(a, b)) : named)
            .concat(counts.has(EMPTY_VALUE) ? [EMPTY_VALUE] : []);
        return [k, values.map(v => ({value: v, count: counts.get(v),
            title: k === "doc" ? (d => d ? `${d.name} — ${d.tome ? `tome ${d.tome}` : "tous les tomes"}` : "")(docs.find(d => docName(d) === v)) : v === EMPTY_VALUE ? "exigences inconnues de la base" : ""}))];
    }));
    const hiddenIn = k => stdhlHidden[k] ??= new Set();
    const active = k => stdhlFilterInfo[k].filter(v => hiddenIn(k).has(v.value)).length;
    const searches = Object.entries(stdhlSearch).map(([k, v]) => [k, fold(v).split(" ").filter(Boolean)]).filter(([, w]) => w.length);
    const key = l => `${l.file}|${l.id}|${l.test}`;
    if (stdhlEdit && stdhlEdit.key !== null && !all.some(l => key(l) === stdhlEdit.key)) stdhlEdit = null;
    const editing = l => stdhlEdit?.key === key(l);
    const shown = all.filter(l => editing(l) || stdhlFilters().every(k => !hiddenIn(k).has(valueOf(k, l)))
        && searches.every(([k, words]) => words.every(w => fold(columnText[k](l)).includes(w))));
    const filtering = searches.length > 0 || stdhlFilters().some(active);
    $("#stdhl-table").classList.toggle("show-doc", stdhlShowDoc);
    $("#stdhl-show-doc").checked = stdhlShowDoc;
    $("#stdhl-filters").hidden = $("#stdhl-toolbar").hidden = !docs.length;
    // L'export Excel prend les lignes montrées, sans les supprimées (toutes sans filtre).
    stdhlExport = shown.filter(l => !l.deleted).map(l => [l.tome, l.doc, l.id, l.title, l.test]);
    $("#stdhl-export").title = `${filtering ? "Les lignes affichées par le filtre" : "Toutes les lignes"}, non supprimées (${stdhlExport.length}) : une seule feuille`;
    $("#stdhl-filter-count").textContent = filtering ? `${plural(shown.length, "ligne affichée", "lignes affichées")} sur ${all.length}` : "";
    $("#stdhl-hint").textContent = docs.length ? selectionNote(docs.length, state.stdhl.length, "STDHL").replace(/^ — /, "") : "Aucun STDHL : en importer depuis la page Accueil (après les Exigences).";
    $("#stdhl-hint").hidden = !$("#stdhl-hint").textContent;
    // Anomalies des documents montrés par le filtre STDHL.
    const issues = docs.filter(d => !stdhlShowDoc || !hiddenIn("doc").has(docName(d))).flatMap(d => d.issues.map(e => `<div class="doc"><b>${escapeHtml(docName(d))}</b> : ${escapeHtml(e)}</div>`));
    $("#stdhl-issues").innerHTML = issues.length ? `<h3>Anomalies des STDHL (${issues.length})</h3>` + issues.join("") : "";
    const $table = $("#stdhl-table");
    if (!docs.length) {
        $table.innerHTML = "";
        $table.dataset.docs = "";
        return;
    }
    // Choix proposés à la saisie : les exigences de la base, et les tests déjà connus.
    $("#stdhl-req-list").innerHTML = state.requirements.map(r => `<option value="${escapeHtml(r.id)}">${escapeHtml(r.title)}</option>`).join("");
    $("#stdhl-test-list").innerHTML = [...new Set(state.stdhl.flatMap(d => d.rows.map(r => r.test)).filter(Boolean))].sort(byName)
        .map(t => `<option value="${escapeHtml(t)}"></option>`).join("");
    // Ligne en cours de modification (ou d'ajout) : champs de saisie, comme dans la page Exigences ; une nouvelle ligne
    // choisit son STDHL (le premier montré par défaut).
    // Colonne STDHL cachée : le choix du STDHL d'une nouvelle ligne passe dans la cellule Tome (vide pour elle).
    const firstShown = docs.find(d => !stdhlShowDoc || !hiddenIn("doc").has(docName(d))) ?? docs[0];
    const docChoice = `<select data-stdhl-field="file" aria-label="STDHL" title="STDHL de la nouvelle ligne">${docs.map(d => `<option value="${d.id}" ${d === firstShown ? "selected" : ""}>${escapeHtml(docName(d))}</option>`).join("")}</select>`;
    const editRow = l => `<tr class="req-manual" data-stdhl-file="${l.file ?? ""}" data-stdhl-req="${escapeHtml(l.id ?? "")}" data-stdhl-test="${escapeHtml(l.test ?? "")}">
      <td>${l.file ? escapeHtml(l.tome ?? "") : stdhlShowDoc ? "" : docChoice}</td>
      <td class="col-doc">${l.file ? escapeHtml(l.doc) : stdhlShowDoc ? docChoice : ""}</td>
      <td><input type="text" class="mono" data-stdhl-field="requirement" list="stdhl-req-list" value="${escapeHtml(l.id ?? "")}"
        placeholder="Exigence" spellcheck="false"></td>
      <td class="wrap">${escapeHtml(l.title ?? "")}</td>
      <td><input type="text" class="mono" data-stdhl-field="test" list="stdhl-test-list" value="${escapeHtml(l.test ?? "")}"
        placeholder="Test demandé (fiche SYS_)" spellcheck="false"></td>
      <td class="actions"><button class="small icon ok" data-stdhl-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-stdhl-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    const viewRow = l => `<tr class="${l.deleted ? "req-deleted" : l.manual ? "req-manual" : ""}" data-stdhl-file="${l.file}" data-stdhl-req="${escapeHtml(l.id)}"
          data-stdhl-test="${escapeHtml(l.test)}" title="${l.deleted ? "supprimée à la main" : l.manual ? "ajoutée à la main" : ""}">
        <td>${escapeHtml(l.tome)}</td><td class="col-doc">${escapeHtml(l.doc)}</td><td class="id">${traceLink(l.id)}</td><td class="wrap">${escapeHtml(l.title)}</td><td>${escapeHtml(l.test)}</td>
        <td class="actions">${l.deleted ? `<button class="small" data-stdhl-action="restore" title="Rétablir la ligne">Rétablir</button>` : `<button class="small" data-stdhl-edit title="Modifier" aria-label="Modifier la ligne ${escapeHtml(l.id)}">✎</button>
             <button class="small" data-stdhl-action="delete" title="Supprimer la ligne (gardée barrée, non vérifiée)"
               aria-label="Supprimer la ligne ${escapeHtml(l.id)}">✕</button>`}</td></tr>`;
    // En-tête : titres, puis les filtres et les champs de recherche ; refait seulement quand la liste des STDHL change.
    if ($table.dataset.docs !== docs.map(d => d.id).join(",") || !$table.tHead) {
        $table.dataset.docs = docs.map(d => d.id).join(",");
        $table.innerHTML = `<thead><tr>${STDHL_COLUMNS.map(([, label, cls]) => `<th class="${cls}">${label}</th>`).join("")}<th></th></tr>
          <tr class="col-search">${STDHL_COLUMNS.map(([k, label, cls]) => `<th class="${cls}">${STDHL_FILTERS.includes(k) ? `<button type="button" class="col-filter-open" data-filter-open="${k}"
          aria-haspopup="true" aria-expanded="false"></button>${k === "doc" ? `<div class="col-filter" id="stdhl-col-filter" role="dialog" hidden></div>` : ""}` : `<input type="search" data-col-search="${k}" value="${escapeHtml(stdhlSearch[k] ?? "")}"
          title="Rechercher dans la colonne ${label}" aria-label="Rechercher dans la colonne ${label}" spellcheck="false">`}</th>`).join("")}<th class="actions"><button type="button" class="small" id="stdhl-filter-clear" hidden title="Tous les filtres et toutes les recherches du tableau effacés">Effacer</button></th></tr></thead><tbody></tbody>`;
    }
    $("#stdhl-filter-clear").hidden = !filtering;
    for (const k of STDHL_FILTERS) filterButton($table.querySelector(`[data-filter-open="${k}"]`), STDHL_COLUMNS.find(c => c[0] === k)[1], active(k), stdhlFilterInfo[k].length);
    $table.tBodies[0].innerHTML = (stdhlEdit?.key === null ? editRow({}) : "") + shown.map(l => editing(l) ? editRow(l) : viewRow(l)).join("")
        + (shown.length || stdhlEdit?.key === null ? "" : `<tr><td colspan="${STDHL_COLUMNS.length + 1}" class="empty">${all.length ? "Aucune ligne ne correspond aux filtres." : "Aucune exigence de la base dans ces STDHL."}</td></tr>`);
}

columnFilters({
    table: "#stdhl-table", popup: "stdhl-col-filter", label: col => STDHL_COLUMNS.find(c => c[0] === col)[1],
    info: () => stdhlFilterInfo, hidden: () => stdhlHidden, render: () => renderStdhl()
});
// Interrupteur « Fichier STDHL » : montre ou cache la colonne du nom du fichier.
$("#stdhl-show-doc").addEventListener("change", e => {
    stdhlShowDoc = e.target.checked;
    renderStdhl();
});
// Recherche de chaque colonne, appliquée pendant la saisie ; « Effacer » : toutes les valeurs, aucune recherche.
$("#stdhl-table").addEventListener("input", e => {
    if (!e.target.matches("[data-col-search]")) return;
    stdhlSearch[e.target.dataset.colSearch] = e.target.value;
    renderStdhl();
});
$("#stdhl-table").addEventListener("click", e => {
    if (!e.target.closest("#stdhl-filter-clear")) return;
    for (const k of Object.keys(stdhlSearch)) delete stdhlSearch[k];
    for (const input of document.querySelectorAll("#stdhl-table [data-col-search]")) input.value = "";
    stdhlHidden = {};
    renderStdhl();
});

// Modifications à la main des lignes des STDHL : ✎ met la ligne en saisie, ✓ l'enregistre, ✕ annule ; ✕ sur une
// ligne la supprime (gardée barrée), « Rétablir » annule la suppression ; « Ajouter une exigence » ajoute une ligne au
// STDHL choisi.
let stdhlEdit = null;   // { key: "n° du STDHL|exigence|test" } de la ligne modifiée ; key null : nouvelle ligne
// Exigences : NXV_STDHL_REQ_004, NXV_STDHL_REQ_005.
async function saveStdhlChange(fileId, body) {
    try {
        await request("api/stdhl/edit", jsonOptions("POST", {file_id: fileId, ...body}));
        $("#stdhl-status").textContent = "";
        stdhlEdit = null;
        await refresh();
    } catch (err) {
        $("#stdhl-status").textContent = err.message;
    }
}

// Export Excel des lignes montrées : envoyées au serveur, le fichier reçu est enregistré sous le nom qu'il donne.
$("#stdhl-export").addEventListener("click", async () => {
    try {
        const response = await request("api/stdhl/export", jsonOptions("POST", {rows: stdhlExport}));
        const name = /filename="([^"]+)"/.exec(response.headers.get("Content-Disposition") ?? "")?.[1] ?? "NEXUS-V_STDHL.xlsx";
        const link = Object.assign(document.createElement("a"), {href: URL.createObjectURL(await response.blob()), download: name});
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
        $("#stdhl-status").textContent = "";
    } catch (e) {
        $("#stdhl-status").textContent = (e.message || String(e));
    }
});

$("#stdhl-add").addEventListener("click", () => {
    stdhlEdit = {key: null};
    $("#stdhl-status").textContent = "";
    renderStdhl();
    document.querySelector('#stdhl-table input[data-stdhl-field="requirement"]')?.focus();
});
$("#stdhl-table").addEventListener("click", e => {
    const tr = e.target.closest("tr[data-stdhl-req]");
    if (!tr) return;
    const file = Number(tr.dataset.stdhlFile) || null;
    const old = {requirement: tr.dataset.stdhlReq, test: tr.dataset.stdhlTest};
    const value = f => tr.querySelector(`[data-stdhl-field="${f}"]`)?.value.trim() ?? "";
    const act = e.target.closest("[data-stdhl-action]");
    if (act) return saveStdhlChange(file, {action: act.dataset.stdhlAction, ...old});
    if (e.target.closest("[data-stdhl-edit]")) {
        stdhlEdit = {key: `${file}|${old.requirement}|${old.test}`};
        $("#stdhl-status").textContent = "";
        renderStdhl();
        showEditedRow(`#stdhl-table tr[data-stdhl-file="${file}"][data-stdhl-req="${CSS.escape(old.requirement)}"][data-stdhl-test="${CSS.escape(old.test)}"]`);
    } else if (e.target.closest("[data-stdhl-cancel]")) {
        stdhlEdit = null;
        $("#stdhl-status").textContent = "";
        renderStdhl();
    } else if (e.target.closest("[data-stdhl-save]")) {
        if (stdhlEdit?.key === null) void saveStdhlChange(Number(value("file")), {
            action: "add", requirement: value("requirement"), test: value("test")
        }); else void saveStdhlChange(file, {
            action: "update", ...old, new_requirement: value("requirement"), new_test: value("test")
        });
    }
});
$("#stdhl-table").addEventListener("keydown", e => {
    if (!e.target.matches("input[data-stdhl-field]")) return;
    if (e.key === "Enter") e.target.closest("tr").querySelector("[data-stdhl-save]").click();
    if (e.key === "Escape") e.target.closest("tr").querySelector("[data-stdhl-cancel]").click();
});

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("stdhl", renderStdhl);
