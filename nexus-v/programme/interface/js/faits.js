/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Faits techniques.
// Exigence : NXV_CONC_REQ_047.
import {$, escapeHtml, FACT_SEVERITIES, plural, registerPage, severityLabel, state, traceLink} from "./etat.js";
import {store} from "./serveur.js";
import {refresh} from "./chargement.js";
import {TableFilters} from "./tableaux.js";

// Page Faits techniques : la liste, avec les exigences de chaque fait ; ajout, modification et suppression.
let faitEdit = null;      // id du fait en cours de modification ; "new" : nouveau fait
let faitConfirm = null;   // id du fait dont la suppression attend une confirmation

// ==================================================================================================================
// PAGE FAITS TECHNIQUES : liste, ajout, modification
// ==================================================================================================================
// Filtres du tableau : valeurs sous Sévérité et Fichier, recherche sous Numéro, Description et Exigences.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const faitsFilters = new TableFilters({
    table: "#faits-table", popup: "faits-col-filter", counter: "#faits-filter-count",
    nouns: ["fait technique affiché", "faits techniques affichés"], render: () => renderFaits(),
    columns: [
        {key: "number", label: "Numéro", filter: "search", text: f => f.number},
        {key: "description", label: "Description", filter: "search", text: f => f.description},
        {key: "severity", label: "Sévérité", filter: "values", text: f => FACT_SEVERITIES[f.severity] ?? ""},
        {key: "requirements", label: "Exigences", filter: "search", text: f => f.requirements.join(" ")},
        {key: "file", label: "Fichier", filter: "values", text: f => f.file ?? ""}
    ]
});

// Exigences : NXV_FT_REQ_003, NXV_FT_REQ_010, NXV_GEN_REQ_037, NXV_GEN_REQ_038.
function renderFaits() {
    const facts = state.faitsDb?.faits ?? [];
    // Pastille du menu : le nombre de fichiers de faits techniques importés (NXV_GEN_REQ_007).
    $("#faits-count").textContent = state.records.filter(r => r.slot === "ft").length || "";
    document.querySelector('.nav-item[data-tab="faits"]').title = "Faits techniques" + ((n => n ? ` : ${plural(n, "fait technique", "faits techniques")}` : "")(facts.filter(f => !f.deleted).length));
    const shown = faitsFilters.apply(facts, {keep: f => faitEdit === f.id});
    // Les exigences de la base, lues dans state.reqDb : refresh dessine cette page avant de calculer state.requirements.
    const inBase = new Set(Object.values(state.reqDb?.tomes ?? {})
        .flatMap(t => t.requirements.filter(r => !r.deleted).map(r => r.id)));
    const requirementsOf = f => f.requirements.map(i => traceLink(i, "", inBase.has(i))).join(", ") || `<span class="hint">aucune</span>`;
    const editRow = f => `<tr data-fait="${f.id ?? "new"}">
      <td><input type="text" class="mono" data-field="number" value="${escapeHtml(f.number ?? "")}" placeholder="Numéro"></td>
      <td><input type="text" data-field="description" value="${escapeHtml(f.description ?? "")}" placeholder="Description"></td>
      <td><select data-field="severity" aria-label="Sévérité"><option value="">Sévérité…</option>${Object.entries(FACT_SEVERITIES).map(([value, label]) => `<option value="${value}"${f.severity === value ? " selected" : ""}>${label}</option>`).join("")}</select></td>
      <td class="ft-list">${f.id ? requirementsOf(f) : ""}</td><td>${escapeHtml(f.file ?? "")}</td>
      <td class="actions"><button class="small icon ok" data-fait-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-fait-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    // Corrections à la main : ajouté ou modifié en bleu, supprimé barré avec Rétablir, dit au survol de la ligne
    // (NXV_GEN_REQ_038).
    const mark = f => f.deleted ? ["req-deleted", "supprimé à la main"] : f.manual === "added" ? ["req-manual", "ajouté à la main"]
        : f.manual ? ["req-manual", "modifié à la main"] : ["", ""];
    const viewRow = f => `<tr data-fait="${f.id}" class="${mark(f)[0]}" title="${mark(f)[1]}"><td class="id">${escapeHtml(f.number)}</td>
      <td class="wrap">${escapeHtml(f.description)}</td><td>${severityLabel(f)}</td><td class="ft-list wrap">${requirementsOf(f)}</td>
      <td class="wrap">${f.file ? escapeHtml(f.file) : `<span class="hint">saisi à la main</span>`}</td>
      <td class="actions">${f.deleted ? `<button class="small" data-fait-restore>Rétablir</button>` : faitConfirm === f.id ? `<button class="small icon ok" data-fait-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
           <button class="small icon ko" data-fait-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-fait-edit title="Modifier">✎</button>
           <button class="small" data-fait-delete title="${f.file_id ? "Supprimer (gardé barré, laissé de côté par la vérification)" : "Supprimer (ses associations aux exigences aussi)"}">✕</button>`}</td></tr>`;
    if (!facts.length && faitEdit !== "new") {
        $("#faits-table").innerHTML = `<tbody><tr><td class="hint">Aucun fait technique : en importer depuis la page Accueil, ou « Ajouter un fait technique ».</td></tr></tbody>`;
        $("#faits-filter-count").textContent = "";
        return;
    }
    faitsFilters.draw((faitEdit === "new" ? editRow({}) : "") + shown.map(f => faitEdit === f.id ? editRow(f) : viewRow(f)).join("")
        + (shown.length || faitEdit === "new" ? "" : `<tr><td colspan="6" class="empty">Aucun fait technique ne correspond aux filtres.</td></tr>`), {actions: true});
}

// Envoie une saisie d'un fait technique, puis recharge tout (la page Exigences montre les faits de chacune).
// Exigences : NXV_FT_REQ_002, NXV_FT_REQ_003.
async function saveFait(body) {
    try {
        await store.editFait(body);
        $("#faits-status").textContent = "";
        faitEdit = null;
        faitConfirm = null;
        await refresh();
    } catch (e) {
        $("#faits-status").textContent = (e.message || String(e));
    }
}

$("#faits-add").addEventListener("click", () => {
    faitEdit = "new";
    faitConfirm = null;
    $("#faits-status").textContent = "";
    renderFaits();
    $("#faits-table [data-field=number]")?.focus();
});
$("#faits-table").addEventListener("click", e => {
    const row = e.target.closest("tr[data-fait]");
    if (!row) return;
    const id = row.dataset.fait === "new" ? null : Number(row.dataset.fait);
    if (e.target.matches("[data-fait-edit]")) {
        faitEdit = id;
        faitConfirm = null;
        renderFaits();
        $(`#faits-table tr[data-fait="${id}"] [data-field=number]`)?.focus();
    } else if (e.target.matches("[data-fait-cancel]")) {
        faitEdit = null;
        faitConfirm = null;
        $("#faits-status").textContent = "";
        renderFaits();
    } else if (e.target.matches("[data-fait-delete]")) {
        faitConfirm = id;
        renderFaits();
    } else if (e.target.matches("[data-fait-delete-ok]")) void saveFait({
        action: "delete",
        id
    }); else if (e.target.matches("[data-fait-restore]")) void saveFait({
        action: "restore",
        id
    }); else if (e.target.matches("[data-fait-save]")) {
        const value = f => row.querySelector(`[data-field=${f}]`).value;
        void saveFait({action: id === null ? "add" : "update", id, number: value("number"), description: value("description"), severity: value("severity")});
    }
});
// Entrée enregistre, Échap annule, dans la ligne en cours de modification.
$("#faits-table").addEventListener("keydown", e => {
    if (!e.target.matches("input[data-field], select[data-field]")) return;
    if (e.key === "Enter") e.target.closest("tr").querySelector("[data-fait-save]").click();
    if (e.key === "Escape") e.target.closest("tr").querySelector("[data-fait-cancel]").click();
});

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("faits", renderFaits);
