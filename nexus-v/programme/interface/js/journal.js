/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Journal.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, escapeHtml, fold, frDateTime, plural} from "./etat.js";
import {store} from "./serveur.js";
/** @typedef {import("./serveur.js").JournalAnswer} JournalAnswer */
/** @typedef {import("./serveur.js").JournalEntry} JournalEntry */

// Journal des actions : lu sur le serveur à l'ouverture de la page (et par Actualiser), puis filtré ici.
/** @type {JournalEntry[]} */
let journalEntries = [];

// ==================================================================================================================
// PAGE JOURNAL : entrées filtrées
// ==================================================================================================================
export async function loadJournal() {
    try {
        /** @type {JournalAnswer} */
        const data = await store.getJournal();
        journalEntries = data.entries;
        $("#journal-path").textContent = data.files.join(" ; ");
        const names = [...new Set(journalEntries.map(x => x.journal))].sort(byName);
        const name = $("#journal-name").value;
        $("#journal-name").innerHTML = `<option value="">Tous les journaux</option>` + names.map(n => `<option ${n === name ? "selected" : ""}>${escapeHtml(n)}</option>`).join("");
        const categories = [...new Set(journalEntries.map(x => x.category))].sort(byName);
        const chosen = $("#journal-category").value;
        $("#journal-category").innerHTML = `<option value="">Toutes les catégories</option>` + categories.map(c => `<option ${c === chosen ? "selected" : ""}>${escapeHtml(c)}</option>`).join("");
        renderJournal(data.truncated);
    } catch (e) {
        $("#journal-table").innerHTML = `<tbody><tr><td class="cfg-status ko">Journal indisponible : ${escapeHtml(e.message || String(e))}</td></tr></tbody>`;
    }
}

// Exigences : NXV_GEN_REQ_017, NXV_JOURNAL_REQ_003.
function renderJournal(truncated = false) {
    const words = fold($("#journal-search").value).split(" ").filter(Boolean);
    const name = $("#journal-name").value, category = $("#journal-category").value, level = $("#journal-level").value;
    const shown = journalEntries.filter(x => (!name || x.journal === name) && (!category || x.category === category) && (!level || x.level === level) && words.every(w => fold(`${x.journal} ${frDateTime(x.date)} ${x.category} ${x.message}`).includes(w)));
    $("#journal-count").textContent = `${plural(shown.length, "entrée")}${shown.length < journalEntries.length ? ` sur ${journalEntries.length}` : ""}${truncated ? " (les plus récentes)" : ""}`;
    $("#journal-table").innerHTML = shown.length ? `<thead><tr><th>Journal</th><th>Date</th><th>Niveau</th><th>Catégorie</th><th>Action</th></tr></thead><tbody>${shown.map(x => `<tr><td class="cat">${escapeHtml(x.journal)}</td><td class="when">${escapeHtml(frDateTime(x.date))}</td><td><span class="lvl ${escapeHtml(x.level)}">${escapeHtml(x.level)}</span></td>
         <td class="cat">${escapeHtml(x.category)}</td><td class="jmsg">${escapeHtml(x.message)}</td></tr>`).join("")}</tbody>` : `<tbody><tr><td class="hint">${journalEntries.length ? "Aucune entrée ne correspond au filtre." : "Le journal est vide."}</td></tr></tbody>`;
}

$("#journal-search").addEventListener("input", () => renderJournal());
$("#journal-name").addEventListener("change", () => renderJournal());
$("#journal-category").addEventListener("change", () => renderJournal());
$("#journal-level").addEventListener("change", () => renderJournal());
$("#journal-refresh").addEventListener("click", loadJournal);
