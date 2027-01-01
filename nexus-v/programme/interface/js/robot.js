/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Robot : fiches Robot.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, escapeHtml, fold, inSelection, plural, registerPage, selectionNote, state,
    traceLink} from "./etat.js";
import {TableFilters} from "./tableaux.js";

// Page Robot : un test (une fiche Robot) à la fois, choisi dans la liste de gauche, le dernier ouvert étant mémorisé.
const ROBOT_TAB_KEY = "nexus-v-robot-tab";
let robotTab = (() => {
    try {
        return localStorage.getItem(ROBOT_TAB_KEY);
    } catch {
        return null;
    }
})();

// Tableau du test choisi : une recherche sous chaque colonne (exigence, titre, test cases).
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const robotFilters = new TableFilters({
    table: "#robot-table", popup: "robot-col-filter", counter: "#robot-filter-count", clear: "#robot-filter-clear",
    nouns: ["ligne affichée", "lignes affichées"], render: () => renderRobot(),
    columns: [["id", "Exigence"], ["title", "Titre (base des exigences)"], ["cases", "Test cases qui la citent"]]
        .map(([key, label]) => ({key, label, filter: "search", text: l => l[key]}))
});

// Dessine la page Robot : la liste des tests (pastille rouge : la fiche a des anomalies), puis le test choisi, ses
// exigences avec les test cases qui citent chacune, et les anomalies du fichier.
// Exigences : NXV_ROBOT_REQ_002, NXV_ROBOT_REQ_003, NXV_ROBOT_REQ_004.
function renderRobot() {
    const docs = state.robot.filter(d => inSelection(d.releases)).sort((a, b) => byName(a.test || a.name, b.test || b.name));
    $("#robot-count").textContent = docs.length || "";
    document.querySelector('.nav-item[data-tab="robot"]').title = "Robot" + (docs.length ? ` : ${plural(docs.length, "fiche")}` : "");
    const byId = new Map(state.requirements.map(r => [r.id, r]));
    if (!docs.some(d => d.name === robotTab)) robotTab = docs[0]?.name ?? null;
    const wanted = fold($("#robot-list-search").value).split(" ").filter(Boolean);
    $("#robot-tabs").innerHTML = docs.filter(d => d.name === robotTab || wanted.every(w => fold(`${d.test} ${d.name}`).includes(w))).map(d => {
        const title = `${d.test} : ${d.name}, ${d.cases || "aucun test case"}, ${plural(d.rows.length, "exigence")}` + (d.issues.length ? `, ${plural(d.issues.length, "anomalie")}` : "");
        return `<button class="fe-item ${d.name === robotTab ? "active" : ""}" role="tab" aria-selected="${d.name === robotTab}"
       data-robot-tab="${escapeHtml(d.name)}" title="${escapeHtml(title)}"><span class="fe-dot ${d.issues.length ? "failed" : "passed"}"></span><span
       class="label">${escapeHtml(d.test || d.name)}</span><span class="n">${d.rows.length}</span></button>`;
    }).join("") || `<span class="hint" style="padding: 6px 10px">aucune fiche Robot</span>`;
    const doc = docs.find(d => d.name === robotTab);
    if (!doc) {
        $("#robot-filters").hidden = true;
        $("#robot-hint").textContent = "Aucune fiche Robot : en importer depuis la page Accueil (après les Exigences).";
        $("#robot-table").innerHTML = "";
        $("#robot-issues").innerHTML = "";
        return;
    }
    const lines = doc.rows.map(l => ({id: l.requirements[0], title: byId.get(l.requirements[0])?.title ?? "", cases: l.test_cases}));
    const shown = robotFilters.apply(lines);
    $("#robot-filters").hidden = !robotFilters.filtering;
    $("#robot-hint").textContent = `${doc.test} — ${doc.name} — ${doc.platform || "plateforme inconnue"} — ${doc.cases || "aucun test case"}, ${plural(doc.rows.length, "exigence")}.` + selectionNote(docs.length, state.robot.length, "fiche");
    robotFilters.draw(shown.map(l => `<tr><td class="id">${traceLink(l.id, l.title, byId.has(l.id))}</td>
        <td class="wrap">${escapeHtml(l.title)}</td><td class="wrap">${escapeHtml(l.cases)}</td></tr>`).join("")
        || `<tr><td colspan="3" class="empty">${lines.length ? "Aucune ligne ne correspond aux filtres." : "Aucune exigence enregistrée pour cette fiche Robot."}</td></tr>`);
    $("#robot-issues").innerHTML = doc.issues.length ? `<h3>Anomalies de cette fiche Robot (${doc.issues.length})</h3>` + doc.issues.map(e => `<div class="doc">${escapeHtml(e)}</div>`).join("") : "";
}

$("#robot-list-search").addEventListener("input", () => renderRobot());
$("#robot-tabs").addEventListener("click", e => {
    const tab = e.target.closest("[data-robot-tab]");
    if (!tab) return;
    robotTab = tab.dataset.robotTab;
    try {
        localStorage.setItem(ROBOT_TAB_KEY, robotTab);
    } catch { /* stockage indisponible */
    }
    renderRobot();
});

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("robot", renderRobot);
