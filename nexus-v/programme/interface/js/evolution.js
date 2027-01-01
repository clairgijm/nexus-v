/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Évolution : relevés, tuiles, courbes.
// Exigence : NXV_CONC_REQ_047.
import {$, chartPalette, escapeHtml, frDate, pctOf, plural, state} from "./etat.js";
import {savePageSettings, store} from "./serveur.js";
import {TableFilters} from "./tableaux.js";

// ==================================================================================================================
// PAGE ÉVOLUTION : relevés, tuiles, courbes, barres des résultats
// ==================================================================================================================
// Évolution : relevés des statistiques de la plateforme de niveau système, enregistrés depuis la page d'accueil et
// montrés dans le temps
let releves = [];                 // du plus ancien au plus récent, tels que donnés par le serveur
// Courbes masquées (nom de tome, ou TOTAL_SERIES), d'après la configuration (evolution_hidden_tomes) : lues à chaque
// dessin de la page.
let hiddenSeries = new Set();
const TOTAL_SERIES = "*", TOTAL_NAME = "Ensemble des tomes";   // « * » : nom de la courbe dans config.json
// Couleurs des tomes sans couleur dans le référentiel (tome retiré depuis le relevé, par exemple).
// Exigences : NXV_CONF_REQ_009, NXV_CONF_REQ_023.
const seriesColor = i => chartPalette()[i % chartPalette().length];
const pctText = v => `${v.toFixed(1).replace(".", ",")} %`;

// Résultats des tests d'un relevé, de bas en haut du graphique : colonne de releves_tomes, libellé, couleur (celles de
// l'onglet Couverture des statistiques).
const RESULT_PARTS = [["passed", "PASSED", "var(--st-passed)"], ["partial", "PARTIALLY PASSED", "var(--st-partially-passed)"], ["failed", "FAILED", "var(--st-failed)"], ["not_run", "NOT RUN", "var(--st-todo)"], ["not_covered", "Non couverte", "var(--st-incomplete)"]];
// Parts dessinées dans les barres : la part non couverte ne l'est pas ; le vide au-dessus de la barre, jusqu'à 100 %,
// montre les exigences qu'aucune fiche ne cite encore (leur nombre reste dans le survol).
const BAR_PARTS = RESULT_PARTS.filter(([key]) => key !== "not_covered");
// Résultats d'un relevé, sommés sur les tomes choisis (null : tous les tomes) : {passed, …, total}, ou null quand le
// relevé n'a pas de résultats (enregistré avant qu'ils soient relevés) ou aucun de ces tomes.
function releveResults(r, tomes) {
    const rows = r.tomes.filter(t => !tomes || tomes.has(t.tome));
    if (!rows.length || rows.some(t => t.passed == null)) return null;
    const sums = Object.fromEntries(RESULT_PARTS.map(([key]) => [key, rows.reduce((n, t) => n + t[key], 0)]));
    sums.total = RESULT_PARTS.reduce((n, [key]) => n + sums[key], 0);
    return sums.total ? sums : null;
}

// Barres verticales empilées des résultats des tests : pour chaque relevé, un groupe d'une barre par courbe choisie
// (l'ensemble des tomes, puis chaque tome coché), en % des exigences à qualifier : PASSED en bas, puis PARTIALLY
// PASSED, FAILED et NOT RUN (BAR_PARTS) : la barre monte jusqu'à la part couverte par les fiches, le reste jusqu'à
// 100 % est la part non couverte. Un trait sous chaque barre porte la couleur de son tome dans
// la légende. groups : [{date, bars: [{name, color, values}]}], values comme releveResults (null : pas de barre) ; le
// survol d'une barre donne ses chiffres.
function resultsChart(groups) {
    const n = Math.max(1, ...groups.map(g => g.bars.length));
    const W = 1100, H = 280, L = 46, R = 16, T = 12, B = 36;
    const y = v => T + (1 - v / 100) * (H - T - B);
    const slot = (W - L - R) / groups.length;               // largeur d'un groupe
    const bw = Math.max(1.5, Math.min(40, slot * 0.82 / n));  // largeur d'une barre
    let svg = "";
    for (let v = 0; v <= 100; v += 25) {
        svg += `<line class="grid" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/><text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v} %</text>`;
    }
    // Dates sous les groupes, espacées d'au moins 90 px ; la dernière toujours (à la place de la précédente si trop près).
    const labelled = [];
    groups.forEach((g, i) => {
        const cx = L + slot * (i + 0.5),
            prev = labelled.length ? L + slot * (labelled[labelled.length - 1] + 0.5) : -Infinity;
        if (cx - prev >= 90) labelled.push(i); else if (i === groups.length - 1) labelled[labelled.length - 1] = i;
    });
    for (const i of labelled) {
        svg += `<text x="${(L + slot * (i + 0.5)).toFixed(1)}" y="${H - 6}" text-anchor="middle">${frDate(groups[i].date)}</text>`;
    }
    groups.forEach(({date, bars}, i) => {
        const cx = L + slot * (i + 0.5), start = cx - bw * bars.length / 2;
        bars.forEach(({name, color, values: v}, j) => {
            if (!v) return;
            const left = start + j * bw;
            const tip = `${frDate(date)} · ${name} — ${plural(v.total, "exigence")} à qualifier\n` + RESULT_PARTS.map(([key, label]) => `${label} : ${v[key]} (${pctText(100 * v[key] / v.total)})`).join("\n");
            let low = 0;
            svg += `<g class="bar"><title>${escapeHtml(tip)}</title>` + BAR_PARTS.map(([key, , c]) => {
                const high = low + 100 * v[key] / v.total;
                const rect = `<rect x="${left.toFixed(1)}" y="${y(high).toFixed(1)}" width="${bw.toFixed(1)}" height="${Math.max(0, y(low) - y(high)).toFixed(1)}" style="fill: ${c}"/>`;
                low = high;
                return rect;
            }).join("") + `<rect class="tome-mark" x="${left.toFixed(1)}" y="${(y(0) + 2).toFixed(1)}" width="${bw.toFixed(1)}" height="4" style="fill: ${color}"/></g>`;
        });
    });
    return `<svg class="line-chart" viewBox="0 0 ${W} ${H}" role="img">${svg}</svg>`;
}

// Enregistre le relevé du jour (bouton de la page d'accueil) ; le serveur le calcule sur toute la base.
// Exigences : NXV_EVOL_REQ_001, NXV_EVOL_REQ_002.
export async function saveReleve() {
    const $status = $("#releve-status");
    $status.className = "cfg-status";
    $status.textContent = "Enregistrement…";
    try {
        const {releve, replaced} = await store.saveReleve();
        $status.className = "cfg-status ok";
        $status.textContent = `Statistiques de ${releve.platform} enregistrées pour le ${frDate(releve.date)}` + (replaced ? " (relevé du jour remplacé)." : ".");
    } catch (e) {
        $status.className = "cfg-status ko";
        $status.textContent = e.message || String(e);
    }
}

export async function loadReleves() {
    const $msg = $("#evolution-msg");
    try {
        releves = (await store.getReleves()).releves ?? [];
        // Couverture par les fiches de la page : les exigences citées par une fiche de la plateforme, celles à qui il
        // manque un test demandé (PARTIALLY PASSED) comprises, soit les exigences à qualifier moins les non couvertes ;
        // un relevé sans résultats garde sa couverture stricte (fiches : tous les tests demandés trouvés).
        for (const r of releves) for (const t of r.tomes) t.covered = t.not_covered == null ? t.fiches : t.expected - t.not_covered;
        $msg.hidden = true;
    } catch (e) {
        releves = [];
        $msg.textContent = "Relevés indisponibles : " + (e.message || e);
        $msg.hidden = false;
    }
    renderEvolution();
}

// Totaux d'un relevé, tous tomes : exigences, à qualifier, citées par un STDHL, couvertes par les fiches Robot,
// couvertes par les fichiers de résultats (strictement, puis test manquant compris : covered, voir loadReleves).
const releveTotals = r => r.tomes.reduce((t, x) => ({
    requirements: t.requirements + x.requirements,
    expected: t.expected + x.expected,
    stdhl: t.stdhl + x.stdhl,
    robot: t.robot + (x.robot ?? 0),
    fiches: t.fiches + x.fiches,
    covered: t.covered + x.covered
}), {requirements: 0, expected: 0, stdhl: 0, robot: 0, fiches: 0, covered: 0});

// Un pas de graduation lisible (1, 2 ou 5 × 10ⁿ), au moins 1 : les nombres comptés sont entiers.
function niceStep(raw) {
    const power = 10 ** Math.floor(Math.log10(Math.max(raw, 1)));
    const f = raw / power;
    return Math.max(1, (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * power);
}

// Courbes dans le temps, en SVG : l'axe horizontal suit les dates (un relevé espacé de trois mois est loin du
// précédent), l'axe vertical va de 0 à 100 % ou au plus grand nombre. series : [{key, name, color, total, points:
// [{v, tip} ou null par relevé]}] ; une valeur absente coupe la courbe. Chaque point a son info-bulle.
// Exigence : NXV_EVOL_REQ_007.
function lineChart(dates, series, {percent = false, width = 640} = {}) {
    const W = width, H = 250, L = 46, R = 16, T = 12, B = 30;
    const times = dates.map(d => Date.parse(d + "T00:00:00"));
    const t0 = Math.min(...times), t1 = Math.max(...times);
    const x = t => t1 === t0 ? (L + W - R) / 2 : L + (t - t0) / (t1 - t0) * (W - L - R);
    const shown = series.filter(s => !hiddenSeries.has(s.key));
    const values = shown.flatMap(s => s.points.filter(Boolean).map(p => p.v));
    let max = 100, step = 25;
    if (!percent) {
        step = niceStep(Math.max(...values, 1) / 4);
        max = Math.max(step, Math.ceil(Math.max(...values, 1) / step) * step);
    }
    const y = v => T + (1 - v / max) * (H - T - B);
    let svg = "";
    for (let v = 0; v <= max + 1e-9; v += step) {
        svg += `<line class="grid" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/>` + `<text x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${percent ? `${v} %` : v}</text>`;
    }
    // Dates de l'axe : la première, la dernière, et entre elles celles qui ne chevauchent pas leur voisine.
    const GAP = 100;   // en unités du dessin : une date centrée ne touche pas la dernière, alignée à droite
    const labelled = [];
    dates.forEach((d, i) => {
        const at = x(times[i]);
        if (!labelled.length || at - x(times[labelled[labelled.length - 1]]) >= GAP) labelled.push(i); else if (i === dates.length - 1 && labelled.length > 1) labelled[labelled.length - 1] = i;
    });
    for (const i of labelled) {
        const anchor = dates.length === 1 ? "middle" : i === 0 ? "start" : i === dates.length - 1 ? "end" : "middle";
        svg += `<text x="${x(times[i])}" y="${H - 8}" text-anchor="${anchor}">${frDate(dates[i])}</text>`;
    }
    // L'ensemble des tomes en dernier : par-dessus les autres courbes.
    for (const s of [...shown].sort((a, b) => !!a.total - !!b.total)) {
        let d = "", pen = "M";
        s.points.forEach((p, i) => {
            if (!p) {
                pen = "M";
                return;
            }
            d += `${pen}${x(times[i]).toFixed(1)},${y(p.v).toFixed(1)} `;
            pen = "L";
        });
        svg += `<path class="serie${s.total ? " total" : ""}" d="${d}" style="stroke: ${escapeHtml(s.color)}"/>`;
        s.points.forEach((p, i) => {
            if (p) svg += `<circle cx="${x(times[i])}" cy="${y(p.v)}" r="${s.total ? 5 : 3.5}" style="fill: ${escapeHtml(s.color)}"><title>${escapeHtml(`${s.name} — ${frDate(dates[i])} : ${p.tip}`)}</title></circle>`;
        });
    }
    return `<svg class="line-chart" viewBox="0 0 ${W} ${H}" role="img">${svg}</svg>`;
}

// Filtres du tableau des relevés : valeurs sous Release et Plateforme, recherche sous Date ; ses colonnes sont données
// à chaque dessin.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const evolutionFilters = new TableFilters({
    table: "#evolution-table", popup: "evolution-col-filter", counter: "#evolution-filter-count", columns: [],
    nouns: ["relevé affiché", "relevés affichés"], render: () => renderEvolution()
});

// Page Évolution : tuiles du dernier relevé (avec l'écart au précédent), courbes de couverture par tome, courbes des
// fichiers de résultats (tests) et des test cases, puis la liste des relevés.
// Exigences : NXV_EVOL_REQ_003, NXV_EVOL_REQ_004.
function renderEvolution() {
    const $body = $("#evolution-body"), $hint = $("#evolution-hint"), config = state.config ?? {};
    hiddenSeries = new Set(config.evolution_hidden_tomes ?? []);
    // Le titre nomme la plateforme suivie : celle de niveau système, sinon celle du dernier relevé.
    const followed = config.system_platform || releves[releves.length - 1]?.platform || "";
    // Le texte seul : l'icône de la page, placée devant, reste.
    const $title = $("#evolution-title");
    $title.replaceChildren(...$title.querySelectorAll(".page-icon"), `Évolution de la couverture${followed ? ` · plateforme ${followed}` : ""}`);
    // Réglages de la page, d'après la configuration.
    $("#evolution-toolbar").hidden = !releves.length;
    $("#evolution-months").value = String(config.evolution_months ?? 0);
    // L'interrupteur d'un graphique du STDHL ou des fiches Robot n'est montré que si son étape est retenue.
    const steps = {evolution_show_stdhl: "process_stdhl", evolution_show_fiches: "process_robot",
        evolution_show_tests: "process_robot", evolution_show_test_cases: "process_robot"};
    for (const box of document.querySelectorAll("[data-evo-show]")) {
        box.checked = config[box.dataset.evoShow] !== false;
        box.closest("label").hidden = steps[box.dataset.evoShow] in config && !config[steps[box.dataset.evoShow]];
    }
    if (!releves.length) {
        $body.hidden = true;
        $hint.textContent = "Aucun relevé : enregistrer les statistiques depuis la page d'accueil (bouton « Enregistrer les statistiques »).";
        return;
    }
    // Période montrée : les relevés des N derniers mois, comptés depuis aujourd'hui (0 : tous).
    const months = Number(config.evolution_months) || 0;
    const since = new Date();
    since.setMonth(since.getMonth() - months);
    const from = `${since.getFullYear()}-${String(since.getMonth() + 1).padStart(2, "0")}-${String(since.getDate()).padStart(2, "0")}`;
    const releves_ = months ? releves.filter(r => r.date >= from) : releves;
    if (!releves_.length) {
        $body.hidden = true;
        $hint.textContent = `Aucun relevé sur la période choisie : le dernier date du ${frDate(releves[releves.length - 1].date)}.`;
        return;
    }
    return renderEvolutionOf(releves_, releves.length);
}

// La page Évolution pour les relevés de la période choisie (`total` : tous les relevés de la base).
// Exigences : NXV_EVOL_REQ_003, NXV_PROCESS_REQ_011.
function renderEvolutionOf(releves, total) {
    const $body = $("#evolution-body"), $hint = $("#evolution-hint"), config = state.config ?? {};
    $body.hidden = false;
    const last = releves[releves.length - 1], previous = releves[releves.length - 2];
    const platforms = [...new Set(releves.map(r => r.platform))];
    $hint.textContent = `${plural(releves.length, "relevé")}${releves.length < total ? ` sur ${total}` : ""} de la plateforme ${platforms.join(", ")}, du ${frDate(releves[0].date)} au ${frDate(last.date)}. `;
    const dates = releves.map(r => r.date);
    // Les graphiques du STDHL et des fiches Robot suivent le processus retenu aujourd'hui, pas celui des relevés.
    const withStdhl = Boolean(config.process_stdhl) && releves.some(r => r.stdhl);
    // La couverture par les fiches Robot remplace celle par les fichiers de résultats : seulement les relevés faits avec
    // l'étape Robot retenue (r.robot) en ont une.
    const robotKept = Boolean(config.process_robot);
    const withRobot = robotKept && releves.some(r => r.robot);

    // Tuiles : le dernier relevé, et l'écart au précédent.
    const now = releveTotals(last), before = previous && releveTotals(previous);
    const delta = (a, b, points) => {
        if (b == null || a == null) return "";
        const diff = a - b;
        const text = points ? `${diff >= 0 ? "+" : "−"}${Math.abs(diff).toFixed(1).replace(".", ",")} pt` : `${diff >= 0 ? "+" : "−"}${Math.abs(diff)}`;
        return `<span class="delta ${diff > 0 ? "up" : diff < 0 ? "down" : ""}">${text} depuis le ${frDate(previous.date)}</span>`;
    };
    const tile = (label, value, extra = "") => `<div class="tile"><div class="lbl">${label}</div><div class="val">${value}</div>${extra}</div>`;
    const tiles = [tile(`Exigences de ${escapeHtml(last.platform)}`, now.requirements, `<span class="delta">dont ${now.expected} à qualifier</span>${delta(now.requirements, before?.requirements)}`), withStdhl && tile("Couverture STDHL", pctOf(now.stdhl, now.expected) == null ? "—" : pctText(pctOf(now.stdhl, now.expected)), delta(pctOf(now.stdhl, now.expected), before && pctOf(before.stdhl, before.expected), true)), withRobot && tile("Couverture Robot", !last.robot || pctOf(now.robot, now.expected) == null ? "—" : pctText(pctOf(now.robot, now.expected)), last.robot && previous?.robot ? delta(pctOf(now.robot, now.expected), pctOf(before.robot, before.expected), true) : ""), (() => {   // part des exigences à qualifier dont tous les tests sont passés (relevés avec résultats)
        const now_ = releveResults(last, null), before_ = previous && releveResults(previous, null);
        if (!now_) return null;
        return tile("Tests PASSED", pctText(100 * now_.passed / now_.total), `<span class="delta">${now_.passed} exigences sur ${now_.total}</span>` + delta(100 * now_.passed / now_.total, before_ ? 100 * before_.passed / before_.total : null, true));
    })(), robotKept && tile("Fiches Robot (tests)", last.tests, delta(last.tests, previous?.tests)), robotKept && tile("Test cases", last.test_cases, delta(last.test_cases, previous?.test_cases)),].filter(Boolean);
    $("#evolution-tiles").style.gridTemplateColumns = `repeat(${tiles.length}, 1fr)`;
    $("#evolution-tiles").innerHTML = tiles.join("");

    // Courbes par tome : les tomes du dernier relevé d'abord, dans son ordre, puis ceux des relevés plus anciens.
    const tomes = [...new Set([...last.tomes, ...releves.flatMap(r => r.tomes)].map(t => t.tome))];
    const known = Object.fromEntries((state.reqDb?.distribution ?? []).map(d => [d.tome, d.color]));
    const colorOf = (tome, i) => known[tome] || seriesColor(i);
    const tomeSeries = kind => [{
        key: TOTAL_SERIES, name: TOTAL_NAME, color: "var(--text)", total: true, points: releves.map(r => {
            const t = releveTotals(r), v = pctOf(t[kind], t.expected);
            return v == null || !r[kind] ? null : {
                v, tip: `${pctText(v)} (${t[kind]} / ${plural(t.expected, "exigence")} à qualifier)`
            };
        })
    }, ...tomes.map((tome, i) => ({
        key: tome, name: `Tome ${tome}`, color: colorOf(tome, i), points: releves.map(r => {
            const t = r.tomes.find(x => x.tome === tome), v = t && pctOf(t[kind], t.expected);
            return v == null || !r[kind] ? null : {
                v, tip: `${pctText(v)} (${t[kind]} / ${plural(t.expected, "exigence")} à qualifier)`
            };
        })
    })),];
    $("#evolution-keys").innerHTML = [{
        key: TOTAL_SERIES,
        name: TOTAL_NAME,
        color: "var(--text)"
    }, ...tomes.map((tome, i) => ({key: tome, name: tome, color: colorOf(tome, i)}))]
        .map(s => `<span data-series="${escapeHtml(s.key)}" class="${hiddenSeries.has(s.key) ? "off" : ""}" title="Montrer ou masquer cette courbe"><i style="background: ${escapeHtml(s.color)}"></i>${escapeHtml(s.name)}</span>`).join("");
    // Graphiques montrés (configuration) ; ceux du STDHL et des fiches Robot seulement si leur étape est retenue. Deux
    // colonnes par rangée : un graphique seul garde la même taille ; une rangée vide est masquée.
    const shown = {
        evolution_show_results: config.evolution_show_results !== false,
        evolution_show_stdhl: withStdhl && config.evolution_show_stdhl !== false,
        evolution_show_fiches: withRobot && config.evolution_show_fiches !== false,   // couverture Robot
        evolution_show_tests: robotKept && config.evolution_show_tests !== false,
        evolution_show_test_cases: robotKept && config.evolution_show_test_cases !== false
    };
    for (const box of document.querySelectorAll("[data-evo-box]")) box.hidden = !shown[box.dataset.evoBox];
    for (const grid of document.querySelectorAll("#evolution-body .evo-grid")) {
        const n = [...grid.children].filter(c => !c.hidden).length;
        grid.hidden = !n;
        grid.style.gridTemplateColumns = "repeat(2, minmax(0, 1fr))";   // .wide : sur les deux colonnes
    }
    $("#evolution-keys").hidden = !shown.evolution_show_stdhl && !shown.evolution_show_fiches && !shown.evolution_show_results;
    if (shown.evolution_show_stdhl) $("#evolution-stdhl").innerHTML = lineChart(dates, tomeSeries("stdhl"), {percent: true});
    if (shown.evolution_show_fiches) $("#evolution-fiches").innerHTML = lineChart(dates, tomeSeries("robot"), {percent: true});

    // Fiches Robot (une fiche est un test) et leurs test cases, la référence de la couverture (les relevés plus
    // anciens comptaient ceux des fichiers de résultats) : une courbe chacun, à sa propre échelle. Le nombre de fichiers XML
    // (champ fiches du relevé) n'est pas montré ; les résultats des tests restent ceux des fichiers de résultats.
    const count = (field, name) => lineChart(dates, [{
        key: `count:${field}`,
        name,
        color: "var(--brand-dark)",
        points: releves.map(r => ({v: r[field], tip: String(r[field])}))
    }]);
    if (shown.evolution_show_tests) $("#evolution-count-tests").innerHTML = count("tests", "Fiches Robot (tests)");
    if (shown.evolution_show_test_cases) $("#evolution-count-cases").innerHTML = count("test_cases", "Test cases");

    // Résultats des tests des relevés de la période : pour chacun, une barre par courbe montrée dans la légende des
    // courbes par tome (l'ensemble des tomes, puis chaque tome coché), dans l'ordre de la légende.
    if (shown.evolution_show_results) {
        const picked = [{key: TOTAL_SERIES, name: TOTAL_NAME, color: "var(--text)"}, ...tomes.map((tome, i) => ({
            key: tome, name: `tome ${tome}`, color: colorOf(tome, i)
        }))].filter(c => !hiddenSeries.has(c.key));
        const groups = releves.map(r => ({
            date: r.date, bars: picked.map(c => ({
                name: c.name, color: c.color, values: releveResults(r, c.key === TOTAL_SERIES ? null : new Set([c.key]))
            }))
        }));
        $("#evolution-results-scope").textContent = picked.length ? `· ${picked.length === 1 ? picked[0].name : plural(picked.length, "barre") + " par relevé"}` : "";
        $("#evolution-results").innerHTML = groups.some(g => g.bars.some(b => b.values)) ? resultsChart(groups) : `<p class="hint">${picked.length ? "Aucun relevé de la période n'a les résultats des tests : enregistrer un nouveau relevé." : "Aucune courbe n'est montrée : en cocher une dans la légende."}</p>`;
        $("#evolution-result-keys").innerHTML = BAR_PARTS.map(([, label, color]) => `<span><i style="background: ${color}"></i>${escapeHtml(label)}</span>`).join("");
    }

    // Les relevés, le plus récent d'abord ; les colonnes de couverture et des fiches Robot selon les imports.
    const cell = v => `<td class="num">${v}</td>`;
    const num = (key, label) => ({key, label, cls: "num", filter: ""});
    evolutionFilters.columns = [
        {key: "date", label: "Date", filter: "search", text: r => frDate(r.date)}, {key: "time", label: "Heure", filter: ""},
        {key: "release", label: "Release", filter: "values", text: r => r.release},
        {key: "platform", label: "Plateforme", filter: "values", text: r => r.platform},
        num("requirements", "Exigences"), num("expected", "À qualifier"),
        ...withStdhl ? [num("stdhl", "Couverture STDHL")] : [], ...withRobot ? [num("robot", "Couverture Robot")] : [],
        num("passed", "PASSED"), ...robotKept ? [num("tests", "Fiches Robot (tests)"), num("test_cases", "Test cases")] : []
    ];
    const rows = evolutionFilters.apply([...releves].reverse());
    evolutionFilters.draw(rows.map(r => {
        const t = releveTotals(r), s = pctOf(t.stdhl, t.expected), b = pctOf(t.robot, t.expected);
        return `<tr><td>${frDate(r.date)}</td><td>${escapeHtml(r.time)}</td><td>${escapeHtml(r.release)}</td><td>${escapeHtml(r.platform)}</td>
        ${cell(t.requirements)}${cell(t.expected)}${withStdhl ? cell(r.stdhl && s != null ? pctText(s) : "—") : ""}
        ${withRobot ? cell(r.robot && b != null ? pctText(b) : "—") : ""}${cell((v => v ? pctText(100 * v.passed / v.total) : "—")(releveResults(r, null)))}${robotKept ? cell(r.tests) + cell(r.test_cases) : ""}
        <td class="actions"><button class="small danger" data-releve-delete="${r.id}" data-date="${escapeHtml(r.date)}">Supprimer</button></td></tr>`;
    }).join("") || `<tr><td colspan="${evolutionFilters.columns.length + 1}" class="empty">Aucun relevé ne correspond aux filtres.</td></tr>`,
    {actions: true, key: `${withStdhl} ${withRobot} ${robotKept}`});
}

// Exigences : NXV_EVOL_REQ_004, NXV_EVOL_REQ_006.
function saveEvolution(values) {
    const saved = savePageSettings(values, $("#evolution-status"));
    renderEvolution();
    return saved;
}

// Légende des courbes : un clic montre ou masque la courbe d'un tome, dans les deux graphiques de couverture.
$("#evolution-keys").addEventListener("click", e => {
    const key = e.target.closest("[data-series]")?.dataset.series;
    if (key == null) return;
    const hidden = new Set(state.config?.evolution_hidden_tomes ?? []);
    if (hidden.has(key)) hidden.delete(key); else hidden.add(key);
    saveEvolution({evolution_hidden_tomes: [...hidden]});
});
$("#evolution-months").addEventListener("change", e => saveEvolution({evolution_months: Number(e.target.value)}));
$("#evolution-toolbar").addEventListener("change", e => {
    const name = e.target.dataset.evoShow;
    if (name) saveEvolution({[name]: e.target.checked});
});
// Exigence : NXV_EVOL_REQ_008.
$("#evolution-table").addEventListener("click", async e => {
    const button = e.target.closest("[data-releve-delete]");
    if (!button) return;
    if (!confirm(`Supprimer le relevé du ${frDate(button.dataset.date)} ? Il ne pourra pas être retrouvé.`)) return;
    try {
        await store.removeReleve(button.dataset.releveDelete);
    } catch (err) {
        $("#evolution-msg").textContent = "Suppression refusée : " + (err.message || err);
        $("#evolution-msg").hidden = false;
    }
    await loadReleves();
});
