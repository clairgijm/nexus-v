/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Gestion des fichiers : liste par type, suppression.
// Exigence : NXV_CONC_REQ_047.
import {$, ATTACHED, escapeHtml, inSelection, MULTI_SLOTS, plural, registerPage, SLOT_NAMES, state} from "./etat.js";
import {store} from "./serveur.js";
import {loadFiles, openReport, refresh, showMessage, SLOT_STEP, stepIcon} from "./chargement.js";
import {TableFilters} from "./tableaux.js";

// Page de gestion des fichiers : un onglet par type de fichier, le dernier ouvert étant mémorisé.
const FILES_TAB_KEY = "nexus-v-files-tab";
let filesSelected = new Set(), filesShown = [], filesConfirm = false;
let filesTab = (() => {
    try {
        return localStorage.getItem(FILES_TAB_KEY);
    } catch {
        return null;
    }
})();
if (!(filesTab in SLOT_NAMES)) filesTab = "requirements";

// ==================================================================================================================
// PAGE FICHIERS : liste par type, sélection, suppression
// ==================================================================================================================
// Dessine la page Gestion des fichiers pour le type de fichier en cours.
// Exigences : NXV_IMPORT_REQ_052, NXV_IMPORT_REQ_055.
// États d'un fichier comparé à son fichier d'origine (file_database.SOURCE_STATES), et pastille du menu de chaque type
// de fichier (les plans sont avec les exigences, les justificatifs avec les résultats).
// Exigences : NXV_IMPORT_REQ_072, NXV_IMPORT_REQ_073, NXV_IMPORT_REQ_075.
const SOURCE_LABELS = {
    ok: "à jour", modified: "modifié depuis son import", missing: "introuvable", nopath: "sans chemin"
};
const BADGE_SLOTS = {"requirements-count": ["requirements", "plan"], "stdhl-count": ["stdhl"], "robot-count": ["robot"],
    "fiches-count": ["xml", "justif"], "faits-count": ["ft"]};

// Pastilles du menu en orange (un fichier modifié depuis son import) ou en rouge (un fichier introuvable), avec les
// nombres dans l'infobulle ; bandeau de l'accueil qui compte les fichiers à mettre à jour.
// Exigences : NXV_IMPORT_REQ_073, NXV_IMPORT_REQ_081, NXV_GEN_REQ_018.
function renderSources() {
    const records = state.records ?? [];
    const count = (list, s) => list.filter(r => r.source_state === s).length;
    for (const [id, slots] of Object.entries(BADGE_SLOTS)) {
        const badge = $(`#${id}`);
        const mine = records.filter(r => slots.includes(r.slot));
        const modified = count(mine, "modified"), missing = count(mine, "missing");
        badge.classList.toggle("missing", missing > 0);
        badge.classList.toggle("modified", modified > 0 && !missing);
        const parts = [modified && plural(modified, "modifié depuis son import", "modifiés depuis leur import"),
            missing && plural(missing, "introuvable", "introuvables")].filter(Boolean);
        badge.title = parts.length ? `${plural(mine.length, "fichier")}, dont ${parts.join(" et ")}` : "";
    }
    const modified = count(records, "modified"), missing = count(records, "missing");
    const banner = $("#sources-banner");
    banner.hidden = !modified && !missing;
    banner.classList.toggle("missing", missing > 0);
    $("#sources-text").textContent = [
        modified && `${plural(modified, "fichier modifié", "fichiers modifiés")} depuis leur import`,
        missing && plural(missing, "fichier introuvable", "fichiers introuvables")].filter(Boolean).join(", ");
}

// Réimporte des fichiers depuis le chemin de leur fichier d'origine, type par type, par le même import qu'un choix dans
// la fenêtre de choix des fichiers (vérification et décisions comprises).
// Exigences : NXV_IMPORT_REQ_081, NXV_IMPORT_REQ_075.
async function reimport(records) {
    const slots = [...new Set(records.map(r => r.slot))];
    for (const slot of slots) {
        const files = await Promise.all(records.filter(r => r.slot === slot)
            .map(r => sourceFile(r.name, r.source_path)));
        await loadFiles(slot, files);
    }
}

// Introuvable : le chercher par la fenêtre de choix des fichiers et le réimporter, oublier son chemin, ou supprimer ses
// données de la base (après confirmation).
// Exigences : NXV_IMPORT_REQ_081, NXV_IMPORT_REQ_075.
async function settleMissing(action, id) {
    const record = state.records.find(r => r.id === id);
    if (!record) return;
    if (action === "find") {
        const files = await pickFiles(record.slot, false);
        if (files.length) await loadFiles(record.slot, files);
    } else if (action === "forget") {
        await store.forgetSource(id);
        await refresh();
    } else if (action === "delete") {
        await deleteFile(id);
    }
}

// Fenêtre de mise à jour : les fichiers modifiés, cochés par défaut, à réimporter depuis leur chemin ; pour chaque
// fichier introuvable, ses trois décisions.
// Exigence : NXV_IMPORT_REQ_081.
function openSourcesDialog() {
    const dialog = $("#sources-dialog");
    const row = (r, tail) => `<div class="source-row">${tail}<div><strong>${escapeHtml(r.name)}</strong>
        <div class="hint">${escapeHtml(SLOT_NAMES[r.slot] ?? r.slot)} — ${escapeHtml(r.source_path)}</div></div></div>`;
    const draw = () => {
        const modified = state.records.filter(r => r.source_state === "modified");
        const missing = state.records.filter(r => r.source_state === "missing");
        if (!modified.length && !missing.length) {
            dialog.close();
            return false;
        }
        $("#sources-body").innerHTML = (modified.length ? `<h3>Modifiés depuis leur import</h3>` + modified.map(r =>
                row(r, `<input type="checkbox" data-source-pick="${r.id}" checked
                               aria-label="Réimporter ${escapeHtml(r.name)}">`)).join("") : "")
            + (missing.length ? `<h3>Introuvables</h3>` + missing.map(r => row(r, "")
                + `<div class="toolbar"><button class="small" data-missing="find" data-id="${r.id}">Chercher…</button>
                   <button class="small" data-missing="forget" data-id="${r.id}">Oublier le chemin</button>
                   <button class="small danger" data-missing="delete" data-id="${r.id}">Supprimer de la base</button>
                   </div>`).join("") : "");
        $("#sources-reimport").hidden = !modified.length;
        return true;
    };
    $("#sources-body").onclick = async e => {
        const button = e.target.closest("[data-missing]");
        if (!button) return;
        try {
            if (button.dataset.missing !== "forget") dialog.close();
            await settleMissing(button.dataset.missing, Number(button.dataset.id));
            if (dialog.open) draw();
        } catch (err) {
            showMessage(err.message || String(err));
        }
    };
    $("#sources-reimport").onclick = async () => {
        const ids = new Set([...document.querySelectorAll("[data-source-pick]:checked")]
            .map(c => Number(c.dataset.sourcePick)));
        if (!ids.size) return;
        dialog.close();
        try {
            await reimport(state.records.filter(r => ids.has(r.id)));
        } catch (err) {
            showMessage(err.message || String(err));
        }
    };
    $("#sources-close").onclick = () => dialog.close();
    if (draw() && !dialog.open) dialog.showModal();
}

$("#sources-update").addEventListener("click", openSourcesDialog);

// Contrôle des fichiers d'origine à la demande (page Fichiers).
// Exigences : NXV_IMPORT_REQ_072, NXV_IMPORT_REQ_075.
$("#files-check").addEventListener("click", async () => {
    $("#files-check-status").textContent = "Contrôle…";
    try {
        await store.checkSources();
        await refresh();
        const records = state.records;
        const n = s => records.filter(r => r.source_state === s).length;
        $("#files-check-status").textContent = "Contrôle fait : "
            + `${plural(n("modified"), "fichier modifié", "fichiers modifiés")}, `
            + `${plural(n("missing"), "fichier introuvable", "fichiers introuvables")}.`;
    } catch (err) {
        $("#files-check-status").textContent = "";
        showMessage(err.message || String(err));
    }
});

// Filtres du tableau des fichiers de l'onglet : valeurs sous Tome, Format et État, recherche sous N° et Fichier ; ses
// colonnes sont données à chaque dessin (Format selon l'onglet), ils sont retirés au changement d'onglet.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const filesFilters = new TableFilters({
    table: "#files-table", popup: "files-col-filter", counter: "#files-filter-count", columns: [],
    nouns: ["fichier affiché", "fichiers affichés"], render: () => renderFiles()
});

// Exigence : NXV_IMPORT_REQ_075.
function renderFiles() {
    $("#files-tabs").innerHTML = Object.entries(SLOT_NAMES).map(([slot, name]) => `<button class="subtab ${slot === filesTab ? "active" : ""}" role="tab" aria-selected="${slot === filesTab}" data-files-tab="${slot}">` + `${escapeHtml(name)}<span class="n">(${state.records.filter(r => r.slot === slot).length})</span></button>`).join("");
    const all = state.records.filter(r => r.slot === filesTab);
    // Les plans, STDHL et fiches s'appliquent à des releases : seuls ceux de la sélection sont montrés.
    const records = all.filter(r => !ATTACHED.has(r.slot) || inSelection(r.releases)).sort((a, b) => b.id - a.id);
    // Colonne Format (Test cases pour les fiches Robot) des seuls STDHL, fiches Robot et fichiers de résultats.
    const format = {stdhl: "Format", xml: "Format", robot: "Test cases"}[filesTab];
    const tomeOf = r => r.tome ?? (["stdhl", "robot", "xml"].includes(filesTab) ? "tous" : "");
    filesFilters.columns = [
        {key: "select", label: "", filter: ""}, {key: "id", label: "N°", filter: "search", text: r => String(r.id)},
        {key: "name", label: "Fichier", filter: "search", text: r => `${r.name} ${r.stored_name}`},
        {key: "tome", label: "Tome", filter: "values", text: tomeOf},
        ...format ? [{key: "format", label: format, filter: "values", text: r => r.format ?? ""}] : [],
        {key: "state", label: "État", filter: "values", text: r => SOURCE_LABELS[r.source_state] ?? ""},
        {key: "report", label: "Rapport", filter: ""}
    ];
    const shown = filesFilters.apply(records);
    filesShown = shown.map(r => r.id);
    filesSelected = new Set(filesShown.filter(id => filesSelected.has(id)));   // seulement ce qui est montré
    const head = `<th><input type="checkbox" id="files-all" aria-label="Tout sélectionner"></th>`
        + filesFilters.columns.slice(1).map(c => `<th>${escapeHtml(c.label)}</th>`).join("");
    filesFilters.draw(shown.map(r => `<tr>
        <td><input type="checkbox" data-file-select="${r.id}" ${filesSelected.has(r.id) ? "checked" : ""}
                   aria-label="Sélectionner ${escapeHtml(r.name)}"></td>
        <td>${r.id}</td>
        <td>${escapeHtml(r.name)}<div class="hint">${escapeHtml(r.stored_name)}</div></td>
        <td>${escapeHtml(tomeOf(r))}</td>
        ${format ? `<td>${escapeHtml(r.format ?? "")}</td>` : ""}
        <td><span class="source-state ${r.source_state}"
                  title="${escapeHtml(r.source_path || "chemin du fichier d'origine inconnu")}">${
                      SOURCE_LABELS[r.source_state] ?? ""}</span>
            ${r.source_state === "modified" ? `<button class="small" data-reimport="${r.id}">Réimporter</button>` : ""}
            ${r.source_state === "missing" ? `
              <button class="small" data-missing="find" data-id="${r.id}">Chercher…</button>
              <button class="small" data-missing="forget" data-id="${r.id}">Oublier le chemin</button>` : ""}</td>
        <td>${r.report ? `<button class="small" data-report="${r.id}">Ouvrir</button>` : "—"}</td>
        <td class="actions"><button class="small" data-delete="${r.id}">Supprimer</button></td></tr>`).join("")
        || `<tr><td colspan="${filesFilters.columns.length + 1}" class="empty">${records.length ? "Aucun fichier ne correspond aux filtres." : "Aucun fichier de ce type importé."}</td></tr>`,
    {head, actions: true, key: filesTab});
    drawFilesSelection();
}

// Ce qui vient d'un groupe de fichiers (Set de numéros) et part avec eux, hors exigences : « 3 justificatifs, 2 faits
// techniques », ou "".
// Exigence : NXV_IMPORT_REQ_053.
function ownedData(group) {
    const own = list => (list ?? []).filter(x => group.has(x.file_id)).length;
    const justifs = own(state.justifsDb?.justifs), facts = own(state.faitsDb?.faits);
    return [justifs && plural(justifs, "justificatif"), facts && plural(facts, "fait technique", "faits techniques")].filter(Boolean).join(", ");
}

// Sélection de fichiers à supprimer en une fois : nombre choisi, exigences qui partent avec eux, confirmation.
// Exigence : NXV_IMPORT_REQ_055.
function drawFilesSelection() {
    const n = filesSelected.size;
    if (!n) filesConfirm = false;
    // Avec les fichiers de leur groupe (fichiers d'exigences d'un même tome), supprimés ensemble.
    const grouped = new Set([...filesSelected].flatMap(fileGroup));
    const extra = grouped.size - n;
    $("#files-toolbar").hidden = !n;
    const all = $("#files-all");
    all.checked = n > 0 && n === filesShown.length;
    all.indeterminate = n > 0 && n < filesShown.length;
    const linked = Object.values(state.reqDb?.tomes ?? {})
        .flatMap(t => t.requirements).filter(r => grouped.has(r.file_id)).length;
    const files = plural(n, "fichier sélectionné", "fichiers sélectionnés");
    const owned = ownedData(grouped);
    const more = extra ? `, avec ${plural(extra, "autre fichier")} du même tome (ancien complément)` : "";
    $("#files-selection").textContent = filesConfirm ? `Supprimer ${plural(grouped.size, "fichier")}${linked ? ` et ${plural(linked, "exigence")} de la base` : ""}${owned ? `, avec ${owned} (même modifiés à la main)` : ""} ?` : files + more + (linked ? ` (${plural(linked, "exigence liée", "exigences liées")})` : "");
    // La confirmation nomme tous les fichiers supprimés (NXV_IMPORT_REQ_053).
    $("#files-names").hidden = !filesConfirm;
    $("#files-names").innerHTML = state.records.filter(r => grouped.has(r.id)).map(r => `<li>${escapeHtml(r.stored_name)}</li>`).join("");
    $("#files-delete").hidden = filesConfirm;
    $("#files-delete-ok").hidden = $("#files-delete-cancel").hidden = !filesConfirm;
}

$("#files-delete").addEventListener("click", () => {
    filesConfirm = true;
    drawFilesSelection();
});
$("#files-delete-cancel").addEventListener("click", () => {
    filesConfirm = false;
    drawFilesSelection();
});
$("#files-delete-ok").addEventListener("click", async () => {
    try {
        await store.removeMany([...filesSelected]);
        filesSelected = new Set();
        filesConfirm = false;
        await refresh();
    } catch (e) {
        showMessage("Suppression impossible : " + (e.message || e));
    }
});
$("#files-table").addEventListener("change", e => {
    if (e.target.id === "files-all") {
        filesSelected = new Set(e.target.checked ? filesShown : []);
        for (const box of document.querySelectorAll("[data-file-select]")) box.checked = e.target.checked;
    } else if (e.target.dataset.fileSelect) {
        const id = Number(e.target.dataset.fileSelect);
        if (e.target.checked) filesSelected.add(id); else filesSelected.delete(id);
    } else return;
    filesConfirm = false;
    drawFilesSelection();
});

$("#files-tabs").addEventListener("click", e => {
    const tab = e.target.closest("[data-files-tab]");
    if (!tab) return;
    filesTab = tab.dataset.filesTab;
    filesSelected = new Set();
    filesFilters.clear();
    try {
        localStorage.setItem(FILES_TAB_KEY, filesTab);
    } catch { /* stockage indisponible */
    }
    renderFiles();
});

// ==================================================================================================================
// SUPPRESSION D'UN FICHIER : et dépôt d'un fichier sur une boîte
// ==================================================================================================================
// Supprime un fichier après confirmation, en nommant les exigences qui partent avec lui.
// Fichiers supprimés ensemble (comme le fait le serveur) : un fichier d'exigences part avec les autres fichiers
// d'exigences de son tome (une base qui a connu le mode complément, supprimé dans la 1.8.0, peut en garder
// plusieurs : NXV_IMPORT_REQ_053).
// Exigence : NXV_IMPORT_REQ_053.
function fileGroup(id) {
    const record = state.records.find(r => r.id === id);
    if (!record || record.slot !== "requirements" || !record.tome) return [id];
    return state.records.filter(r => r.slot === "requirements" && (r.tome ?? "").toLowerCase() === record.tome.toLowerCase())
        .map(r => r.id);
}

// Exigences : NXV_IMPORT_REQ_053.
async function deleteFile(id) {
    const record = state.records.find(r => r.id === id);
    const group = new Set(fileGroup(id));
    const others = state.records.filter(r => group.has(r.id) && r.id !== id);
    // Exigences importées de ces fichiers, par tome : elles sont supprimées avec eux.
    const linked = Object.entries(state.reqDb?.tomes ?? {})
        .map(([tome, t]) => [tome, t.requirements.filter(r => group.has(r.file_id)).length]).filter(([, n]) => n);
    const total = linked.reduce((sum, [, n]) => sum + n, 0);
    const with_ = others.length ? `\n\nLes autres fichiers du tome « ${record.tome} » (anciens compléments) sont supprimés avec lui :\n` + others.map(r => `  • ${r.stored_name}`).join("\n") : "";
    const question = total ? `« ${record.stored_name} » est relié à la base des exigences :\n` + linked.map(([tome, n]) => `  • tome « ${tome} » : ${plural(n, "exigence")}`).join("\n") + with_ + `\n\nSupprimer ${others.length ? "ces fichiers" : "le fichier"} ET ${total > 1 ? `ces ${total} exigences` : "cette exigence"} de la base ?` : `Supprimer « ${record.stored_name} » ?${with_}` + (ownedData(group) ? `\n\nCe qui en vient est supprimé avec lui, même modifié à la main : ${ownedData(group)}. Ce qu'un autre fichier importé donne aussi est gardé.` : "");
    if (!confirm(question)) return;
    await store.remove(id);
    await refresh();
}

// Fichiers choisis dans la fenêtre de choix des fichiers du système, ouverte par le serveur : chacun devient un File
// qui garde son chemin (sourcePath), envoyé à l'import. [] si l'utilisateur annule.
// Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_071.
async function pickFiles(slot, multiple = MULTI_SLOTS.has(slot)) {
    const {files} = await store.chooseFiles(slot, multiple);
    return Promise.all(files.map(f => sourceFile(f.name, f.path)));
}

// Le fichier d'un chemin (choisi, ou d'origine d'un fichier importé), lu par le serveur, avec son chemin.
// Exigences : NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_080.
async function sourceFile(name, path) {
    const file = new File([await store.sourceBytes(path)], name);
    file.sourcePath = path;
    return file;
}

// Un clic sur une boîte ouvre la fenêtre de choix des fichiers du système, sauf sur ses règles et sa liste de rapports.
// Le glisser-déposer n'est pas proposé : il ne donne pas le chemin du fichier.
// Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_071.
for (const card of document.querySelectorAll(".drop")) {
    const slot = card.dataset.slot;
    // L'icône de l'étape, sous le type de fichier, et la place de la liste de ses rapports.
    card.querySelector(".step").insertAdjacentHTML("beforeend", stepIcon(SLOT_STEP[slot]));
    card.querySelector(".name").insertAdjacentHTML("afterend", '<span class="reports"></span>');
    card.addEventListener("click", async e => {
        if (e.target.closest("[data-open], .reports")) return;
        try {
            const files = await pickFiles(slot);
            if (files.length) await loadFiles(slot, files);
        } catch (err) {
            showMessage(err.message || String(err));
        }
    });
}

$("#files-table").addEventListener("click", e => {
    if (e.target.dataset.delete) deleteFile(Number(e.target.dataset.delete)).catch(err => showMessage(err.message));
    if (e.target.dataset.report) openReport(e.target.dataset.report);
    // Exigence : NXV_IMPORT_REQ_075.
    if (e.target.dataset.reimport) {
        reimport(state.records.filter(r => r.id === Number(e.target.dataset.reimport)))
            .catch(err => showMessage(err.message));
    }
    if (e.target.dataset.missing) {
        settleMissing(e.target.dataset.missing, Number(e.target.dataset.id)).catch(err => showMessage(err.message));
    }
});

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("fichiers", () => {
    renderFiles();
    renderSources();
});
