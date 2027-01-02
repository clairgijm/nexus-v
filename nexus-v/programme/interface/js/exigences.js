/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Exigences : tableau par tome, modifications à la main, faits techniques liés.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, escapeHtml, FACT_SEVERITIES, faitsUsed, inSelection, on, plural, registerPage, resultKey, resultTag,
    selectionNote, setTestResults, severityLabel, shownFaits, sortedNames, state, testResultOf,
    traceLink} from "./etat.js";
import {savePageSettings, store} from "./serveur.js";
import {refresh} from "./chargement.js";
import {showEditedRow, TableFilters} from "./tableaux.js";

// Page « Exigences » : un seul tableau, tous tomes. Les colonnes Tome, IADT, MOC, Délégation, Validation, Clé,
// Spéciale, Faits techniques et Résultat (résultat des tests) ont un filtre comme celui d'une colonne Excel (valeurs à
// cocher) ; Exigence et Titre, un champ de recherche. Les filtres et les recherches ne sont pas mémorisés ; les
// colonnes montrées le sont, dans config.json.
// Colonnes IADT, MOC, Clé, Spéciale, Faits techniques et Résultat, montrées ou cachées par un interrupteur
// chacune dans l'en-tête : colonne -> réglage de config.json (requirements_show_*).
// Exigence : NXV_EXIG_REQ_005.
const COLUMN_SETTINGS = {
    iadt: "requirements_show_iadt", moc: "requirements_show_moc", is_key: "requirements_show_key",
    is_special: "requirements_show_special", faits: "requirements_show_facts",
    result: "requirements_show_results"
};
const OPTIONAL_COLUMNS = Object.keys(COLUMN_SETTINGS);
const columnShown = k => (k !== "faits" || faitsUsed()) && (!(k in COLUMN_SETTINGS) || state.config?.[COLUMN_SETTINGS[k]] !== false);
// Réglages mémorisés par les versions précédentes de la page : effacés.
try {
    for (const key of ["nexus-v-req-hidden", "nexus-v-req-hidden-tomes", "nexus-v-req-shown-columns"]) localStorage.removeItem(key);
} catch { /* stockage indisponible */
}
export let reqExport = null;      // [[tome, numéro]] des exigences à exporter (filtre actif), null : toutes

// Colonnes du tableau des exigences : clé, titre, classe, filtre (valeurs ou recherche), info-bulle du titre ; le texte
// de chaque colonne est calculé par renderTomes (cells de chaque ligne). Les colonnes « narrow » (tome, IADT, MOC, clé,
// spéciale, résultat) ne prennent que la largeur de leur contenu. IADT, MOC, Clé, Spéciale, Faits techniques et
// Résultat (classes col-…) sont cachées sauf si leur interrupteur, dans l'en-tête, est mis ; leur filtre ne compte
// alors pas.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035.
const REQ_COLUMNS = [["tome", "Tome", "narrow", "values"], ["id", "Exigence", "", "search"], ["title", "Titre", "", "search"],
    ["iadt", "IADT", "col-iadt narrow", "values"], ["moc", "MOC", "col-moc moc-col narrow", "values"],
    ["delegation", "Délégation", "", "values"], ["validation", "Validation", "", "values"],
    ["is_key", "Clé", "col-is_key narrow", "values"], ["is_special", "Spéciale", "col-is_special narrow", "values"],
    ["faits", "Faits techniques", "col-faits", "values"],
    ["result", "Résultat", "col-result narrow", "values", "Résultat des tests ou des justificatifs"]]
    .map(([key, label, cls, filter, title]) => ({
        key, label, cls, filter, title, text: r => r.cells[key],
        values: key === "faits" ? r => r.cells.faits ? r.cells.faits.split(" ") : [] : undefined
    }));
const reqFilters = new TableFilters({
    table: "#tome-table", popup: "req-col-filter", columns: REQ_COLUMNS, counter: "#req-filter-count",
    nouns: ["exigence affichée", "exigences affichées"], render: () => renderTomes()
});

// Reprend les lignes d'une vérification dans la page Exigences. Pendant une saisie dans le tableau, seules les cellules
// du résultat changent : la saisie n'est pas perdue.
function showTestResults(rows) {
    setTestResults(new Map(rows.map(r => [resultKey(r), r])));
    if (!reqEdit && ftEntry === null) return renderTomes();
    for (const tr of document.querySelectorAll("#tome-table tr[data-req]")) {
        tr.querySelector(".col-result").innerHTML = resultTag(testResultOf({tome: tr.dataset.tome, id: tr.dataset.req}));
    }
}

// ==================================================================================================================
// PAGE EXIGENCES PAR TOME : tableau et filtres
// ==================================================================================================================
// Dessine la page Exigences : un tableau de toutes les exigences (tomes cochés, recherche de chaque colonne, état
// choisi), avec la ligne en cours de modification. L'en-tête (titres, filtre des tomes, champs de recherche) n'est
// refait que si les tomes changent : la saisie dans un champ de recherche n'est pas interrompue.
// Exigences : NXV_GEN_REQ_007, NXV_EXIG_REQ_001, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
function renderTomes() {
    const tomes = sortedNames(Object.keys(state.reqDb.tomes));
    // Pastille du menu : le nombre de fichiers d'exigences importés ; l'info-bulle donne les tomes et les exigences.
    // Exigences : NXV_GEN_REQ_007, NXV_GEN_REQ_020.
    const total = tomes.reduce((n, t) => n + state.reqDb.tomes[t].requirements.length, 0);
    $("#requirements-count").textContent = state.records.filter(r => r.slot === "requirements").length || "";
    document.querySelector('.nav-item[data-tab="requirements"]').title = "Exigences" + (tomes.length ? ` : ${plural(tomes.length, "tome")}, ${plural(total, "exigence")}` : "");
    // Toutes les exigences des releases choisies, tome par tome dans l'ordre des tomes.
    const all = tomes.flatMap(t => state.reqDb.tomes[t].requirements.filter(r => inSelection(r.releases)).map(r => ({...r, tome: t})));
    const fileName = id => state.records.find(r => r.id === id)?.name ?? "";
    const validationLabel = v => state.reqDb.validation_states?.[v] ?? v ?? "";
    // Faits techniques de chaque exigence (donnés par le serveur) : leurs numéros, dans l'ordre des numéros.
    const facts = shownFaits()?.faits ?? [];
    const factsOf = r => (shownFaits()?.by_requirement?.[r.id] ?? []).map(id => facts.find(f => f.id === id))
        .filter(Boolean).sort((a, b) => byName(a.number, b.number));
    // Une exigence à qualifier associée à un fait technique est hors scope (sa validation enregistrée ne change pas).
    const byFact = r => r.validation === "to_qualify" && factsOf(r).length > 0;
    const shownValidation = r => byFact(r) ? "out_of_scope" : r.validation;
    const shownLabel = r => validationLabel(shownValidation(r)) + (byFact(r) ? " (FT)" : "");
    // Exigence clé, exigence spéciale : « oui », ou rien.
    const yes = v => v ? "oui" : "";
    // Texte de chaque colonne, pour ses filtres et ses recherches.
    const columnText = {
        tome: r => r.tome, id: r => r.id, title: r => r.title, iadt: r => r.iadt, moc: r => r.moc,
        delegation: r => r.delegation, validation: shownLabel,
        is_key: r => yes(r.is_key), is_special: r => yes(r.is_special), faits: r => factsOf(r).map(f => f.number).join(" "),
        result: r => testResultOf(r).fiche_result ?? ""
    };
    for (const r of all) r.cells = Object.fromEntries(Object.entries(columnText).map(([k, text]) => [k, text(r) ?? ""]));
    const editing = r => reqEdit && reqEdit.id === r.id && reqEdit.tome === r.tome;
    // Les tomes dans leur ordre, même sans exigence montrée ; les autres valeurs par nom.
    const shown = reqFilters.apply(all, {keep: editing, order: {tome: tomes}, shown: columnShown});
    const filtering = reqFilters.filtering;
    for (const k of OPTIONAL_COLUMNS) {
        $("#tome-table").classList.toggle(`show-${k}`, columnShown(k));
        $(`[data-show-column="${k}"]`).checked = state.config?.[COLUMN_SETTINGS[k]] !== false;
    }
    $("#req-filters").hidden = !tomes.length;
    $("#tome-toolbar").hidden = false;
    // Une exigence ne s'ajoute à la main que dans un tome dont le fichier est importé : sans fichier, le bouton est
    // désactivé et dit pourquoi (NXV_GEN_REQ_051).
    const withFile = tomes.filter(t => state.reqDb.tomes[t].files?.length);
    $("#req-add").disabled = !withFile.length;
    $("#req-add").title = withFile.length ? "Ajouter une exigence à un des tomes importés"
        : "Importer d'abord un fichier d'exigences depuis la page Accueil";
    $("#req-export").disabled = !tomes.length;
    // L'export suit le filtre : les exigences montrées (non supprimées), ou toutes sans filtre.
    reqExport = filtering ? shown.filter(r => !r.deleted).map(r => [r.tome, r.id]) : null;
    $("#req-export").title = filtering ? `Les ${plural(reqExport.length, "exigence affichée", "exigences affichées")} par le filtre, non supprimées : une feuille par plateforme de délégation` : "Toutes les exigences non supprimées : une feuille par plateforme de délégation, dans l'ordre alphabétique";
    // Seule la sélection des releases est rappelée (le nombre d'exigences affichées est à côté de l'export).
    const raw = tomes.reduce((n, t) => n + state.reqDb.tomes[t].requirements.length, 0);
    $("#tome-hint").textContent = tomes.length ? selectionNote(all.length, raw, "exigence").replace(/^ — /, "") : "Aucun tome : importer un fichier d'Exigences depuis la page Accueil.";
    $("#tome-hint").hidden = !$("#tome-hint").textContent;
    if (!tomes.length) {
        $("#tome-table").innerHTML = "";
        return;
    }
    // Une ligne en cours de modification : IADT, MOC, délégation et validation choisis parmi les valeurs de la
    // configuration (et du serveur).
    const choices = (values, current, labels = {}) => values.map(v => `<option value="${escapeHtml(v)}" ${v === current ? "selected" : ""}>${escapeHtml(labels[v] ?? v)}</option>`).join("");
    const referenceCells = r => `
      <td class="col-iadt"><select data-field="iadt" aria-label="IADT">${choices(Object.keys(state.config.iadt ?? {}), r.iadt ?? "")}</select></td>
      <td class="col-moc moc-col"><select data-field="moc" aria-label="MOC">${choices(Object.keys(state.config.mocs ?? {}), r.moc ?? "")}</select></td>
      <td><select data-field="delegation" aria-label="Délégation">${choices(sortedNames(state.config.platforms ?? []), r.delegation ?? "")}</select></td>
      <td><select data-field="validation" aria-label="Validation" ${factsOf(r).length ? `disabled
        title="Exigence associée à un fait technique : retirer ses faits techniques pour changer sa validation"` : ""}>${choices(Object.keys(state.reqDb.validation_states ?? {}), r.validation ?? "to_qualify", state.reqDb.validation_states ?? {})}</select>${byFact(r) ? `<div class="hint">hors scope (FT)</div>` : ""}</td>
      <td class="col-is_key"><select data-field="is_key" aria-label="Clé">${choices(["", "oui"], yes(r.is_key))}</select></td>
      <td class="col-is_special"><select data-field="is_special" aria-label="Spéciale">${choices(["", "oui"], yes(r.is_special))}</select></td>`;
    // Ligne en cours de modification (ou d'ajout) : champs de saisie.
    // Nouvelle exigence : son tome est choisi (le premier tome montré par défaut) ; une exigence modifiée garde le sien.
    const editRow = r => `<tr class="req-manual" data-req="${escapeHtml(r.id ?? "")}" data-tome="${escapeHtml(r.tome ?? "")}">
      <td>${r.id ? escapeHtml(r.tome) : `<select data-field="tome" aria-label="Tome" title="L'exigence est rattachée au fichier importé de ce tome (NXV_GEN_REQ_052)">${withFile.map(t => `<option value="${escapeHtml(t)}" ${t === (withFile.find(x => !reqFilters.hidden.tome?.has(x)) ?? withFile[0]) ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}</select>`}</td>
      <td><input type="text" class="mono" data-field="id" value="${escapeHtml(r.id ?? "")}" placeholder="ID"></td>
      <td><input type="text" data-field="title" value="${escapeHtml(r.title ?? "")}" placeholder="Titre"></td>
${referenceCells(r)}
      <td class="col-faits ft-list">${factsOf(r).map(f => `<span class="ft-chip" title="${escapeHtml(f.description)}">${escapeHtml(f.number)}${severityLabel(f)}</span>`).join("")}</td>
      <td class="col-result">${resultTag(testResultOf(r))}</td>
      <td class="actions"><button class="small icon ok" data-req-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-req-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    const viewRow = r => {
        // Le fond suit la validation (hors scope orange, déjà qualifiée vert), le texte les changements à la main.
        const cls = [r.deleted ? "req-deleted" : r.manual ? "req-manual" : "", {
            out_of_scope: "req-scope",
            qualified: "req-qualified"
        }[shownValidation(r)] ?? ""].join(" ").trim();
        const title = r.deleted ? "supprimée à la main" : r.manual === "added" ? "ajoutée à la main" : r.manual ? "modifiée à la main" : "";
        const actions = r.deleted ? `<button class="small" data-req-restore title="Rétablir">Rétablir</button>` : reqConfirm === r.id ? `<button class="small icon ok" data-req-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
          <button class="small icon ko" data-req-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-req-edit title="Modifier">✎</button>
         <button class="small" data-req-delete title="Supprimer">✕</button>`;
        return `<tr class="${cls}" data-req="${escapeHtml(r.id)}" data-tome="${escapeHtml(r.tome)}" title="${title}"><td>${escapeHtml(r.tome)}</td><td class="id">${traceLink(r.id)}</td>
      <td class="wrap">${escapeHtml(r.title)}</td>
      <td class="col-iadt">${escapeHtml(r.iadt ?? "")}</td><td class="col-moc moc-col">${escapeHtml(r.moc ?? "")}</td><td>${escapeHtml(r.delegation ?? "")}</td>
      <td${byFact(r) ? ` title="À qualifier dans le fichier ; hors scope tant qu'un fait technique lui est associé"` : ""}>${escapeHtml(shownLabel(r))}</td>
      <td class="col-is_key">${yes(r.is_key)}</td><td class="col-is_special">${yes(r.is_special)}</td>
      <td class="col-faits ft-list">${factsOf(r).map(f => `<span class="ft-chip" title="${escapeHtml(f.description)}">${escapeHtml(f.number)}${severityLabel(f)}<button
        type="button" data-ft-remove="${escapeHtml(f.number)}" title="Retirer ce fait technique de l'exigence"
        aria-label="Retirer ${escapeHtml(f.number)}">✕</button></span>`).join("")}${ftEntry === r.id ? `<span class="ft-entry">${(() => {
            // Les faits techniques pas encore associés à l'exigence, sauf ceux supprimés à la main : le choix d'un
            // fait l'associe aussitôt.
            const free = facts.filter(f => !f.deleted && !factsOf(r).includes(f)).sort((a, b) => byName(a.number, b.number));
            return free.length ? `<select data-ft-input aria-label="Fait technique à associer"><option value="">Choisir un fait technique…</option>${free.map(f => `<option value="${escapeHtml(f.number)}">${escapeHtml(f.number)} (${FACT_SEVERITIES[f.severity] ?? ""})${f.description ? " — " + escapeHtml(f.description) : ""}</option>`).join("")}</select>` : `<span class="hint">${facts.length ? "tous les faits sont déjà associés" : "aucun fait : en créer dans la page Faits techniques"}</span>`;
        })()}<button class="small icon ko" data-ft-cancel title="Fermer" aria-label="Fermer">✕</button></span>` : `<button type="button" class="ft-add" data-ft-add title="Associer un fait technique" aria-label="Associer un fait technique">+</button>`}</td>
      <td class="col-result">${resultTag(testResultOf(r))}</td>
      <td class="actions">${actions}</td></tr>`;
    };
    // En-tête : titres (le filtre des tomes dans celui de la colonne Tome) et une ligne de champs de recherche ; refait
    // seulement quand la liste des tomes change.
    const $table = $("#tome-table");
    if ($table.dataset.tomes !== tomes.join("\n") || !$table.tHead) {
        $table.dataset.tomes = tomes.join("\n");
        // Colonnes à filtre (comme Excel) : un bouton à la place du champ de recherche ; la liste des valeurs, une pour
        // tout le tableau, s'ouvre sous le bouton.
        $table.innerHTML = `<thead><tr>${REQ_COLUMNS.map(c => `<th class="${c.cls}"${c.title ? ` title="${c.title}"` : ""}>${c.label}</th>`).join("")}<th></th></tr>
          ${reqFilters.headRow()}</thead><tbody></tbody>`;
    }
    // Boutons des filtres, « Effacer le filtre » et compteur.
    reqFilters.update();
    $table.tBodies[0].innerHTML = (reqEdit?.id === null ? editRow({}) : "") + shown.map(r => editing(r) ? editRow(r) : viewRow(r)).join("")
        + (shown.length || reqEdit?.id === null ? "" : `<tr><td colspan="${REQ_COLUMNS.length + 1}" class="empty">Aucune exigence ne correspond aux filtres.</td></tr>`);
}

// Interrupteurs IADT et MOC de l'en-tête : montrent ou cachent leur colonne.
// Exigences : NXV_GEN_REQ_010, NXV_EXIG_REQ_005.
for (const box of document.querySelectorAll("[data-show-column]")) box.addEventListener("change", () => {
    void savePageSettings({[COLUMN_SETTINGS[box.dataset.showColumn]]: box.checked}, $("#req-status"));
    renderTomes();
});

// Faits techniques d'une exigence, associés ou retirés un à un dans sa ligne ; ftEntry : l'exigence dont le champ
// « associer un fait » est ouvert.
let ftEntry = null;

// ==================================================================================================================
// EXIGENCES : MODIFICATIONS À LA MAIN : ajout, modification, suppression, faits liés
// ==================================================================================================================
// Exigence : NXV_FT_REQ_004.
async function linkFait(reqId, number, action) {
    const $reqStatus = $("#req-status");
    try {
        await store.linkFait({req_id: reqId, number, action});
        $reqStatus.textContent = "";
        if (action === "add") ftEntry = null;
        // Associer ou retirer un fait change l'état de l'exigence (hors scope) : tout est relu et revérifié.
        await refresh();
        if (action === "add") $(`#tome-table tr[data-req="${CSS.escape(reqId)}"] [data-ft-add]`)?.focus();
    } catch (e) {
        $reqStatus.textContent = (e.message || String(e));
    }
}

// Modifications à la main des exigences (un nouvel import du tome les remplace et les signale, sauf les exigences
// ajoutées à la main absentes du fichier, gardées ou supprimées au choix de l'utilisateur : NXV_GEN_REQ_046, 053).
let reqEdit = null;      // { tome, id } de la ligne en cours de modification ; id null : nouvelle exigence
let reqConfirm = null;   // ID dont la suppression attend une confirmation

// Envoie une modification à la main d'une exigence, puis recharge tout.
// Exigences : NXV_GEN_REQ_037, NXV_EXIG_REQ_011.
async function saveRequirementChange(tome, body) {
    const $reqStatus = $("#req-status");
    try {
        await store.editRequirement({tome, ...body});
        $reqStatus.textContent = "";
        reqEdit = null;
        reqConfirm = null;
        await refresh();
    } catch (e) {
        $reqStatus.textContent = (e.message || String(e));
    }
}

$("#req-add").addEventListener("click", () => {
    reqEdit = {tome: null, id: null};
    reqConfirm = null;
    $("#req-status").textContent = "";
    renderTomes();
    $("#tome-table [data-field=id]")?.focus();
});

$("#tome-table").addEventListener("click", e => {
    const row = e.target.closest("tr[data-req]");
    if (!row) return;
    const id = row.dataset.req, tome = row.dataset.tome;
    if (e.target.closest("[data-req-trace]")) return;   // traçabilité : gestionnaire commun (traceLink)
    if (e.target.matches("[data-ft-add]")) {
        ftEntry = id;
        $("#req-status").textContent = "";
        renderTomes();
        $(`#tome-table tr[data-req="${CSS.escape(id)}"] [data-ft-input]`)?.focus();
        return;
    }
    if (e.target.matches("[data-ft-cancel]")) {
        ftEntry = null;
        renderTomes();
        return;
    }
    if (e.target.matches("[data-ft-remove]")) {
        void linkFait(id, e.target.dataset.ftRemove, "remove");
        return;
    }
    if (e.target.matches("[data-req-edit]")) {
        reqEdit = {tome, id};
        reqConfirm = null;
        renderTomes();
        showEditedRow(`#tome-table tr[data-req="${CSS.escape(id)}"]`);
    } else if (e.target.matches("[data-req-cancel]")) {
        reqEdit = null;
        reqConfirm = null;
        $("#req-status").textContent = "";
        renderTomes();
    } else if (e.target.matches("[data-req-delete]")) {
        reqConfirm = id;
        renderTomes();
    } else if (e.target.matches("[data-req-delete-ok]")) void saveRequirementChange(tome, {
        action: "delete",
        id
    }); else if (e.target.matches("[data-req-restore]")) void saveRequirementChange(tome, {
        action: "restore",
        id
    }); else if (e.target.matches("[data-req-save]")) {
        const value = f => row.querySelector(`[data-field=${f}]`).value;
        void saveRequirementChange(reqEdit.id === null ? value("tome") : tome, {
            action: reqEdit.id === null ? "add" : "update", id: reqEdit.id, requirement: {
                id: value("id"),
                title: value("title"),
                iadt: value("iadt"),
                moc: value("moc"),
                delegation: value("delegation"),
                validation: value("validation"),
                is_key: value("is_key") === "oui",
                is_special: value("is_special") === "oui"
            }
        });
    }
});

// Entrée enregistre, Échap annule, dans la ligne en cours de modification.
// Un fait choisi dans la liste « associer un fait » est associé aussitôt.
$("#tome-table").addEventListener("change", e => {
    if (!e.target.matches("[data-ft-input]") || !e.target.value) return;   // (filtre des tomes : plus haut)
    void linkFait(e.target.closest("tr[data-req]").dataset.req, e.target.value, "add");
});
$("#tome-table").addEventListener("keydown", e => {
    // Liste « associer un fait » : Échap la ferme.
    if (e.target.matches("[data-ft-input]")) {
        if (e.key === "Escape") e.target.closest("td").querySelector("[data-ft-cancel]").click();
        return;
    }
    if (!e.target.matches("input[data-field]")) return;
    if (e.key === "Enter") e.target.closest("tr").querySelector("[data-req-save]").click();
    if (e.key === "Escape") e.target.closest("tr").querySelector("[data-req-cancel]").click();
});

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("exigences", renderTomes);
on("results", showTestResults);
