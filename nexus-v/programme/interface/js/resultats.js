/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Résultats : fiches d'essai et résultats modifiés.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, escapeHtml, fold, inSelection, plural, registerPage, selectionNote, state,
    traceLink} from "./etat.js";
import {store} from "./serveur.js";
import {refresh, showMessage} from "./chargement.js";
import {TableFilters} from "./tableaux.js";

const FICHES_TAB_KEY = "nexus-v-fiches-tab";
let fichesTab = (() => {
    try {
        return localStorage.getItem(FICHES_TAB_KEY);
    } catch {
        return null;
    }
})();

// Résultat affiché d'un test ou d'un test case : le serveur donne PASSED, FAILED, NOT_RUN ou PARTIAL (test cases
// PASSED et NOT RUN).
const label = r => r === "PARTIAL" ? "PARTIALLY PASSED" : (r || "NOT_RUN").replace("_", " ");

// Tableau du test choisi : recherche sous Test case et Exigences, filtre par valeurs sous Résultat.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const fichesFilters = new TableFilters({
    table: "#fiches-table", popup: "fiches-col-filter", counter: "#fiches-filter-count", clear: "#fiches-filter-clear",
    nouns: ["test case affiché", "test cases affichés"], render: () => renderFiches(),
    columns: [
        {key: "case", label: "Test case", filter: "search", text: ({c}) => c.test_case},
        {key: "result", label: "Résultat", filter: "values", text: ({c}) => label(c.result)},
        {key: "requirements", label: "Exigences", filter: "search", text: ({c}) => c.requirements.join(" ")}
    ]
});

// Dessine la page Résultats : un onglet par fichier, avec ses tests, test cases et exigences.
// Exigences : NXV_GEN_REQ_018, NXV_RESULT_REQ_001, NXV_RESULT_REQ_002, NXV_RESULT_REQ_003, NXV_IMPORT_REQ_088.
function renderFiches() {
    const docs = state.xmls.filter(d => inSelection(d.releases));
    $("#fiches-count").textContent = docs.length || "";
    // Les anomalies des fichiers sélectionnés : les exigences laissées de côté, à l'import ou à la relecture.
    // Exigence : NXV_IMPORT_REQ_064.
    const issues = docs.flatMap(d => (d.issues || []).map(e =>
        `<div class="doc"><b>${escapeHtml(d.name)}</b> : ${escapeHtml(e)}</div>`));
    $("#fiches-issues").innerHTML = issues.length
        ? `<h3>Anomalies des fichiers de résultats (${issues.length})</h3>` + issues.join("") : "";
    document.querySelector('.nav-item[data-tab="fiches"]').title = "Résultats" + (docs.length ? ` : ${plural(docs.length, "fichier")}` : "");
    const byId = new Map(state.requirements.map(r => [r.id, r]));
    const cls = r => label(r).toLowerCase().replace(" ", "-");
    const tag = r => `<span class="tag ${cls(r)}">${label(r)}</span>`;
    // Un onglet par test (structure donnée par le serveur), avec chaque fichier qui le contient.
    const tests = new Map();
    for (const d of docs) {
        for (const t of d.tests) {
            if (!tests.has(t.test)) tests.set(t.test, []);
            tests.get(t.test).push({doc: d, t});
        }
    }
    const testResult = parts => {
        // La règle d'un test (NXV_RESULT_REQ_003), sur ses test cases de tous les fichiers.
        const results = new Set(parts.map(p => p.t.result));
        return results.has("FAILED") ? "FAILED" : results.size === 1 ? [...results][0] : "PARTIAL";
    };
    const tabs = [...tests.keys()].sort(byName).map(name => ({
        key: name, label: name, parts: tests.get(name), result: testResult(tests.get(name))
    }));
    if (!tabs.some(t => t.key === fichesTab)) fichesTab = tabs[0]?.key ?? null;
    const wanted = fold($("#fiches-list-search").value).split(" ").filter(Boolean);
    $("#fiches-tabs").innerHTML = tabs.filter(t => t.key === fichesTab || wanted.every(w => fold(t.label).includes(w))).map(t => {
        const n = t.parts.reduce((k, p) => k + p.t.cases.length, 0);
        const title = `${t.label} : ${label(t.result)}, ${plural(n, "test case")}`;
        return `<button class="fe-item ${t.key === fichesTab ? "active" : ""}" role="tab"
       aria-selected="${t.key === fichesTab}" data-fiches-tab="${escapeHtml(t.key)}" title="${escapeHtml(title)}"><span
       class="fe-dot ${cls(t.result)}"></span><span class="label">${escapeHtml(t.label)}</span><span class="n">${n}</span></button>`;
    }).join("") || `<span class="hint" style="padding: 6px 10px">aucun test trouvé</span>`;
    const tab = tabs.find(t => t.key === fichesTab);
    if (!tab) {
        $("#fiches-filters").hidden = true;
        $("#fiches-hint").textContent = "Aucun fichier de résultats : en importer depuis la page Accueil (après les Exigences).";
        $("#fiches-table").innerHTML = "";
        return;
    }
    const reqs = ids => ids.map(i => `<div class="id">${traceLink(i, byId.get(i)?.title ?? "exigence inconnue", byId.has(i))}</div>`).join("");
    // Le test : ses test cases, fichier par fichier, filtrés par les colonnes du tableau.
    const lines = tab.parts.flatMap(p => p.t.cases.map(c => ({p, c})));
    const shown = fichesFilters.apply(lines);
    $("#fiches-filters").hidden = !fichesFilters.filtering;
    const several = tab.parts.length > 1;
    $("#fiches-hint").innerHTML = `${escapeHtml(tab.label)} ${tag(tab.result)} — ${plural(lines.length, "test case")}, ` + `${plural(new Set(lines.flatMap(l => l.c.requirements)).size, "exigence")} — ` + escapeHtml(tab.parts.map(p => `${p.doc.name} (${p.doc.platform || "plateforme inconnue"})`).join(", ")) + `. <span title="FAILED dès qu'un test case a échoué, NOT RUN quand aucun n'est exécuté, PARTIALLY PASSED quand certains seulement sont passés, PASSED sinon">Le résultat du test vient de ceux de ses test cases.</span>` + escapeHtml(selectionNote(docs.length, state.xmls.length, "fichier"));
    const result = (c, p) => `<select class="tag ${cls(c.result)}" data-fiche-result data-file="${p.doc.id}"
      data-test="${escapeHtml(p.t.test)}" data-case="${escapeHtml(c.test_case)}" aria-label="Résultat de ${escapeHtml(c.test_case)}">${["PASSED", "FAILED", "NOT RUN"].map(v => `<option ${v === label(c.result) ? "selected" : ""}>${v}</option>`).join("")}</select>`;
    fichesFilters.draw(tab.parts.map(p => {
        const rows = shown.filter(l => l.p === p);
        if (!rows.length) return "";
        return (several ? `<tr class="fe-test"><td colspan="3"><strong>${escapeHtml(p.doc.name)}</strong>
          <span class="hint">${escapeHtml(p.doc.platform || "plateforme inconnue")}</span> ${tag(p.t.result)}</td></tr>` : "") + rows.map(({c}) => `<tr><td class="wrap">${escapeHtml(c.test_case)}</td><td>${result(c, p)}</td>
            <td>${reqs(c.requirements)}</td></tr>`).join("");
    }).join("") || `<tr><td colspan="3" class="empty">Aucun test case ne correspond aux filtres.</td></tr>`);
}

// Résultat d'une ligne changé à la main : enregistré tout de suite, puis tout est relu (statistiques comprises).
$("#fiches-table").addEventListener("change", async e => {
    const field = e.target.closest("[data-fiche-result]");
    if (!field) return;
    const {file, test} = field.dataset;
    try {
        await store.setFicheResult({
            file_id: Number(file), test, test_case: field.dataset.case, result: field.value.replace(" ", "_")
        });
        await refresh();
    } catch (err) {
        showMessage("Résultat non enregistré : " + (err.message || err));
        renderFiches();
    }
});

$("#fiches-list-search").addEventListener("input", () => renderFiches());
$("#fiches-tabs").addEventListener("click", e => {
    const tab = e.target.closest("[data-fiches-tab]");
    if (!tab) return;
    fichesTab = tab.dataset.fichesTab;
    try {
        localStorage.setItem(FICHES_TAB_KEY, fichesTab);
    } catch { /* stockage indisponible */
    }
    renderFiches();
});

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("resultats", renderFiches);
