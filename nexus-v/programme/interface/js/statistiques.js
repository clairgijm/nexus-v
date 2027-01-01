/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Statistiques : barres par tome, par plateforme, couverture.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, escapeHtml, on, plural, registerPage, state, visibleParts} from "./etat.js";

// ==================================================================================================================
// PAGE STATISTIQUES : barres par tome et par plateforme, onglet Couverture
// ==================================================================================================================
// Style d'un segment de barre : son fond, et un texte blanc, ou sombre et sans ombre sur une couleur claire.
// Exigence : NXV_GEN_REQ_025.
function segmentColors(color) {
    if (!/^#[0-9a-f]{6}$/i.test(color)) return `background: ${escapeHtml(color)}`;
    const [r, g, b] = [1, 3, 5].map(i => parseInt(color.slice(i, i + 2), 16) / 255).map(v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
    const light = 1.05 / (.2126 * r + .7152 * g + .0722 * b + .05) < 2.5;   // contraste avec le blanc
    return `background: ${color}${light ? "; color: #1c2330; text-shadow: none" : ""}`;
}

// Page Statistiques : part des exigences par tome, délégations par tome et par plateforme (données fournies par le
// serveur).
// Exigence : NXV_STAT_REQ_011.
function renderStats() {
    // Part des exigences dans chaque tome, donnée par le serveur : un segment chacun, à la couleur du tome.
    const share = state.reqDb.distribution ?? [];
    const pct = s => `${s.percent.toFixed(1).replace(".", ",")} %`;
    // Place du nom laissée vide (alignée sur les autres barres), puis la barre, puis le total.
    $("#tome-share").innerHTML = share.length ? `<span></span><div class="bar" role="img" aria-label="Répartition des exigences par tome">${share.map((s, i) => `<span data-share="distribution:${i}"
      style="flex: ${s.count} 0 0; ${segmentColors(s.color || "var(--muted)")}"
      title="${escapeHtml(s.tome)} : ${plural(s.count, "exigence")} (${pct(s)})">${escapeHtml(s.tome)}<small>${pct(s)}</small></span>`).join("")}</div>
    <span class="total">${share.reduce((n, s) => n + s.count, 0)}</span>` : `<p class="hint">Aucune exigence importée.</p>`;
    // Barres données par le serveur, une ligne chacune : délégation de chaque tome, tomes et IADT de chaque plateforme.
    const empty = `<p class="hint">Aucune exigence importée.</p>`;
    const reqDb = state.reqDb ?? {};
    // Chaque part garde son adresse dans ces données : un clic liste ses exigences (showShare).
    const addressed = list => (reqDb[list] ?? []).map((s, i) => ({...s, parts: s.parts.map((p, j) => ({...p, part: `${list}:${i}:${j}`}))}));
    const segment = p => `data-share="${p.part}"`;
    $("#plan-deleg").innerHTML = shareBars(addressed("delegation_shares").sort((a, b) => byName(a.name, b.name)), {segment}) || empty;
    $("#platform-tomes").innerHTML = shareBars(addressed("platform_shares"), {segment}) || empty;
    const iadtLabel = p => state.config?.iadt?.[p.label] ? `${p.label} (${state.config.iadt[p.label]})` : p.label;
    $("#platform-iadt").innerHTML = shareBars(addressed("iadt_shares"), {segment, label: iadtLabel}) || empty;
    $("#tome-iadt").innerHTML = shareBars(addressed("tome_iadt_shares"), {segment, label: iadtLabel}) || empty;
    // Couverture et état des tests : les camemberts par plateforme de la vérification, en barres ; un clic sur une part
    // liste ses exigences, comme sur un camembert.
    const fromCharts = list => (state.result?.[list] ?? []).map((c, i) => ({
        name: c.title.replace(/^(Plateforme|Tome) /, ""),
        total: c.parts.reduce((n, p) => n + p.count, 0),
        parts: c.parts.map((p, j) => ({...p, part: `${list}:${i}:${j}`}))
    }));
    const noFiches = `<p class="hint">Aucun fichier de résultats importé.</p>`;
    $("#fiches-tomes").innerHTML = shareBars(fromCharts("tome_charts"), {segment: p => `data-part="${p.part}"`}) || noFiches;
    $("#fiches-charts").innerHTML = shareBars(fromCharts("platform_charts"), {segment: p => `data-part="${p.part}"`}) || noFiches;
    $("#result-tomes").innerHTML = shareBars(fromCharts("result_tome_charts"), {segment: p => `data-part="${p.part}"`}) || noFiches;
    $("#result-charts").innerHTML = shareBars(fromCharts("result_charts"), {segment: p => `data-part="${p.part}"`}) || noFiches;
    renderCoverage();
}

// Onglet Couverture : les barres par tome de la plateforme choisie, par défaut la plateforme de niveau système (le
// choix n'est pas mémorisé). Le serveur donne une liste plate, chaque barre avec sa plateforme : le rang de la barre
// dans la liste sert à lister une part.
try {
    localStorage.removeItem("nexus-v-coverage-platform");   // choix mémorisé par la version précédente
} catch { /* stockage indisponible */
}

// Exigence : NXV_STAT_REQ_011.
function renderCoverage() {
    const all = state.result?.platform_tome_charts ?? [];
    const platforms = [...new Set(all.map(c => c.platform))];
    const $select = $("#coverage-platform");
    const system = state.config?.system_platform;
    const current = platforms.includes($select.value) ? $select.value : platforms.includes(system) ? system : platforms[0] ?? "";
    $select.innerHTML = platforms.map(p => `<option value="${escapeHtml(p)}">${escapeHtml(state.config?.platform_labels?.[p] ? `${p} (${state.config.platform_labels[p]})` : p)}</option>`).join("");
    $select.value = current;
    $select.hidden = !platforms.length;
    // Les qualifiées et les hors scope sont montrées ou masquées par shareBars (visibleParts).
    const rows = all.map((c, i) => ({c, i})).filter(({c}) => c.platform === current).map(({c, i}) => ({
        name: c.title.replace(/^Tome /, ""),
        total: c.parts.reduce((n, p) => n + p.count, 0),
        parts: c.parts.map((p, j) => ({...p, part: `platform_tome_charts:${i}:${j}`}))
    }));
    $("#coverage-tomes").innerHTML = shareBars(rows, {segment: p => `data-part="${p.part}"`}) || `<p class="hint">Aucun fichier de résultats importé.</p>`;
}

$("#coverage-platform").addEventListener("change", () => renderCoverage());

// Barres cumulées d'une vue de la page Statistiques, une ligne par élément [{name, total, parts: [{label, count,
// percent, color}]}] : nom, barre, total, puis la légende. `row` et `segment` donnent les attributs d'une barre et
// d'une part (clic), `label` le libellé d'une part dans la légende et l'info-bulle. Vide sans élément.
/**
 * @param {Object[]} rows
 * @param {{row?: function(Object): string, segment?: function(Object): string, label?: function(Object): string}} [options]
 */
function shareBars(rows, {row = () => "", segment = () => "", label = p => p.label} = {}) {
    // Qualifiées et hors scope masquées selon la configuration : le total et les pourcentages sur les parts montrées.
    rows = rows.map(s => {
        const parts = visibleParts(s.parts);
        return {...s, parts, total: parts.reduce((n, p) => n + p.count, 0)};
    }).filter(s => s.total);
    if (!rows.length) return "";
    const pctOf = p => `${Number(p.percent).toFixed(1).replace(".", ",")} %`;
    const colorOf = p => escapeHtml(p.color || "var(--muted)");
    // Légende dans l'ordre des parts dans les barres : chaque libellé à sa position moyenne (une part absente d'une barre,
    // comme PARTIALLY PASSED, ne passe pas en fin de légende).
    const positions = new Map();
    rows.forEach(s => s.parts.forEach((p, i) => {
        const e = positions.get(p.label) ?? {part: p, sum: 0, n: 0};
        e.sum += i / s.parts.length;
        e.n += 1;
        positions.set(p.label, e);
    }));
    const used = new Map([...positions.values()].sort((a, b) => a.sum / a.n - b.sum / b.n).map(e => [e.part.label, e.part]));
    return rows.map(s => `
      <span class="name" ${row(s)}>${escapeHtml(s.name)}</span>
      <div class="bar" ${row(s)} role="img" aria-label="${escapeHtml(s.name)}">${s.parts.map(p => `<span ${segment(p)} style="flex: ${p.count} 0 0; ${segmentColors(p.color || "var(--muted)")}" title="${escapeHtml(label(p))} : ${plural(p.count, "exigence")} (${pctOf(p)})">${p.percent >= 8 ? `${escapeHtml(p.label)} ${pctOf(p)}` : ""}</span>`).join("")}</div>
      <span class="total">${s.total}</span>`).join("") + `<div class="keys">${[...used.values()].map(p => `<span><i style="background: ${colorOf(p)}"></i>${escapeHtml(label(p))}</span>`).join("")}</div>`;
}

// Onglets de la page Statistiques : Tomes, Plateformes, Fiches, Résultats ou Couverture ; le dernier ouvert est mémorisé dans ce navigateur.
const STATS_TAB_KEY = "nexus-v-stats-tab";

function showStatsTab(tab) {
    for (const b of document.querySelectorAll("[data-stats-tab]")) {
        b.classList.toggle("active", b.dataset.statsTab === tab);
        b.setAttribute("aria-selected", String(b.dataset.statsTab === tab));
    }
    for (const p of document.querySelectorAll("[data-stats-panel]")) p.hidden = p.dataset.statsPanel !== tab;
    try {
        localStorage.setItem(STATS_TAB_KEY, tab);
    } catch { /* stockage indisponible */
    }
}

$("#stats-tabs").addEventListener("click", e => {
    const b = e.target.closest("[data-stats-tab]");
    if (b) showStatsTab(b.dataset.statsTab);
});
{
    const saved = (() => {
        try {
            return localStorage.getItem(STATS_TAB_KEY);
        } catch {
            return null;
        }
    })();
    showStatsTab(["platform", "fiches", "results", "coverage"].includes(saved) ? saved : "tome");
}

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
registerPage("statistiques", renderStats);
on("stats", renderStats);
