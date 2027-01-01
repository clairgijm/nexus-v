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
import {$, escapeHtml, frDateTime, plural} from "./etat.js";
import {store} from "./serveur.js";
import {TableFilters} from "./tableaux.js";
/** @typedef {import("./serveur.js").JournalAnswer} JournalAnswer */
/** @typedef {import("./serveur.js").JournalEntry} JournalEntry */

// Journal des actions : lu sur le serveur à l'ouverture de la page (et par Actualiser), puis filtré ici.
/** @type {JournalEntry[]} */
let journalEntries = [];
let journalTruncated = false;   // le serveur n'a donné que les entrées les plus récentes

// Filtres du tableau : valeurs sous Journal, Niveau et Catégorie, recherche sous Date et Action.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const journalFilters = new TableFilters({
    table: "#journal-table", popup: "journal-col-filter", counter: null, clear: "#journal-filter-clear",
    nouns: ["entrée", "entrées"], render: () => renderJournal(),
    columns: [
        {key: "journal", label: "Journal", filter: "values", text: x => x.journal},
        {key: "date", label: "Date", filter: "search", text: x => frDateTime(x.date)},
        {key: "level", label: "Niveau", filter: "values", text: x => x.level},
        {key: "category", label: "Catégorie", filter: "values", text: x => x.category},
        {key: "message", label: "Action", filter: "search", text: x => x.message}
    ]
});

// ==================================================================================================================
// PAGE JOURNAL : entrées filtrées
// ==================================================================================================================
export async function loadJournal() {
    try {
        /** @type {JournalAnswer} */
        const data = await store.getJournal();
        journalEntries = data.entries;
        $("#journal-path").textContent = data.files.join(" ; ");
        journalTruncated = data.truncated;
        renderJournal();
    } catch (e) {
        $("#journal-table").innerHTML = `<tbody><tr><td class="cfg-status ko">Journal indisponible : ${escapeHtml(e.message || String(e))}</td></tr></tbody>`;
    }
}

// Exigences : NXV_GEN_REQ_017, NXV_JOURNAL_REQ_003.
function renderJournal() {
    const shown = journalFilters.apply(journalEntries, {order: {level: ["INFO", "REFUS", "ERREUR"]}});
    $("#journal-count").textContent = `${plural(shown.length, "entrée")}${shown.length < journalEntries.length ? ` sur ${journalEntries.length}` : ""}${journalTruncated ? " (les plus récentes)" : ""}`;
    journalFilters.draw(shown.map(x => `<tr><td class="cat">${escapeHtml(x.journal)}</td><td class="when">${escapeHtml(frDateTime(x.date))}</td><td><span class="lvl ${escapeHtml(x.level)}">${escapeHtml(x.level)}</span></td>
         <td class="cat">${escapeHtml(x.category)}</td><td class="jmsg">${escapeHtml(x.message)}</td></tr>`).join("")
        || `<tr><td colspan="5" class="empty">${journalEntries.length ? "Aucune entrée ne correspond aux filtres." : "Le journal est vide."}</td></tr>`);
}

$("#journal-refresh").addEventListener("click", loadJournal);
