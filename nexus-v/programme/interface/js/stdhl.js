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
import {$, byName, escapeHtml, inSelection, plural, registerPage, selectionNote, state, traceLink} from "./etat.js";
import {jsonOptions, request, savePageSettings} from "./serveur.js";
import {refresh} from "./chargement.js";
import {showEditedRow, TableFilters} from "./tableaux.js";

// Page STDHL : un seul tableau, tous STDHL. Les colonnes STDHL et Tome ont un filtre comme celui d'une colonne Excel ;
// Exigence, Titre et Test demandé, un champ de recherche. Rien n'est mémorisé.
// La colonne STDHL (nom du fichier, classe col-doc) est cachée sauf si son interrupteur, dans l'en-tête, est mis ; son
// filtre ne compte alors pas.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035.
const STDHL_COLUMNS = [["tome", "Tome", "narrow", "values"], ["doc", "STDHL", "col-doc narrow", "values"],
    ["id", "Exigence", "", "search"], ["title", "Titre (base des exigences)", "", "search"], ["test", "Test demandé", "", "search"]]
    .map(([key, label, cls, filter]) => ({key, label, cls, filter, text: l => l[key] ?? ""}));
let stdhlExport = [];        // lignes montrées (non supprimées), pour l'export Excel
// Colonne STDHL montrée : interrupteur de l'en-tête, mémorisé dans la configuration (réglage à l'envers
// stdhl_hide_file, colonne masquée par défaut).
// Exigence : NXV_STDHL_REQ_003.
let stdhlShowDoc = false;
const stdhlFilters = new TableFilters({
    table: "#stdhl-table", popup: "stdhl-col-filter", columns: STDHL_COLUMNS, counter: "#stdhl-filter-count",
    nouns: ["ligne affichée", "lignes affichées"], render: () => renderStdhl()
});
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
    stdhlShowDoc = state.config?.stdhl_hide_file === false;
    const key = l => `${l.file}|${l.id}|${l.test}`;
    if (stdhlEdit && stdhlEdit.key !== null && !all.some(l => key(l) === stdhlEdit.key)) stdhlEdit = null;
    const editing = l => stdhlEdit?.key === key(l);
    // Les STDHL dans leur ordre, même sans ligne montrée ; les tomes par nom.
    const shown = stdhlFilters.apply(all, {
        keep: editing, order: {doc: docs.map(docName)}, shown: k => k !== "doc" || stdhlShowDoc
    });
    const filtering = stdhlFilters.filtering;
    const docHidden = d => stdhlShowDoc && !!stdhlFilters.hidden.doc?.has(docName(d));
    $("#stdhl-table").classList.toggle("show-doc", stdhlShowDoc);
    $("#stdhl-show-doc").checked = stdhlShowDoc;
    $("#stdhl-filters").hidden = $("#stdhl-toolbar").hidden = !docs.length;
    // L'export Excel prend les lignes montrées, sans les supprimées (toutes sans filtre).
    stdhlExport = shown.filter(l => !l.deleted).map(l => [l.tome, l.doc, l.id, l.title, l.test]);
    $("#stdhl-export").title = `${filtering ? "Les lignes affichées par le filtre" : "Toutes les lignes"}, non supprimées (${stdhlExport.length}) : une seule feuille`;
    $("#stdhl-hint").textContent = docs.length ? selectionNote(docs.length, state.stdhl.length, "STDHL").replace(/^ — /, "") : "Aucun STDHL : en importer depuis la page Accueil (après les Exigences).";
    $("#stdhl-hint").hidden = !$("#stdhl-hint").textContent;
    // Anomalies des documents montrés par le filtre STDHL.
    const issues = docs.filter(d => !docHidden(d)).flatMap(d => d.issues.map(e => `<div class="doc"><b>${escapeHtml(docName(d))}</b> : ${escapeHtml(e)}</div>`));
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
    const firstShown = docs.find(d => !docHidden(d)) ?? docs[0];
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
        <td class="actions">${l.deleted ? `<button class="small" data-stdhl-action="restore" title="Rétablir la ligne">Rétablir</button>`
          : stdhlConfirm === key(l) ? `<button class="small icon ok" data-stdhl-action="delete" title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
             <button class="small icon ko" data-stdhl-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-stdhl-edit title="Modifier" aria-label="Modifier la ligne ${escapeHtml(l.id)}">✎</button>
             <button class="small" data-stdhl-delete title="${l.manual ? "Supprimer la ligne" : "Supprimer la ligne (gardée barrée, non vérifiée)"}"
               aria-label="Supprimer la ligne ${escapeHtml(l.id)}">✕</button>`}</td></tr>`;
    // En-tête : titres, puis les filtres et les champs de recherche ; refait seulement quand la liste des STDHL change.
    if ($table.dataset.docs !== docs.map(d => d.id).join(",") || !$table.tHead) {
        $table.dataset.docs = docs.map(d => d.id).join(",");
        $table.innerHTML = `<thead><tr>${STDHL_COLUMNS.map(c => `<th class="${c.cls}">${c.label}</th>`).join("")}<th></th></tr>
          ${stdhlFilters.headRow()}</thead><tbody></tbody>`;
    }
    stdhlFilters.update();
    $table.tBodies[0].innerHTML = (stdhlEdit?.key === null ? editRow({}) : "") + shown.map(l => editing(l) ? editRow(l) : viewRow(l)).join("")
        + (shown.length || stdhlEdit?.key === null ? "" : `<tr><td colspan="${STDHL_COLUMNS.length + 1}" class="empty">${all.length ? "Aucune ligne ne correspond aux filtres." : "Aucune exigence de la base dans ces STDHL."}</td></tr>`);
}

// Interrupteur « Fichier STDHL » : montre ou cache la colonne du nom du fichier, choix enregistré aussitôt.
// Exigence : NXV_STDHL_REQ_003.
$("#stdhl-show-doc").addEventListener("change", e => {
    void savePageSettings({stdhl_hide_file: !e.target.checked}, $("#stdhl-status"));
    renderStdhl();
});

// Modifications à la main des lignes des STDHL : ✎ met la ligne en saisie, ✓ l'enregistre, ✕ annule ; ✕ sur une
// ligne demande la confirmation dans la ligne, puis la supprime (gardée barrée, sauf une ligne ajoutée à la main),
// « Rétablir » annule la suppression ; « Ajouter une exigence » ajoute une ligne au STDHL choisi.
let stdhlEdit = null;      // { key: "n° du STDHL|exigence|test" } de la ligne modifiée ; key null : nouvelle ligne
let stdhlConfirm = null;   // clé de la ligne dont la suppression attend une confirmation
// Exigences : NXV_STDHL_REQ_004, NXV_STDHL_REQ_005, NXV_GEN_REQ_037, NXV_GEN_REQ_041.
async function saveStdhlChange(fileId, body) {
    try {
        await request("api/stdhl/edit", jsonOptions("POST", {file_id: fileId, ...body}));
        $("#stdhl-status").textContent = "";
        stdhlEdit = stdhlConfirm = null;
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
    if (e.target.closest("[data-stdhl-delete]")) {
        stdhlConfirm = `${file}|${old.requirement}|${old.test}`;
        stdhlEdit = null;
        renderStdhl();
    } else if (e.target.closest("[data-stdhl-edit]")) {
        stdhlEdit = {key: `${file}|${old.requirement}|${old.test}`};
        stdhlConfirm = null;
        $("#stdhl-status").textContent = "";
        renderStdhl();
        showEditedRow(`#stdhl-table tr[data-stdhl-file="${file}"][data-stdhl-req="${CSS.escape(old.requirement)}"][data-stdhl-test="${CSS.escape(old.test)}"]`);
    } else if (e.target.closest("[data-stdhl-cancel]")) {
        stdhlEdit = stdhlConfirm = null;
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
