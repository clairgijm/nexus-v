/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Fenêtre de traçabilité d'une exigence et traits entre les colonnes.
// Exigence : NXV_CONC_REQ_047.
import {$, escapeHtml, severityLabel, state} from "./etat.js";
import {store} from "./serveur.js";

// ==================================================================================================================
// TRAÇABILITÉ D'UNE EXIGENCE : fenêtre et traits entre les colonnes
// ==================================================================================================================
// Traçabilité d'une exigence (calculée par le serveur) : trois colonnes de boîtes, puis les traits entre elles,
// d'après leur position une fois dessinées.
// Exigences : NXV_TRACE_REQ_020, NXV_SCHEMA_REQ_002, NXV_PROCESS_REQ_011, NXV_SCHEMA_REQ_004, NXV_SCHEMA_REQ_005.
async function openTrace(reqId) {
    let t;
    try {
        t = await store.getTrace(reqId);
    } catch (e) {
        // L'erreur dans la fenêtre elle-même : la zone de messages est sur la page Accueil, invisible d'ici.
        $("#trace-title").textContent = `Traçabilité de ${reqId}`;
        $("#trace-body").innerHTML = `<p class="cfg-status ko">Traçabilité indisponible : ${escapeHtml(e.message || String(e))}
      — si le serveur vient d'être mis à jour, le redémarrer, puis recharger la page (Ctrl+F5).</p>`;
        traceLinks = [];
        $("#trace-dialog").showModal();
        return;
    }
    const r = t.requirement;
    const result = v => v ? `<span class="tag ${v.toLowerCase().replace("_", "-")}">${v.replace("_", " ")}</span>` : "";
    const status = s => `<div>${escapeHtml(s.stage)} : <span class="tag ${{
        ok: "passed", ko: "failed", test: "failed", err: "failed", stale: "failed"
    }[s.status] ?? "not-run"}">${escapeHtml(s.label)}</span></div>`;
    // Qualifiée ou hors scope (fait technique compris) : plus attendue dans les STDHL ni les fiches. Sa boîte est orange,
    // et un test demandé absent des fiches est orange (non attendu) au lieu de rouge.
    const ended = ["qualified", "out_of_scope"].includes(r.validation);
    const reqBox = `<div class="tr-node req ${ended ? "ended" : ""}" data-node="req"><div class="mono">${escapeHtml(r.id)}</div>
      <div>${escapeHtml(r.title ?? "")}</div>
      <div class="hint">Tome ${escapeHtml(r.tome ?? "")} — IADT ${escapeHtml(r.iadt || "—")}${state.config.use_moc === false ? "" : `, ${escapeHtml(r.moc || "MOC —")}`},
        délégation ${escapeHtml(r.delegation || "—")}, ${escapeHtml(state.reqDb.validation_states?.[r.validation] ?? r.validation ?? "")}${r.is_key ? ", clé" : ""}${r.is_special ? ", spéciale" : ""}</div>
      <div style="margin-top: 4px">${t.statuses.filter(s => s.stage !== "Plan d'acceptation").map(status).join("")}</div></div>`;
    const stdhlBox = s => `<div class="tr-node ${s.found ? "" : ended ? "ended" : "missing"}" data-node="${s.key}">
      <div class="mono">${escapeHtml(s.test || "(sans test)")}</div><div class="hint">${escapeHtml(s.document)}</div>
      ${s.found ? "" : `<div class="hint">${s.test ? "absent des résultats" : "aucun test demandé"}${ended ? " — non attendu, exigence " + (r.validation === "qualified" ? "qualifiée" : "hors scope") : ""}</div>`}</div>`;
    // Une fiche Robot qui cite l'exigence : son test et les test cases qui la citent ; bord rouge quand aucun fichier
    // de résultats n'a ce test. Un test demandé par le STDHL dont aucune fiche Robot ne cite l'exigence : bord rouge.
    const robotBox = x => x.absent ? `<div class="tr-node ${ended ? "ended" : "missing"}" data-node="${x.key}">
      <div class="mono">${escapeHtml(x.test)}</div><div class="hint">aucune fiche Robot de ce test ne cite l'exigence</div></div>`
      : `<div class="tr-node ${x.found ? "" : ended ? "ended" : "missing"}" data-node="${x.key}">
      <div class="mono">${escapeHtml(x.test)}</div><div class="hint">${escapeHtml(x.document)}</div>
      ${x.test_cases ? `<div class="hint">test cases : ${escapeHtml(x.test_cases)}</div>` : ""}
      ${x.found ? "" : `<div class="hint">absent des fichiers de résultats</div>`}</div>`;
    const caseBox = c => `<div class="tr-node ${c.delegated ? "" : "other"} ${String(c.result ?? "").toUpperCase() === "FAILED" ? "failed" : ""}" data-node="${c.key}"
      title="${c.delegated ? "" : "plateforme autre que celle de délégation : ne compte pas pour la couverture"}">
      <div class="mono">${escapeHtml(c.test || "(sans test)")}</div>
      ${c.test_case ? `<div>${escapeHtml(c.test_case)} ${result(c.result)}</div>` : ""}
      <div class="hint">${escapeHtml(c.platform || "plateforme inconnue")} — ${escapeHtml(c.file)}${c.delegated ? "" : " — autre plateforme, non comptée"}</div></div>`;
    // Le plan d'acceptation qui la cite (traçabilité gardée à son import) et ses lignes dans le document.
    const planBox = p => `<div class="tr-node ${p.stale ? "missing" : ""}" data-node="${p.key}"
      title="${p.stale ? "les exigences du tome ont changé depuis son import : plan à réimporter" : ""}">
      <div class="mono">${escapeHtml(p.document)}</div><div class="hint">${escapeHtml(p.places)}</div>
      ${p.stale ? `<div class="hint">plan à réimporter</div>` : ""}</div>`;
    // Un fait technique tient lieu de test : une exigence à qualifier qui en a un est hors scope (qualifiée, elle le
    // reste). Ses boîtes vont dans la colonne des tests, reliées à l'exigence à laquelle il est associé.
    const ftBox = (f, k) => `<div class="tr-node ft" data-node="ft${k}" title="${escapeHtml(f.description)}">
      <div class="mono">${escapeHtml(f.number)} <span class="tag ft-tag">FT</span> ${severityLabel(f)}</div>
      <div>${escapeHtml(f.description)}</div></div>`;
    const links = [...t.links, ...t.faits.map((f, k) => ["req", `ft${k}`])];
    const column = (title, boxes, empty) => `<div class="tr-col"><h3>${title}</h3>${boxes || `<div class="tr-empty">${empty}</div>`}</div>`;
    const columns = [column("Exigence", reqBox)];
    if (t.use_plan) columns.push(column("Plan d'acceptation", (t.plans ?? []).map(planBox).join(""), "aucun plan ne la cite"));
    if (t.use_stdhl) columns.push(column("STDHL", t.stdhl.map(stdhlBox).join(""), "aucun STDHL ne la cite"));
    if (t.use_robot) columns.push(column("Robot", (t.robot ?? []).map(robotBox).join(""), "aucune fiche Robot ne la cite"));
    columns.push(column(t.faits.length ? "Test cases (fiches) et faits techniques" : "Test cases (fiches)", t.cases.map(caseBox).join("") + t.faits.map(ftBox).join(""), "aucune fiche ne la cite"));
    $("#trace-title").textContent = `Traçabilité de ${r.id}`;
    $("#trace-body").innerHTML = `<div class="tr-grid" style="grid-template-columns: repeat(${columns.length}, minmax(${columns.length > 4 ? 160 : 200}px, 1fr))">
      <svg class="tr-links" aria-hidden="true"></svg>${columns.join("")}</div>`;
    $("#trace-dialog").showModal();
    drawTraceLinks(links);
}

// Un trait par lien, du bord droit d'une boîte au bord gauche de l'autre.
let traceLinks = [];

function drawTraceLinks(links) {
    traceLinks = links;
    const grid = $("#trace-body .tr-grid");
    if (!grid) return;
    const origin = grid.getBoundingClientRect();
    const box = key => grid.querySelector(`[data-node="${key}"]`)?.getBoundingClientRect();
    grid.querySelector(".tr-links").innerHTML = links.map(([from, to]) => {
        const a = box(from), b = box(to);
        if (!a || !b) return "";
        const x1 = a.right - origin.left, y1 = a.top + a.height / 2 - origin.top;
        const x2 = b.left - origin.left, y2 = b.top + b.height / 2 - origin.top;
        const bend = Math.max(30, (x2 - x1) / 2);
        return `<path d="M${x1},${y1} C${x1 + bend},${y1} ${x2 - bend},${y2} ${x2},${y2}"/>`;
    }).join("");
}

$("#trace-close").addEventListener("click", () => $("#trace-dialog").close());
// Partout où un numéro d'exigence est un bouton data-req-trace (traceLink), un clic ouvre sa traçabilité, au-dessus
// d'une éventuelle fenêtre déjà ouverte. Le numéro est la valeur de l'attribut, sinon celui de la ligne (data-req).
document.addEventListener("click", e => {
    const button = e.target.closest("[data-req-trace]");
    if (!button) return;
    const id = button.dataset.reqTrace || button.closest("tr[data-req]")?.dataset.req;
    if (!id) return;
    // Une erreur imprévue s'affiche dans la fenêtre, plutôt que rien.
    openTrace(id).catch(err => {
        $("#trace-body").innerHTML = `<p class="cfg-status ko">Schéma impossible à dessiner : ${escapeHtml(err.message || String(err))}</p>`;
        if (!$("#trace-dialog").open) $("#trace-dialog").showModal();
    });
});
// La fenêtre change de taille : les boîtes bougent, les traits sont redessinés.
window.addEventListener("resize", () => {
    if ($("#trace-dialog").open) drawTraceLinks(traceLinks);
});
