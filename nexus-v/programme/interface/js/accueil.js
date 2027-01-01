/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Accueil : boîtes d'import, vérification avant import, verdict, tuiles, camemberts, exigences à corriger.
// Exigence : NXV_CONC_REQ_047.
import {$, applyUses, byName, chartPalette, emit, escapeHtml, NOT_AWAITED, NOT_IN_TILE, on, plural, prefs, registerPage,
    resultTag, SLOTS_OF_CARD, sortedNames, STAGE_NAMES, STAGES, state, stored, traceLink,
    visibleParts} from "./etat.js";
import {request, store} from "./serveur.js";
import {byFileName, check, JUSTIF_ICON, refresh, showMessage} from "./chargement.js";
import {TableFilters} from "./tableaux.js";
import {conclusionOf, ensureSettings, showRequirements, testsTitle} from "./fenetres.js";

// Interrupteurs des camemberts, à droite du titre « 2. Statistiques » : les réglages show_*_chart de la configuration.
// Exigence : NXV_STAT_REQ_004.
function renderChartSwitches() {
    for (const box of document.querySelectorAll("[data-chart-show]")) box.checked = state.config?.[box.dataset.chartShow] !== false;
    const system = state.config?.system_platform;
    $("#chart-switch-system").textContent = system ? `résultats ${system}` : "résultats niveau système";
}

// Un interrupteur change le réglage dans config.json, où il est seul à le régler, puis la vérification est redemandée : le serveur ne renvoie que les camemberts montrés.
$("#chart-switches").addEventListener("change", async e => {
    const name = e.target.dataset.chartShow;
    if (!name) return;
    const values = {[name]: e.target.checked};
    state.config = {...state.config, ...values};
    try {
        state.config = await store.saveConfig(values);
        await check();
    } catch (err) {
        e.target.checked = !e.target.checked;
        state.config = {...state.config, [name]: e.target.checked};
        showMessage("Choix non enregistré : " + (err.message || err));
    }
});
// Exigences : NXV_STAT_REQ_003, NXV_STAT_REQ_010.
function pieChart({title, hint, parts: all}, at) {
    // Qualifiées et hors scope masqués selon la configuration ; une part garde son rang (at) dans le camembert du
    // serveur, pour la liste de ses exigences.
    const parts = visibleParts(all);
    // `at` : « liste:index » du camembert dans le résultat, pour la liste des exigences d'une part cliquée.
    const part = i => at === undefined ? "" : ` data-part="${at}:${parts[i].at}"`;
    const sum = parts.reduce((n, p) => n + p.count, 0);
    const slots = state.chartSlots[title] ??= {};
    // Couleurs de la palette que le serveur n'a données à aucune part ; toutes prises, la palette entière.
    const given = new Set(all.map(p => (p.color ?? "").toLowerCase()));
    const unused = chartPalette().filter(c => !given.has(c.toLowerCase()));
    const series = unused.length ? unused : chartPalette();
    // Un libellé garde la même couleur d'un dessin à l'autre (emplacements par camembert) ; quand il y a plus de libellés
    // que de couleurs, les emplacements recommencent.
    if (parts.filter(p => !(p.label in slots) && !p.neutral).length + Object.keys(slots).length > series.length) state.chartSlots[title] = {};
    const slotOf = label => (state.chartSlots[title][label] ??= Object.keys(state.chartSlots[title]).length + 1);
    // La couleur donnée par le serveur d'abord (plateforme, couleurs réservées), puis le gris, puis la palette.
    const color = p => p.color || (p.neutral ? "var(--st-todo)" : series[(slotOf(p.label) - 1) % series.length]);
    // Parts dessinées dans le sens des aiguilles d'une montre à partir de midi, sur un cercle de rayon 48 centré dans une
    // boîte de 100 × 100 ; une part qui fait tout le camembert est un cercle complet (un arc ne peut pas dessiner 360°).
    let angle = -Math.PI / 2;
    const point = a => `${(50 + 48 * Math.cos(a)).toFixed(2)} ${(50 + 48 * Math.sin(a)).toFixed(2)}`;
    const slices = parts.map((p, i) => {
        const tip = `<title>${escapeHtml(p.label)} : ${p.count} (${p.percent} %) — cliquer pour la liste</title>`;
        if (p.count === sum) return `<circle cx="50" cy="50" r="48" fill="${color(p)}"${part(i)}>${tip}</circle>`;
        const start = angle;
        angle += 2 * Math.PI * p.count / sum;
        // Arc SVG : l'indicateur de grand arc est mis pour une part de plus de la moitié du camembert.
        return `<path d="M50 50 L${point(start)} A48 48 0 ${p.count / sum > .5 ? 1 : 0} 1 ${point(angle)} Z" fill="${color(p)}"${part(i)}>${tip}</path>`;
    }).join("");
    // L'explication du camembert n'est montrée qu'au survol de son titre.
    return `<div class="chart"><h3 title="${escapeHtml(hint)}">${escapeHtml(title)}</h3>
    <div class="body"><svg viewBox="0 0 100 100" role="img" aria-label="${escapeHtml(title)}">${slices}</svg>
      <ul${parts.length > 6 ? ' class="two-columns"' : ""}>${parts.map((p, i) => `<li${part(i)} title="${escapeHtml(p.label)}"><i style="background:${color(p)}"></i><span>${escapeHtml(p.label)}</span>
        <b>${p.count}</b><small>${p.percent} %</small></li>`).join("")}</ul></div></div>`;
}

// Dessine le verdict, les tuiles, les camemberts, le tableau des exigences en défaut et les anomalies donnés par le
// serveur.
// Exigences : NXV_STAT_REQ_001, NXV_STAT_REQ_002, NXV_STAT_REQ_007.
export function showResults() {
    const $verdict = $("#verdict");
    const {names, rows, verdict, tiles, charts, lost, status_labels: labels} = state.result;
    $("#results").hidden = $("#export-bar").hidden = false;
    $verdict.className = "verdict " + verdict.kind;
    $verdict.textContent = verdict.text;

    $("#tiles").style.gridTemplateColumns = `repeat(${tiles.length}, 1fr)`;   // une tuile par étape retenue
    // Une tuile d'étape en défaut (moins d'OK que d'attendues) est cliquable : elle liste les exigences en cause
    // (showStage) ; la tuile k (après celle des exigences) est l'étape names[k - 1].
    $("#tiles").innerHTML = tiles.map((t, k) => t.waiting ? `<div class="tile"><div class="lbl">${escapeHtml(t.label)}</div><div class="val">—<small> à importer</small></div></div>` : t.expected === undefined ? `<div class="tile"><div class="lbl">${escapeHtml(t.label)}</div><div class="val">${t.value}</div></div>` : `<div class="tile ${t.value < t.expected ? `ko clickable" data-stage="${k - 1}" role="button" tabindex="0" title="Voir les ${t.expected - t.value} exigences en défaut à cette étape` : ""}"><div class="lbl">${escapeHtml(t.label)}</div>
        <div class="val">${t.value}<small> / ${t.expected}</small> <small class="pct">${t.percent} %</small></div></div>`).join("");

    renderJustifBar();

    // Une colonne par camembert ; ceux qui ont la même « column » (IADT et MOC) sont empilés dans la même colonne.
    const columns = [];
    charts.forEach((c, i) => {
        const pie = pieChart(c, `charts:${i}`);
        const same = c.column && columns.find(col => col.name === c.column);
        if (same) same.pies.push(pie); else columns.push({name: c.column, pies: [pie]});
    });
    renderChartSwitches();
    $("#charts").innerHTML = columns.map(col => col.pies.length > 1 ? `<div class="chart-column">${col.pies.join("")}</div>` : col.pies[0]).join("");
    $("#charts").style.setProperty("--chart-columns", String(columns.length || 1));   // tous sur une ligne
    // Page Statistiques : couverture et état des tests de chaque plateforme, en barres.
    void emit("stats");

    const query = $("#search").value.trim().toUpperCase();
    // Filtre sur l'étape où les exigences sont perdues, avec le nombre d'exigences de chaque étape.
    // Une exigence dont un test a échoué (FAILED dans une fiche de sa plateforme) est aussi en défaut, même couverte.
    // Les tests FAILED et PARTIALLY PASSED se choisissent dans la même liste, parmi les exigences en défaut.
    const FAILED_FILTER = "__failed", PARTIAL_FILTER = "__partial";
    const failedRow = r => r.fiche_result === "FAILED";
    const inDefect = r => r.lost_at || failedRow(r);
    const failedCount = rows.filter(failedRow).length;
    const partialRow = r => r.fiche_result === "PARTIALLY PASSED";
    const partialCount = rows.filter(r => inDefect(r) && partialRow(r)).length;
    if (!lost.some(([name]) => name === state.lostStage) && state.lostStage !== FAILED_FILTER
        && !(state.lostStage === PARTIAL_FILTER && partialCount)) state.lostStage = "";
    $("#lost-filter").innerHTML = `<option value="">Toutes les étapes (${rows.filter(inDefect).length})</option>` + lost.map(([name, n]) => `<option value="${escapeHtml(name)}" ${name === state.lostStage ? "selected" : ""}>Perdues à : ${escapeHtml(name)} (${n})</option>`).join("") + (failedCount ? `<option value="${FAILED_FILTER}" ${state.lostStage === FAILED_FILTER ? "selected" : ""}>Tests FAILED (${failedCount})</option>` : "") + (partialCount ? `<option value="${PARTIAL_FILTER}" ${state.lostStage === PARTIAL_FILTER ? "selected" : ""}>Tests PARTIALLY PASSED (${partialCount})</option>` : "");
    // Seules les exigences qui ont un problème sont montrées : perdues à une étape, ou un test FAILED.
    const visible = rows.filter(r => inDefect(r) && (!state.lostStage || (state.lostStage === FAILED_FILTER ? failedRow(r) : state.lostStage === PARTIAL_FILTER ? partialRow(r) : r.lost_at === state.lostStage)) && (!query || [r.id, r.delegation].some(v => v.toUpperCase().includes(query))));

    const fileTitles = {
        plan: state.plans.map(p => p.name).join(", "),
        stdhl: state.stdhl.map(d => d.name).join(", "),
        robot: plural(state.robot.length, "fiche Robot"),
        xml: state.xmls.map(x => x.name).join(", ")
    };
    const badge = s => `<span class="badge ${s}">${labels[s]}</span>`;
    $("#table").innerHTML = `<thead><tr><th>Exigence</th><th>Tome</th><th>Délégation</th>` + names.map(n => `<th title="${escapeHtml(fileTitles[STAGES.find(k => STAGE_NAMES[k] === n)] ?? "")}">${escapeHtml(n)}</th>`).join("") + `<th>Perdue à l'étape</th><th>Résultat des tests</th></tr></thead>` + `<tbody>${visible.map(r => `<tr><td class="id">${traceLink(r.id, r.title)}</td><td>${escapeHtml(r.tome)}</td>
        <td>${escapeHtml(r.delegation)}</td>
        ${r.statuses.map((s, k) => `<td class="c" ${testsTitle(r, s, names[k])}>${badge(s)}</td>`).join("")}
        <td class="lost">${escapeHtml(r.lost_at)}</td>
        <td>${resultTag(r)}</td></tr>`).join("") || `<tr><td colspan="${names.length + 5}" class="empty">Aucune exigence en défaut.</td></tr>`}</tbody>`;
}

// Exigence : NXV_STAT_REQ_002.
function showStage(k) {
    const {names, rows} = state.result ?? {};
    if (!names?.[k]) return;
    const shown = rows.filter(r => !NOT_IN_TILE.has(r.statuses[k])).sort((a, b) => byName(a.id, b.id));
    const expected = rows.filter(r => !NOT_AWAITED.has(r.statuses[k])).length;
    showRequirements(`${names[k]} — exigences en défaut`,
        `${plural(shown.length, "exigence")} sur ${expected} attendues (${expected ? Math.round(100 * shown.length / expected) : 0} %)`, shown);
}

document.addEventListener("click", e => {
    const tile = e.target.closest("#tiles .tile[data-stage]");
    if (tile) showStage(Number(tile.dataset.stage));
});
document.addEventListener("keydown", e => {
    const tile = e.target.closest?.("#tiles .tile[data-stage]");
    if (tile && (e.key === "Enter" || e.key === " ")) {
        e.preventDefault();
        showStage(Number(tile.dataset.stage));
    }
});

// Les exigences d'une part d'un camembert (cliquée sur le camembert ou dans la légende), avec leur état dans la chaîne.
// Exigences : NXV_GEN_REQ_040, NXV_STAT_REQ_012.
function showPart(at) {
    const [list, chart, index] = at.split(":");
    const c = state.result?.[list]?.[Number(chart)];
    // La part telle qu'elle est montrée : son pourcentage sur les parts montrées (qualifiées et hors scope masquables).
    const p = c && visibleParts(c.parts).find(x => x.at === Number(index));
    if (!p) return;
    // Une barre ou un camembert d'une plateforme la porte : le titre la nomme (s'il ne le fait pas déjà), et la colonne
    // du résultat des tests ne donne que celui de cette plateforme.
    const named = c.platform && c.title !== `Plateforme ${c.platform}`;
    const byId = new Map(state.result.rows.map(r => [r.id, r]));
    showRequirements(`${c.title}${named ? ` — plateforme ${c.platform}` : ""} — ${p.label}`,
        `${plural(p.count, "exigence")} (${p.percent} %)`, [...p.ids].sort(byName).map(id => byId.get(id)).filter(Boolean),
        c.platform);
}

document.addEventListener("click", e => {
    const target = e.target.closest(".chart [data-part], .deleg [data-part]");
    if (target) showPart(target.dataset.part);
});
$("#part-close").addEventListener("click", () => $("#part-dialog").close());

// Une part des barres Tomes, Plateformes ou IADT de la page Statistiques, cliquée : ses exigences. `at` :
// « liste:barre:part » dans les données des exigences ; « distribution:rang » pour la barre des tomes.
// Exigence : NXV_STAT_REQ_012.
function showShare(at) {
    const [list, bar, index] = at.split(":");
    const row = state.reqDb?.[list]?.[Number(bar)];
    const part = list === "distribution" ? row : row?.parts[Number(index)];
    if (!part || !state.result?.rows) return;
    const byId = new Map(state.result.rows.map(r => [r.id, r]));
    const title = list === "distribution" ? `Tome ${row.tome}`
        : `${list === "platform_shares" || list === "iadt_shares" ? "Plateforme" : "Tome"} ${row.name} — ${list === "platform_shares" ? "tome " : list === "delegation_shares" ? "plateforme " : ""}${part.label}`;
    showRequirements(title, plural(part.count, "exigence"), [...part.ids].sort(byName).map(id => byId.get(id)).filter(Boolean));
}

document.addEventListener("click", e => {
    const part = e.target.closest("[data-share]");
    if (part) showShare(part.dataset.share);
});

// Les exigences vérifiées par Analyse ou Inspection, sous les tuiles : combien sont justifiées, à justifier ou à
// revoir, chaque nombre listant les siennes au clic, et l'accès à leurs justificatifs.
// Exigences : NXV_JUSTIF_REQ_004, NXV_JUSTIF_REQ_005.
function renderJustifBar() {
    const {done = [], todo = [], review = []} = state.result?.justifications ?? {};
    const count = (kind, ids, one, several) => `<button type="button" class="small" data-justif-list="${kind}" ${ids.length ? "" : "disabled"}><b>${ids.length}</b> ${ids.length > 1 ? several : one}</button>`;
    $("#justif-bar").innerHTML = `<span>Analyse et Inspection :</span>
      ${count("done", done, "exigence justifiée", "exigences justifiées")}
      ${count("todo", todo, "exigence à justifier", "exigences à justifier")}
      ${review.length ? count("review", review, "exigence à revoir", "exigences à revoir") : ""}
      <button type="button" class="small" id="justif-open">${JUSTIF_ICON}Justificatifs…</button>`;
}

$("#justif-bar").addEventListener("click", e => {
    if (e.target.closest("#justif-open")) return openJustifs();
    const kind = e.target.closest("[data-justif-list]")?.dataset.justifList;
    if (!kind) return;
    const ids = new Set(state.result.justifications[kind]);
    const title = {done: "Exigences justifiées", todo: "Exigences à justifier", review: "Exigences au justificatif à revoir"}[kind];
    showRequirements(title, `${plural(ids.size, "exigence")} à vérifier par Analyse ou Inspection`,
        state.result.rows.filter(r => ids.has(r.id)).sort((a, b) => byName(a.id, b.id)));
});

// Fenêtre Justificatifs : tous les justificatifs, importés ou saisis, avec ajout, modification et suppression ; ceux à
// revoir (titre ou IADT de l'exigence changé depuis) d'abord. justifEdit : le justificatif en cours de saisie ("new" :
// un nouveau) ; justifConfirm : celui dont la suppression attend une confirmation.
let justifEdit = null, justifConfirm = null;
const frenchDay = day => String(day ?? "").split("-").reverse().join("/");   // AAAA-MM-JJ → JJ/MM/AAAA

// Filtres du tableau des justificatifs : valeurs sous Méthode, Conclusion et Fichier, recherche sous Exigence,
// Référence et Date. Ils sont retirés à chaque ouverture de la fenêtre.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const justifFilters = new TableFilters({
    table: "#justif-table", popup: "justif-col-filter", counter: "#justif-count",
    nouns: ["justificatif affiché", "justificatifs affichés"], render: () => renderJustifs(),
    columns: [
        {key: "requirement", label: "Exigence", filter: "search", text: j => j.requirement},
        {key: "method", label: "Méthode", filter: "values",
            text: j => (state.justifsDb?.methods ?? {})[j.method] ?? j.method ?? ""},
        {key: "reference", label: "Référence", filter: "search", text: j => j.reference},
        {key: "conclusion", label: "Conclusion", filter: "values", text: j => conclusionOf(j)},
        {key: "date", label: "Date", filter: "search", text: j => frenchDay(j.date)},
        {key: "file", label: "Fichier", filter: "values", text: j => j.file ?? ""}
    ]
});

// Exigence : NXV_JUSTIF_REQ_003.
function openJustifs() {
    justifEdit = justifConfirm = null;
    $("#justif-status").textContent = "";
    justifFilters.clear();
    renderJustifs();
    $("#justif-dialog").showModal();
}

// Exigences : NXV_JUSTIF_REQ_001, NXV_JUSTIF_REQ_003, NXV_JUSTIF_REQ_004, NXV_GEN_REQ_037, NXV_GEN_REQ_038.
function renderJustifs() {
    // Ceux des exigences supprimées à la main ne sont pas montrés ; ceux supprimés à la main le sont, barrés.
    const all = (state.justifsDb?.justifs ?? []).filter(j => !j.requirement_deleted);
    const methods = state.justifsDb?.methods ?? {};
    const titles = new Map((state.requirements ?? []).map(r => [r.id, r]));
    const shown = justifFilters.apply(all, {keep: j => justifEdit === j.id})
        .sort((a, b) => b.review.length - a.review.length || byName(a.requirement, b.requirement) || byName(a.reference, b.reference));
    // Les exigences proposées à la saisie : celles à vérifier par Analyse ou Inspection.
    $("#justif-ids").innerHTML = (state.requirements ?? []).filter(r => r.iadt in methods)
        .map(r => `<option value="${escapeHtml(r.id)}">${escapeHtml(r.title)}</option>`).join("");
    const select = (field, label, options, current) => `<select data-field="${field}" aria-label="${label}">${options.map(([v, t]) => `<option value="${v}" ${v === current ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}</select>`;
    const editRow = j => `<tr class="req-manual" data-justif="${j.id ?? "new"}">
      <td><input type="text" class="mono" data-field="requirement" list="justif-ids" value="${escapeHtml(j.requirement ?? "")}" placeholder="ID de l'exigence" aria-label="ID de l'exigence"></td>
      <td>${select("method", "Méthode", [["", "—"], ...Object.entries(methods)], j.method ?? "")}</td>
      <td><input type="text" data-field="reference" value="${escapeHtml(j.reference ?? "")}" placeholder="Référence du document" aria-label="Référence du document"></td>
      <td>${select("conclusion", "Conclusion", [["", "—"], ["conforme", "conforme"], ["non conforme", "non conforme"]], j.id ? conclusionOf(j) : "")}</td>
      <td><input type="date" data-field="date" value="${escapeHtml(j.date ?? "")}" aria-label="Date"></td>
      <td>${escapeHtml(j.file ?? "")}</td>
      <td class="actions"><button class="small icon ok" data-justif-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-justif-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    // Corrections à la main : ajouté ou modifié en bleu, supprimé barré avec Rétablir, dit au survol de la ligne
    // (NXV_GEN_REQ_038).
    const mark = j => j.deleted ? ["req-deleted", "supprimé à la main"] : j.manual === "added" ? ["req-manual", "ajouté à la main"]
        : j.manual ? ["req-manual", "modifié à la main"] : ["", ""];
    const viewRow = j => `<tr data-justif="${j.id}" class="${mark(j)[0]}" title="${mark(j)[1]}"><td class="id">${traceLink(j.requirement, titles.get(j.requirement)?.title ?? "", titles.has(j.requirement))}
        ${j.review.length ? `<div><span class="badge nodoc">À REVOIR</span> <span class="hint">${j.review.map(c => `${escapeHtml(c.field)} : « ${escapeHtml(c.before)} » → « ${escapeHtml(c.after)} »`).join(" ; ")}</span></div>` : ""}</td>
      <td>${escapeHtml(methods[j.method] ?? j.method)}</td><td class="wrap">${escapeHtml(j.reference)}</td>
      <td><span class="tag ${j.conform ? "passed" : "failed"}">${conclusionOf(j)}</span></td><td>${frenchDay(j.date)}</td>
      <td class="wrap">${j.file ? escapeHtml(j.file) : `<span class="hint">saisi à la main</span>`}</td>
      <td class="actions">${j.deleted ? `<button class="small" data-justif-restore>Rétablir</button>` : justifConfirm === j.id ? `<button class="small icon ok" data-justif-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
        <button class="small icon ko" data-justif-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-justif-edit title="${j.review.length ? "Revoir : l'enregistrer de nouveau le confirme" : "Modifier"}">✎</button>
        <button class="small" data-justif-delete title="${j.file_id ? "Supprimer (gardé barré, laissé de côté par la vérification)" : "Supprimer"}">✕</button>`}</td></tr>`;
    justifFilters.draw((justifEdit === "new" ? editRow({}) : "") + shown.map(j => justifEdit === j.id ? editRow(j) : viewRow(j)).join("")
        + (shown.length || justifEdit === "new" ? "" : `<tr><td colspan="7" class="empty">${all.length ? "Aucun justificatif ne correspond aux filtres." : "Aucun justificatif : en importer depuis la boîte Justificatifs, ou en ajouter un."}</td></tr>`), {actions: true});
    if (!justifFilters.filtering) $("#justif-count").textContent = plural(all.filter(j => !j.deleted).length, "justificatif");
}

// Envoie une saisie d'un justificatif, puis recharge tout : le résultat de son exigence en dépend.
// Exigences : NXV_JUSTIF_REQ_003, NXV_TRACE_REQ_015.
async function saveJustif(body) {
    try {
        await store.editJustif(body);
        $("#justif-status").textContent = "";
        justifEdit = justifConfirm = null;
        await refresh();
    } catch (e) {
        $("#justif-status").textContent = e.message || String(e);
    }
}

$("#justif-close").addEventListener("click", () => $("#justif-dialog").close());
$("#justif-add").addEventListener("click", () => {
    justifEdit = "new";
    justifConfirm = null;
    $("#justif-status").textContent = "";
    renderJustifs();
    $("#justif-table [data-field=requirement]")?.focus();
});
$("#justif-table").addEventListener("click", e => {
    const row = e.target.closest("tr[data-justif]");
    if (!row) return;
    const id = row.dataset.justif === "new" ? null : Number(row.dataset.justif);
    if (e.target.matches("[data-justif-save]")) {
        const values = Object.fromEntries([...row.querySelectorAll("[data-field]")].map(f => [f.dataset.field, f.value]));
        return void saveJustif({action: id === null ? "add" : "update", id, ...values});
    }
    if (e.target.matches("[data-justif-delete-ok]")) return void saveJustif({action: "delete", id});
    if (e.target.matches("[data-justif-restore]")) return void saveJustif({action: "restore", id});
    if (e.target.matches("[data-justif-edit]")) [justifEdit, justifConfirm] = [id, null];
    else if (e.target.matches("[data-justif-delete]")) [justifEdit, justifConfirm] = [null, id];
    else if (e.target.matches("[data-justif-cancel]")) justifEdit = justifConfirm = null;
    else return;
    $("#justif-status").textContent = "";
    renderJustifs();
});

// Vérification de fichiers avant leur import, depuis le bouton à gauche d'une tuile : les fichiers de cette étape sont
// envoyés au serveur, qui les lit sans rien enregistrer et répond par un rapport HTML, ouvert ou enregistré ici.
// Exigence : NXV_VERIF_REQ_001.
const CHECKS = {
    requirements: {accept: ".xlsx,.xlsm", what: "d'exigences"},
    plans: {accept: ".docx", what: "de plan"},
    stdhl: {accept: ".docx,.docm", what: "STDHL"},
    robot: {accept: ".robot", what: "Robot"},
    fiches: {accept: ".xml", what: "de résultats"},
    justifs: {accept: ".xlsx,.xlsm", what: "de justificatifs"},
    faits: {accept: ".xlsx,.xlsm", what: "de faits techniques"}
};
/** @type {?{summary: {text: string}, file_name: string, html: string}} */
let checkReport = null;   // dernière réponse du serveur : {summary, file_name, html}

// ==================================================================================================================
// ACCUEIL : VÉRIFICATION AVANT IMPORT : loupes des boîtes, rapport de vérification
// ==================================================================================================================
// Le bouton de vérification, sur le bord gauche des cartes des étapes qui en ont un (data-check).
function checkButton(step) {
    return `<button class="drop-check" data-check="${step}" title="Vérifier des fichiers ${CHECKS[step].what} avant import"
    aria-label="Vérifier des fichiers ${CHECKS[step].what} avant import"><svg viewBox="0 0 24 24" fill="none"
    stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <circle cx="11" cy="11" r="7"></circle><path d="m20 20-3.5-3.5"></path></svg></button>`;
}

// Exigence : NXV_VERIF_REQ_001.
for (const card of document.querySelectorAll(".drop[data-check]")) {
    card.insertAdjacentHTML("afterbegin", checkButton(card.dataset.check));
    // Plan d'acceptation : sa loupe le vérifie sans l'enregistrer, comme les autres ; c'est la boîte qui l'importe (son
    // import enregistre sa traçabilité).
    if (card.dataset.slot === "plan") {
        const loupe = card.querySelector(".drop-check");
        loupe.title = loupe.ariaLabel = "Vérifier un plan d'acceptation par rapport aux exigences de son tome, sans l'importer";
    }
    // Sur le bouton lui-même : la carte en dessous importe sur un clic, la vérification ne fait que lire.
    card.querySelector(".drop-check").addEventListener("click", e => {
        e.stopPropagation();
        const $checkInput = $("#check-input");
        $checkInput.accept = CHECKS[card.dataset.check].accept;
        $checkInput.dataset.check = card.dataset.check;
        $checkInput.value = "";
        $checkInput.click();
    });
}

// Fichiers choisis : vérifiés aussitôt (exigences pour les deux imports, remplacement et complément).
// Exigences : NXV_VERIF_REQ_001, NXV_VERIF_REQ_002.
$("#check-input").addEventListener("change", async e => {
    const files = [...e.target.files].sort(byFileName);   // listés et simulés dans l'ordre de leur nom
    const step = e.target.dataset.check;
    if (!files.length) return;
    // Pour un STDHL ou une fiche Robot, la plateforme de niveau système est demandée d'abord.
    if (await ensureSettings(step)) return;
    $("#check-title").textContent = `Vérification avant import — fichiers ${CHECKS[step].what}`;
    $("#check-platforms").hidden = step !== "fiches";
    $("#check-sheets").hidden = true;
    $("#check-summary").textContent = "";
    $("#check-open").disabled = $("#check-save").disabled = true;
    $("#check-dialog").showModal();
    if (step === "requirements") {
        // Classeurs d'exigences : pour chacun, le tome où il serait importé (comme à l'import : un tome existant ou un
        // nouveau, jamais deviné) et, s'il en a plusieurs, sa feuille ; rien n'est proposé d'avance (un classeur illisible
        // est signalé par la vérification elle-même).
        $("#check-summary").textContent = "Lecture des classeurs…";
        const sheets = await Promise.all(files.map(async f => {
            try {
                return (await store.analyseRequirements(await f.arrayBuffer(), {name: f.name})).sheets ?? [];
            } catch {
                return [];
            }
        }));
        $("#check-summary").textContent = "";
        const NEW_TOME = "__nouveau_tome__";   // valeur de l'option « Nouveau tome »
        const tomes = sortedNames(state.config.tomes ?? []);
        $("#check-sheet-rows").innerHTML = files.map((f, i) => `<tr><td>${escapeHtml(f.name)}</td>
      <td>${sheets[i].length > 1 ? `<select data-check-sheet="${i}"><option value="">— choisir —</option>${sheets[i].map(s => `<option>${escapeHtml(s)}</option>`).join("")}</select>` : `<span class="hint">—</span>`}</td>
      <td><select data-check-tome="${i}"><option value="">— choisir —</option>${tomes.map(t => `<option>${escapeHtml(t)}</option>`).join("")}<option value="${NEW_TOME}">Nouveau tome</option></select></td></tr>`).join("");
        $("#check-sheets").hidden = false;
        $("#check-sheets-run").onclick = () => {
            const chosen = files.map((_, i) => document.querySelector(`[data-check-sheet="${i}"]`)?.value ?? "");
            const tomeOf = files.map((_, i) => document.querySelector(`[data-check-tome="${i}"]`).value);
            if (files.some((_, i) => sheets[i].length > 1 && !chosen[i])) {
                $("#check-summary").textContent = "Choisir la feuille de chaque classeur.";
                return;
            }
            if (tomeOf.some(t => !t)) {
                $("#check-summary").textContent = "Choisir le tome de chaque fichier.";
                return;
            }
            $("#check-summary").textContent = "";
            $("#check-sheets").hidden = true;
            // Un nouveau tome : "" pour le serveur (aucune exigence de la base n'y est).
            runCheck(step, files, null, chosen, tomeOf.map(t => t === NEW_TOME ? "" : t));
        };
        return;
    }
    if (step !== "fiches") return runCheck(step, files);
    // Fiches : la plateforme de chaque fichier est choisie d'abord, aucune n'est proposée.
    const platforms = sortedNames(state.config.platforms ?? []);
    $("#check-platform-rows").innerHTML = files.map((f, i) => `<tr><td>${escapeHtml(f.name)}</td><td><select data-check-platform="${i}">
    <option value="">— choisir —</option>${platforms.map(p => `<option>${escapeHtml(p)}</option>`).join("")}</select></td></tr>`).join("");
    $("#check-run").onclick = () => {
        const chosen = files.map((_, i) => document.querySelector(`[data-check-platform="${i}"]`).value);
        if (chosen.some(p => !p)) {
            $("#check-summary").textContent = "Choisir la plateforme de chaque fichier.";
            return;
        }
        runCheck(step, files, chosen);
    };
});

// Exigence : NXV_VERIF_REQ_003.
async function runCheck(step, files, platforms = null, sheets = null, tomes = null) {
    const $checkSummary = $("#check-summary");
    const $checkOpen = $("#check-open");
    const $checkSave = $("#check-save");
    $checkSummary.textContent = `Vérification de ${plural(files.length, "fichier")}…`;
    $checkSummary.className = "hint";
    $checkOpen.disabled = $checkSave.disabled = true;
    checkReport = null;
    // Corps : la liste des fichiers (nom, taille) en JSON, puis leurs octets dans le même ordre.
    const manifest = new TextEncoder().encode(JSON.stringify(files.map((f, i) => ({
        name: f.name,
        size: f.size, ...(platforms ? {platform: platforms[i]} : {}), ...(sheets?.[i] ? {sheet: sheets[i]} : {}), ...(tomes ? {tome: tomes[i]} : {})
    }))));
    try {
        const response = await request(`api/check/${step}?manifest_size=${manifest.length}`, {
            method: "POST",
            body: new Blob([manifest, ...files])
        });
        checkReport = await response.json();
        $checkSummary.textContent = checkReport.summary.text;
        $checkSummary.className = "";
        $checkOpen.disabled = $checkSave.disabled = false;
    } catch (err) {
        $checkSummary.textContent = err.message;
        $checkSummary.className = "cfg-status ko";
    }
}

const reportUrl = () => URL.createObjectURL(new Blob([checkReport.html], {type: "text/html;charset=utf-8"}));
$("#check-open").addEventListener("click", () => {
    if (checkReport) window.open(reportUrl(), "_blank");
});
$("#check-save").addEventListener("click", () => {
    if (!checkReport) return;
    const link = document.createElement("a");
    link.href = reportUrl();
    link.download = checkReport.file_name;
    link.click();
});
$("#check-close").addEventListener("click", () => $("#check-dialog").close());

// Dessine les boîtes d'import de la page d'accueil : nombre de fichiers et dernier message.
// Exigences : NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_003, NXV_PROCESS_REQ_009, NXV_PROCESS_REQ_010, NXV_IMPORT_REQ_003,
// NXV_IMPORT_REQ_004, NXV_PROCESS_REQ_011.
function renderCards() {
    // Étapes du processus retenu : les boîtes Plan d'acceptation, STDHL et Robot (et les pages STDHL et Robot)
    // n'existent que si elles sont retenues.
    const retained = {plan: !!state.config?.process_plan, stdhl: !!state.config?.process_stdhl, robot: !!state.config?.process_robot};
    for (const [slot, on] of Object.entries(retained)) {
        document.querySelector(`.drop[data-slot="${slot}"]`).hidden = !on;
    }
    document.querySelector('.nav-item[data-tab="stdhl"]').hidden = !retained.stdhl;
    document.querySelector('.nav-item[data-tab="robot"]').hidden = !retained.robot;
    applyUses();
    // Toutes les tuiles ont la même largeur ; les boîtes collées dessous suivent les colonnes des étapes.
    const steps = 2 + Object.values(retained).filter(Boolean).length;
    $(".chain").style.gridTemplateColumns = $("#chain-below").style.gridTemplateColumns = `repeat(${steps}, minmax(0, 1fr))`;
    for (const card of document.querySelectorAll(".drop")) {
        const slot = card.dataset.slot, slots = SLOTS_OF_CARD[slot] ?? [slot];
        const count = slot === "requirements" ? Object.keys(state.reqDb.tomes).length : state.records.filter(r => slots.includes(r.slot) && stored(r)).length;
        const error = slots.map(s => state.errors[s]).filter(Boolean).join(" ; ");
        card.classList.toggle("loaded", count > 0 && !error);
        card.classList.toggle("error", !!error);
        // Le nombre de fichiers importés ; après un rejet, le rejet (« import rejeté », la boîte en rouge). Les rapports se
        // choisissent dans la liste de la boîte.
        const last = prefs.lastLoad?.[slot];
        const {
            text = "", rejected = false, file = "", batch = null
        } = typeof last === "object" && last ? last : {text: last ?? ""};
        card.classList.toggle("rejected", !error && rejected);
        if (rejected) card.classList.remove("loaded");   // un rejet s'affiche en rouge, pas en vert
        const files = plural(slot === "requirements" ? state.records.filter(r => r.slot === "requirements").length : count, "fichier");
        // Bilan d'un lot qui a eu des rejets : les fichiers importés, puis les rejetés en rouge ; tous rejetés, la boîte
        // est en rouge. Exigence : NXV_IMPORT_REQ_057.
        const lot = !error && batch ? (batch.imported ? `${plural(batch.imported, "importé")} · ` : "")
            + plural(batch.rejected, batch.imported ? "rejeté" : "fichier rejeté", batch.imported ? "rejetés" : "fichiers rejetés") : "";
        const shown = error || (batch && batch.rejected > 1 || batch?.imported ? lot : rejected ? text : count ? files : "") || "Cliquer…";
        const name = card.querySelector(".name");
        // Importés et rejetés : en signes, la boîte n'a pas la place de la phrase, donnée au survol.
        if (lot && batch.imported && shown === lot) {
            name.innerHTML = `${batch.imported} ✓ · <span class="lot-rejected">${batch.rejected} ✕</span>`;
        } else name.textContent = shown;
        name.title = !error && lot && shown === lot ? `${shown} (dernier lot ; ${files} dans la base)`
            : !error && rejected && file ? `${file} : ${shown}` : shown;   // le fichier rejeté au survol
    }
    // Les faits techniques et les justificatifs, même sans fichier, ont le bord plein de leur étape quand elle l'a.
    for (const [slot, step] of [["ft", "requirements"], ["justif", "xml"]]) {
        const loaded = document.querySelector(`.drop[data-slot="${step}"]`).classList.contains("loaded");
        document.querySelector(`.drop[data-slot="${slot}"]`).classList.toggle("joined", loaded);
    }
}

// Le bouton Rapport d'une boîte ouvre le rapport dans une nouvelle fenêtre (sans ouvrir le choix de fichiers).
document.addEventListener("click", e => {
    const button = e.target.closest("[data-open]");
    if (!button) return;
    e.stopPropagation();
    window.open(button.dataset.open, "_blank", "noopener");
}, true);

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("accueil", () => {
    renderJustifs();
    renderCards();
});
on("verification", showResults);
on("boxes", renderCards);
