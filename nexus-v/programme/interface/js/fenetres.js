/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Fenêtres d'import (tome, feuille, plateforme, différences, conflits), nouveaux référentiels, rapports, liste
// d'exigences.
// Exigence : NXV_CONC_REQ_047.
import {$, byName, emit, escapeHtml, fold, justifsUsed, plural, resultTag, selectedReleases, severityLabel, shownFaits,
    SLOT_NAMES, sortedNames, STAGE_NAMES, state, traceLink} from "./etat.js";
import {store} from "./serveur.js";
import {isPlatform, refresh, renderReleasePicker} from "./chargement.js";
import {TableFilters} from "./tableaux.js";
/** @typedef {import("./serveur.js").FileAnalysis} FileAnalysis */

// Info-bulle d'un statut PARTIEL : les tests demandés par le STDHL et ceux trouvés, dans les fiches Robot (étape
// Robot) ou dans les fichiers de résultats.
export const testsTitle = (r, status, stage) => status !== "test" ? "" : stage === STAGE_NAMES.robot
    ? `title="${escapeHtml(`Tests demandés par le STDHL : ${r.tests_asked.join(", ")} — sans fiche Robot qui la cite : ${(r.tests_uncoded ?? []).join(", ")}` + ((r.tests_coded ?? []).length ? ` — fiches Robot : ${r.tests_coded.join(", ")}` : ""))}"`
    : `title="${escapeHtml(`Tests demandés par le STDHL : ${r.tests_asked.join(", ")} — manquants dans les résultats : ${r.tests_absent.join(", ")}` + (r.tests_found.length ? ` — trouvés : ${r.tests_found.join(", ")}` : ""))}"`;

// La fenêtre d'une liste d'exigences (part de camembert, tuile en défaut) : titre, résumé, et une ligne par exigence
// avec son état dans la chaîne ; avec `platform`, la colonne du résultat des tests ne donne que celui de cette
// plateforme. Les filtres du tableau sont retirés à chaque ouverture.
let partList = {rows: [], platform: null};
// Filtres du tableau : valeurs sous Tome, Délégation, IADT, Faits techniques, Couverte par, chaque étape et Résultat,
// recherche sous Exigence, Titre et Justificatifs ; ses colonnes sont données à chaque dessin.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const partFilters = new TableFilters({
    table: "#part-table", popup: "part-col-filter", counter: "#part-count", clear: "#part-filter-clear", columns: [],
    nouns: ["exigence affichée", "exigences affichées"], render: () => renderPart()
});

export function showRequirements(title, summary, rows, platform) {
    $("#part-title").textContent = title;
    $("#part-summary").textContent = summary;
    partList = {rows, platform};
    partFilters.clear();
    renderPart();
    $("#part-dialog").showModal();
}

function renderPart() {
    const {rows, platform} = partList;
    const labels = state.result.status_labels, badge = s => `<span class="badge ${s}">${labels[s]}</span>`;
    // Faits techniques de chaque exigence (une exigence à qualifier qui en a est hors scope) : la colonne n'est montrée
    // que si au moins une exigence de la liste en a.
    const facts = new Map((shownFaits()?.faits ?? []).map(f => [f.id, f]));
    const factsOf = r => (shownFaits()?.by_requirement?.[r.id] ?? []).map(id => facts.get(id)).filter(Boolean)
        .sort((a, b) => byName(a.number, b.number));
    const withFacts = rows.some(r => factsOf(r).length);
    // De même, la colonne des justificatifs.
    const justifsOf = r => (justifsUsed() ? state.justifsDb?.justifs ?? [] : [])
        .filter(j => j.requirement === r.id && !j.deleted);
    const withJustifs = rows.some(r => justifsOf(r).length);
    const resultOf = r => (platform ? r.results_by?.[platform] : r.fiche_result)?.replace("_", " ") ?? "";
    const names = state.result.names;
    partFilters.columns = [
        {key: "id", label: "Exigence", filter: "search", text: r => r.id},
        {key: "title", label: "Titre", filter: "search", text: r => r.title},
        {key: "tome", label: "Tome", filter: "values", text: r => r.tome},
        {key: "delegation", label: "Délégation", filter: "values", text: r => r.delegation},
        {key: "iadt", label: "IADT", filter: "values", text: r => r.iadt},
        ...withFacts ? [{key: "faits", label: "Faits techniques", filter: "values", text: r => factsOf(r).map(f => f.number).join(" "),
            values: r => factsOf(r).map(f => f.number)}] : [],
        ...withJustifs ? [{key: "justifs", label: "Justificatifs", filter: "search",
            text: r => justifsOf(r).map(j => j.reference).join(" ")}] : [],
        {key: "covered", label: "Couverte par", filter: "values", text: r => (r.covered_by ?? []).join(", "),
            values: r => r.covered_by ?? []},
        ...names.map((n, k) => ({key: `stage${k}`, label: n, filter: "values", text: r => labels[r.statuses[k]] ?? ""})),
        {key: "result", label: platform ? `Résultat des tests (${platform})` : "Résultat des tests", filter: "values", text: resultOf}
    ];
    const shown = partFilters.apply(rows, {counted: () => true});
    partFilters.draw(shown.map(r => `<tr><td class="id">${traceLink(r.id)}</td>
      <td class="wrap">${escapeHtml(r.title)}</td><td>${escapeHtml(r.tome)}</td><td>${escapeHtml(r.delegation)}</td>
      <td>${escapeHtml(r.iadt)}</td>${withFacts ? `<td class="ft-list">${factsOf(r).map(f => `<span class="ft-chip" title="${escapeHtml(f.description)}">${escapeHtml(f.number)}${severityLabel(f)}</span>`).join("")}</td>` : ""}${withJustifs ? `<td class="wrap">${justifsOf(r).map(j => `<div>${escapeHtml(j.reference)} <span class="hint">${conclusionOf(j)}${j.review.length ? ", à revoir" : ""}</span></div>`).join("")}</td>` : ""}
      <td>${escapeHtml((r.covered_by ?? []).join(", "))}</td>
      ${r.statuses.map(s => `<td class="c" ${testsTitle(r, s)}>${badge(s)}</td>`).join("")}
      <td class="c">${resultTag(r, platform)}</td></tr>`).join("")
        || `<tr><td colspan="${partFilters.columns.length}" class="empty">Aucune exigence ne correspond aux filtres.</td></tr>`,
    {key: partFilters.columns.map(c => c.label).join("\n")});
}
export const conclusionOf = j => j.conform ? "conforme" : "non conforme";

// ==================================================================================================================
// FENÊTRES D'IMPORT : export Excel, choix du tome et de la feuille, plateforme, différences, conflits, lignes de plan
// ==================================================================================================================
// Le serveur écrit le rapport Excel complet ; le navigateur l'enregistre.
// Exigences : NXV_EXPORT_REQ_001, NXV_EXPORT_REQ_007.
export function exportReport() {
    location.assign(`api/verification/report?${new URLSearchParams({releases: [...selectedReleases].join(",")})}`);
}

// Demande, à l'import d'un fichier d'exigences, quelle feuille lire (seulement quand il y en a plusieurs) et à quel
// tome appartiennent les exigences : un tome existant ou un nouveau, ajouté alors à la configuration.
// Le fichier remplace les exigences du tome (NXV_IMPORT_REQ_060) : aucun autre choix.
// Résout en { sheet, tome }, ou null en cas d'annulation.
// Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_017, NXV_IMPORT_REQ_018, NXV_IMPORT_REQ_060.
export function chooseImport(fileName, sheetNames) {
    const $importStatus = $("#import-status");
    const $importNewTomeChoice = $("#import-new-tome-choice");
    const $importNewTome = $("#import-new-tome");
    const $importTomes = $("#import-tomes");
    return new Promise(resolve => {
        const dialog = $("#import-dialog");
        $("#import-file").textContent = fileName;
        $("#import-sheet-part").hidden = sheetNames.length < 2;
        $("#import-sheets").innerHTML = sheetNames.map(n => `<label class="release-row">
        <input type="radio" name="import-sheet" value="${escapeHtml(n)}"><strong>${escapeHtml(n)}</strong></label>`).join("");
        const tomes = sortedNames(state.config.tomes ?? []);
        // Le tome est choisi par l'utilisateur, jamais deviné d'après le nom du fichier : aucun tome coché, le champ du
        // nouveau tome vide (choisi d'avance seulement quand il n'existe encore aucun tome).
        $importTomes.innerHTML = tomes.map(t => `<label class="release-row">
        <input type="radio" name="import-tome" value="${escapeHtml(t)}"><strong>${escapeHtml(t)}</strong></label>`).join("");
        $importNewTome.value = "";
        $importNewTomeChoice.checked = !tomes.length;
        $importStatus.textContent = "";
        let result = null;
        // Quand le tome choisi a déjà des exigences, la fenêtre rappelle que le fichier les remplace.
        const showReplace = () => {
            const choice = document.querySelector("[name=import-tome]:checked");
            const tome = !choice || choice.id === "import-new-tome-choice" ? $importNewTome.value.trim() : choice.value;
            const existing = state.reqDb.tomes[tome];
            $("#import-replace-part").hidden = !existing;
            $("#import-replace-count").textContent = existing ? plural(existing.requirements.length, "exigence") : "";
        };
        $importTomes.onchange = showReplace;
        $importNewTomeChoice.onchange = showReplace;
        $importNewTome.oninput = () => {
            $importNewTomeChoice.checked = true;
            showReplace();
        };
        showReplace();
        $("#import-ok").onclick = async () => {
            const choice = document.querySelector("[name=import-tome]:checked");
            const isNew = !choice || choice.id === "import-new-tome-choice";
            const tome = isNew ? $importNewTome.value.trim() : choice.value;
            if (!tome) {
                $importStatus.textContent = "Choisir un tome ou saisir le nom d'un nouveau tome.";
                return;
            }
            // Un classeur de plusieurs feuilles : la feuille est choisie par l'utilisateur, aucune n'est cochée d'avance.
            if (sheetNames.length > 1 && !document.querySelector("[name=import-sheet]:checked")) {
                $importStatus.textContent = "Choisir la feuille qui contient les exigences.";
                return;
            }
            if (isNew && tomes.some(t => fold(t) === fold(tome))) {
                $importStatus.textContent = `Le tome « ${tome} » existe déjà : le choisir dans la liste.`;
                return;
            }
            try {
                if (isNew) {
                    state.config = await store.saveConfig({...state.config, tomes: [...tomes, tome]});
                    state.draft.tomes = state.config.tomes.map(n => [n, n]);
                    state.draft.tomeDescriptions = state.config.tomes.map(n => state.config.tome_descriptions?.[n] ?? "");
                    state.draft.colors.tomes = state.config.tomes.map(n => state.config.colors?.tomes?.[n] ?? "");
                    void emit("config:draw");
                }
            } catch (e) {
                $importStatus.textContent = "Tome non créé : " + (e.message || e);
                return;
            }
            const sheet = sheetNames.length > 1 ? document.querySelector("[name=import-sheet]:checked")?.value : undefined;
            result = {tome, ...(sheet ? {sheet} : {})};
            dialog.close();
        };
        $("#import-cancel").onclick = () => dialog.close();
        dialog.addEventListener("close", () => resolve(result), {once: true});
        dialog.showModal();
    });
}

// Demande, à l'import d'un fichier de fiches XML, la plateforme d'où il vient : le seul choix d'un
// import hors exigences (le tome ne se choisit qu'à l'import des exigences, la release est celle de la base).
// previous = la plateforme du fichier précédent du même import, proposée à nouveau. Résout en la plateforme, ou
// null en cas d'annulation.
// Exigence : NXV_IMPORT_REQ_047.
export function choosePlatform(fileName, previous, slot) {
    const $planDialogStatus = $("#plan-dialog-status");
    return new Promise(resolve => {
        const dialog = $("#plan-dialog");
        $("#plan-file").textContent = `${fileName} (${SLOT_NAMES[slot]})`;
        $planDialogStatus.textContent = "";
        const others = sortedNames(state.config.platforms ?? []);
        const platform = others.includes(previous) ? previous : others.length === 1 ? others[0] : null;
        $("#plan-platform-file").textContent = fileName;   // le fichier dont on demande la plateforme
        $("#plan-platforms").classList.toggle("two-columns", others.length > 5);
        $("#plan-platforms").innerHTML = others.map(p => `<label class="release-row">
        <input type="radio" name="plan-platform" value="${escapeHtml(p)}" ${p === platform ? "checked" : ""}><strong>${escapeHtml(p)}</strong></label>`).join("") || `<p class="hint">Aucune autre plateforme : en ajouter dans Configuration &gt; Plateformes.</p>`;
        let result = null;
        $("#plan-ok").onclick = () => {
            const chosen = document.querySelector("[name=plan-platform]:checked")?.value ?? "";
            if (!chosen) {
                $planDialogStatus.textContent = "Choisir la plateforme.";
                return;
            }
            result = chosen;
            dialog.close();
        };
        $("#plan-cancel").onclick = () => dialog.close();
        dialog.addEventListener("close", () => resolve(result), {once: true});
        dialog.showModal();
    });
}

// Fenêtre d'un réglage (#setting-dialog) : titre, explication, contenu et libellés des boutons. `read(fail)` lit le
// choix (fail(message) le refuse : message dans la fenêtre, qui reste ouverte), `save` l'enregistre (une erreur du
// serveur s'affiche dans la fenêtre). Résout en true si l'utilisateur valide, false s'il annule.
// Exigences : NXV_IMPORT_REQ_022, NXV_IMPORT_REQ_039.
function askSetting({title, hint, body, ok, cancel, columns = false, read = () => true, save = async () => undefined}) {
    const dialog = $("#setting-dialog");
    const $status = $("#setting-status");
    const $body = $("#setting-body");
    $("#setting-title").textContent = title;
    $("#setting-hint").textContent = hint;
    $body.innerHTML = body;
    $body.classList.toggle("two-columns", columns);
    $("#setting-ok").textContent = ok;
    $("#setting-cancel").textContent = cancel;
    $status.textContent = "";
    const fail = message => {
        $status.textContent = message;
        return null;
    };
    return new Promise(resolve => {
        let done = false;
        $("#setting-ok").onclick = async () => {
            const value = read(fail);
            if (value === null) return;
            try {
                await save(value);
            } catch (e) {
                fail(e.message || String(e));
                return;
            }
            done = true;
            dialog.close();
        };
        $("#setting-cancel").onclick = () => dialog.close();
        dialog.addEventListener("close", () => resolve(done), {once: true});
        dialog.showModal();
        $body.querySelector("input[type=text]")?.focus();
    });
}

// Réglages de la configuration enregistrés depuis une fenêtre d'import : la page et l'onglet Configuration les
// reprennent.
async function saveSettings(values) {
    state.config = await store.saveConfig(values);
    void emit("config:reload");
    renderReleasePicker();   // l'en-tête montre aussitôt la release définie
}

// Réglage sans lequel un STDHL ou une fiche Robot ne s'importe pas, demandé au premier import au lieu d'un refus du
// serveur : la plateforme de niveau système, choisie parmi les plateformes auxquelles les exigences importées sont
// déléguées. La release n'est pas demandée : elle est donnée à la création de la base, et le serveur refuse tout import
// d'une base qui n'en a pas (NXV_CONF_REQ_028).
// `step` : la boîte (requirements, plan, stdhl, robot, xml) ou l'étape vérifiée (requirements, plans, stdhl, robot,
// fiches). Résout en "" quand tout est réglé, sinon en la raison de l'annulation.
// Exigence : NXV_IMPORT_REQ_039.
export async function ensureSettings(step) {
    const platforms = sortedNames(state.config.system_platforms ?? []);
    // Sans exigence déléguée, aucune plateforme à proposer : le refus du serveur dit d'importer d'abord les exigences.
    if (["stdhl", "robot"].includes(step) && !state.config.system_platform && platforms.length && !await askSetting({
        title: "Plateforme de niveau système",
        hint: "Aucune plateforme de niveau système n'est encore définie. Un STDHL spécifie les exigences de cette " +
            "plateforme et une fiche Robot la teste : la choisir parmi les plateformes auxquelles les exigences " +
            "importées sont déléguées (modifiable ensuite dans Configuration > Général).",
        body: platforms.map(p => `<label class="release-row"><input type="radio" name="setting-platform"
            value="${escapeHtml(p)}" ${platforms.length === 1 ? "checked" : ""}><strong>${escapeHtml(p)}</strong></label>`).join(""),
        columns: platforms.length > 5,
        ok: "Définir la plateforme",
        cancel: "Annuler l'import",
        read: fail => document.querySelector("[name=setting-platform]:checked")?.value ?? fail("Choisir la plateforme."),
        save: platform => saveSettings({system_platform: platform})
    })) return "plateforme de niveau système non définie : import annulé";
    return "";
}

// Nouvelles plateformes des délégations d'un fichier d'exigences ({nom: [numéros]}) : chacune est confirmée avant d'être
// ajoutée à la liste des plateformes. Résout en la liste des plateformes acceptées, ou null dès qu'une est refusée
// (l'import est alors annulé : ses exigences n'auraient pas de délégation valable).
// Exigence : NXV_IMPORT_REQ_022.
export async function confirmNewPlatforms(fileName, found) {
    const names = sortedNames(Object.keys(found ?? {}));
    const accepted = [];
    for (const [k, name] of names.entries()) {
        const ids = found[name];
        const shown = ids.slice(0, 20).join(", ") + (ids.length > 20 ? ", …" : "");
        const ok = await askSetting({
            title: `Nouvelle plateforme dans ${fileName}` + (names.length > 1 ? ` (${k + 1}/${names.length})` : ""),
            hint: `La plateforme « ${name} » n'est pas dans la liste des plateformes (Configuration > Plateformes) : ` +
                `${plural(ids.length, "exigence")} du fichier ${ids.length > 1 ? "lui sont déléguées" : "lui est déléguée"}. ` +
                "L'ajouter à la liste, ou refuser : l'import est alors annulé (corriger la délégation dans le fichier).",
            body: `<div class="release-row setting-platform"><strong>${escapeHtml(name)}</strong><span class="hint">${escapeHtml(shown)}</span></div>`,
            ok: "Ajouter la plateforme",
            cancel: "Refuser et annuler l'import"
        });
        if (!ok) return null;
        accepted.push(name);
    }
    return accepted;
}

// Faits techniques que le remplacement d'un tome laisse sans plus aucune exigence ([{id, number, description}]) : l'utilisateur
// choisit de les supprimer de la base ou de les garder. Résout en « delete » ou « keep », "" quand il n'y en a pas, ou
// null en cas d'annulation.
// Exigence : NXV_EXIG_REQ_008.
export async function confirmOrphanFacts(fileName, facts) {
    if (!facts?.length) return "";
    let fate = null;
    const several = facts.length > 1;
    const done = await askSetting({
        title: `${plural(facts.length, "fait technique", "faits techniques")} sans exigence après l'import de ${fileName}`,
        hint: `Le fichier ne contient plus aucune des exigences de ${several ? "ces faits techniques" : "ce fait technique"} : ` +
            facts.map(f => f.number + (f.description ? ` (${f.description})` : "")).join(", ") + ".",
        body: [["delete", several ? "Les supprimer de la base" : "Le supprimer de la base"],
            ["keep", several ? "Les garder, sans exigence" : "Le garder, sans exigence"]]
            .map(([value, label]) => `<label class="release-row"><input type="radio" name="setting-facts" value="${value}"><strong>${label}</strong></label>`).join(""),
        ok: "Continuer",
        cancel: "Annuler l'import",
        read: fail => document.querySelector("[name=setting-facts]:checked")?.value ?? fail("Choisir ce que deviennent ces faits techniques."),
        save: value => { fate = value; }
    });
    return done ? fate : null;
}

// Faits techniques ajoutés à la main et absents du classeur de faits techniques importé ([{id, number, description}]) :
// le classeur remplace la liste ; chacun est gardé (choix par défaut), rattaché au nouveau classeur, ou supprimé avec
// ses associations. Résout en la liste des ids à supprimer ([] quand il n'y en a pas ou que tous sont gardés), ou null
// en cas d'annulation.
// Exigences : NXV_FT_REQ_008, NXV_GEN_REQ_053.
export async function confirmManualFacts(fileName, facts) {
    if (!facts?.length) return [];
    let drop = null;
    const several = facts.length > 1;
    const done = await askSetting({
        title: `${plural(facts.length, "fait technique ajouté", "faits techniques ajoutés")} à la main, absent${several ? "s" : ""} de ${fileName}`,
        hint: `Le classeur remplace la liste des faits techniques ; ${several ? "ces faits, ajoutés" : "ce fait, ajouté"} à la main, n'y ${several ? "sont" : "est"} pas. ` +
            "Un fait gardé reste marqué « ajouté à la main » ; cocher ceux à supprimer, avec leurs associations.",
        body: facts.map(f => `<label class="release-row"><input type="checkbox" name="setting-facts" value="${f.id}">
            <strong>Supprimer ${escapeHtml(f.number)}</strong><span class="hint">${escapeHtml(f.description ?? "")}</span></label>`).join(""),
        ok: "Continuer",
        cancel: "Annuler l'import",
        read: () => [...document.querySelectorAll("[name=setting-facts]:checked")].map(box => box.value),
        save: value => { drop = value; }
    });
    return done ? drop : null;
}

// Exigences ajoutées à la main dans un tome et absentes du fichier qui le remplace ([{id, title, releases}]) : chacune
// est gardée (choix par défaut), toujours marquée « ajoutée à la main » et rattachée au nouveau fichier, ou supprimée.
// Résout en la liste des exigences à supprimer ([] quand il n'y en a pas ou que toutes sont gardées), ou null en cas
// d'annulation.
// Exigence : NXV_GEN_REQ_053.
export async function confirmManualRequirements(fileName, requirements) {
    if (!requirements?.length) return [];
    let drop = null;
    const several = requirements.length > 1;
    const done = await askSetting({
        title: `${plural(requirements.length, "exigence ajoutée", "exigences ajoutées")} à la main, absente${several ? "s" : ""} de ${fileName}`,
        hint: `Le fichier remplace les exigences du tome ; ${several ? "ces exigences, ajoutées" : "cette exigence, ajoutée"} à la main, n'y ${several ? "sont" : "est"} pas. ` +
            "Une exigence gardée reste marquée « ajoutée à la main » ; cocher celles à supprimer.",
        body: requirements.map(r => `<label class="release-row"><input type="checkbox" name="setting-manual" value="${escapeHtml(r.id)}">
            <strong>Supprimer ${escapeHtml(r.id)}</strong><span class="hint">${escapeHtml(r.title ?? "")}</span></label>`).join(""),
        ok: "Continuer",
        cancel: "Annuler l'import",
        read: () => [...document.querySelectorAll("[name=setting-manual]:checked")].map(box => box.value),
        save: value => { drop = value; }
    });
    return done ? drop : null;
}

// Différences entre les exigences d'un tome et celles du fichier qui le remplace.
const DIFF_FIELDS = {
    title: "Titre", releases: "Releases", validation: "Validation", iadt: "IADT", moc: "MOC", delegation: "Délégation",
    is_key: "Clé", is_special: "Spéciale"
};

// Fenêtre d'approbation de l'import, montrée avant d'enregistrer un fichier d'exigences dans un tome qui a déjà des
// exigences : les différences (ajoutées en vert, modifiées, retirées en rouge). Résout en true si l'utilisateur
// approuve (ou pour un nouveau tome).
/**
 * @param {string} fileName
 * @param {{tome: string}} choice
 * @param {FileAnalysis} analysis
 */
// Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_060.
export function approveImport(fileName, {tome}, analysis) {
    const $diffBody = $("#diff-body");
    if (!analysis.tome_exists) return Promise.resolve(true);
    const dialog = $("#diff-dialog");
    $("#diff-title").textContent = `Import de ${fileName} dans ${tome} (remplacement)`;
    const list = (rows, cls) => `<div class="tablewrap"><table><thead><tr><th>Exigence</th><th>Titre</th><th>Releases</th></tr></thead>
    <tbody>${rows.map(r => `<tr class="${cls}"><td class="id">${escapeHtml(r.id)}</td><td class="wrap">${escapeHtml(r.title)}</td>
      <td>${escapeHtml(r.releases.join(", "))}</td></tr>`).join("")}</tbody></table></div>`;
    const diff = analysis.diff;
    $("#diff-summary").textContent = (diff ? `${plural(diff.added.length, "exigence ajoutée", "exigences ajoutées")}, ${plural(diff.updated.length, "modifiée")}, ${plural(diff.removed.length, "retirée")}. Les fichiers précédemment importés dans ce tome seront supprimés.` : `${plural(analysis.count, "exigence")} à importer.`);
    $diffBody.innerHTML = (!diff ? "" : (diff.added.length ? `<h3>Exigences ajoutées (${diff.added.length})</h3>${list(diff.added, "diff-added")}` : "") + (diff.updated.length ? `<h3>Exigences modifiées (${diff.updated.length})</h3>
        <div class="tablewrap"><table><thead><tr><th>Exigence</th><th>Champ</th><th>Avant</th><th>Après</th></tr></thead>
        <tbody>${diff.updated.flatMap(u => u.changes.map((c, i) => `<tr>${i ? "<td></td>" : `<td class="id">${escapeHtml(u.id)}</td>`}
          <td>${DIFF_FIELDS[c.field]}</td><td class="wrap diff-old">${escapeHtml(c.before)}</td>
          <td class="wrap diff-new">${escapeHtml(c.after)}</td></tr>`)).join("")}</tbody></table></div>` : "") + (diff.removed.length ? `<h3>Exigences retirées du tome (${diff.removed.length})</h3>${list(diff.removed, "diff-removed")}` : "") + (!diff.added.length && !diff.updated.length && !diff.removed.length ? `<p class="hint">Aucune différence : le tome contient déjà exactement ces exigences.</p>` : ""));
    $diffBody.scrollTop = 0;
    return new Promise(resolve => {
        let approved = false;
        $("#diff-ok").onclick = () => {
            approved = true;
            dialog.close();
        };
        $("#diff-cancel").onclick = () => dialog.close();
        dialog.addEventListener("close", () => resolve(approved), {once: true});
        dialog.showModal();
    });
}

// Conflits trouvés par le serveur. Un numéro sur plusieurs lignes du fichier est réglé d'abord, seul : les autres
// conflits dépendent de la ligne gardée. Puis l'utilisateur garde une version d'une exigence déjà dans un autre tome de
// la base. Renvoie les choix, null en cas d'annulation ; rien n'est demandé sans conflit.
// Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_025.
export function chooseConflicts(fileName, analysis) {
    // Une exigence déjà dans un autre tome refuse le fichier côté serveur (un fichier ne porte qu'un tome) : seules les
    // lignes d'un numéro répété dans le fichier restent à choisir.
    const $conflictOk = $("#conflict-ok");
    const $conflictBody = $("#conflict-body");
    const repeated = (analysis.repeated ?? []).filter(r => r.chosen === null);
    if (!repeated.length) return Promise.resolve({});
    const dialog = $("#conflict-dialog");
    $("#conflict-title").textContent = `Conflits dans ${fileName}`;
    const version = v => `<div class="wrap">${escapeHtml(v.title)}</div><div class="hint">${escapeHtml(v.releases.join(", ")) || "sans release"}</div>`;
    $conflictBody.innerHTML = `<h3>Exigences présentes plusieurs fois dans ce fichier (${repeated.length})</h3>
      <p class="hint">Une exigence ne peut être importée qu'une fois : choisir la ligne à conserver.
        <button class="small" data-row-all="first">Tout garder la première ligne</button></p>
      <div class="tablewrap"><table><thead><tr><th>Exigence</th><th>Lignes du fichier</th></tr></thead>
      <tbody>${repeated.map(r => `<tr><td class="id">${escapeHtml(r.id)}</td><td class="wrap">${r.rows.map(v => `<label class="check"><input type="radio" name="row:${escapeHtml(r.id)}" value="${v.row}"> ligne ${v.row}</label>${version(v)}`).join("")}</td>
      </tr>`).join("")}</tbody></table></div>`;
    const picked = () => Object.fromEntries([...document.querySelectorAll('#conflict-body input[name^="row:"]:checked')]
        .map(box => [box.name.slice(4), box.value]));
    const left = () => repeated.length - Object.keys(picked()).length;
    // Continuer est cliquable une fois chaque choix fait.
    const update = () => {
        const n = left();
        $conflictOk.disabled = n > 0;
        $("#conflict-status").textContent = n ? `${plural(n, "choix", "choix")} à faire.` : "";
    };
    $conflictBody.onclick = e => {
        if (e.target.dataset.rowAll) for (const r of repeated) document.querySelector(`#conflict-body input[name="row:${CSS.escape(r.id)}"]`).checked = true;
        update();
    };
    $conflictBody.onchange = update;
    update();
    return new Promise(resolve => {
        let choices = null;
        $conflictOk.onclick = () => {
            if (left()) return;
            choices = {row: picked()};
            dialog.close();
        };
        $("#conflict-cancel").onclick = () => dialog.close();
        dialog.addEventListener("close", () => {
            $conflictBody.onchange = null;
            $conflictOk.disabled = false;
            resolve(choices);
        }, {once: true});
        dialog.showModal();
    });
}

// Lignes de plan que l'utilisateur doit régler avant l'import : un IADT, un MOC ou une délégation vide ou inconnu,
// un MOC qui ne respecte pas les règles IADT/MOC ou plusieurs délégations sont remplacés par une valeur de la
// configuration — le MOC parmi ceux attendus pour l'IADT —, ou la ligne est ignorée. Renvoie {rows: {clé: décision}},
// null en cas d'annulation.
// Exigence : NXV_IMPORT_REQ_008.
export function confirmPlanRows(fileName, rows, slot = "plan") {
    const $conflictOk = $("#conflict-ok");
    const $conflictBody = $("#conflict-body");
    const dialog = $("#conflict-dialog");
    const plan = slot === "plan";   // un fichier de traçabilité n'a que des numéros (inconnus, à ignorer)
    $("#conflict-title").textContent = `${plan ? "Lignes" : "Numéros"} à régler dans ${fileName}`;
    const rules = state.config.iadt_moc_rules ?? {};
    // MOC proposés pour une cellule IADT : ceux attendus (et tous ensemble), chaque MOC sans règle.
    const expected = iadtCell => {
        const codes = iadtCell.split(",").map(c => c.trim()).filter(Boolean);
        if (!codes.length || codes.some(c => !(c in rules))) return Object.keys(state.config.mocs ?? {});
        const allowed = [...new Set(codes.flatMap(c => rules[c]))];
        return allowed.length > 1 ? [...allowed, allowed.join(", ")] : allowed;
    };
    const labels = {iadt: "IADT", moc: "MOC", delegation: "délégation"};
    const options = (field, values) => {
        // Une seule valeur possible est déjà choisie.
        const single = values.length === 1;
        return (single ? "" : `<option value="">${labels[field]}…</option>`) + values.map(v => `<option value="${escapeHtml(v)}" ${single ? "selected" : ""}>${escapeHtml(v)}</option>`).join("");
    };
    const values = r => ({
        iadt: Object.keys(state.config.iadt ?? {}),
        moc: r.choose.includes("iadt") ? [] : expected(r.iadt),
        delegation: sortedNames(state.config.platforms ?? [])
    });
    const select = (r, field) => `<select data-plan-field="${field}" data-plan-key="${escapeHtml(r.key)}" aria-label="${labels[field]}"
      ${field === "moc" && r.choose.includes("iadt") ? "disabled" : ""}>${field === "moc" && r.choose.includes("iadt") ? `<option value="">MOC (choisir l'IADT)</option>` : options(field, values(r)[field])}</select>`;
    $conflictBody.innerHTML = `<p class="hint">${plan ? `Ces lignes citent une exigence inconnue du tome ou qui ne s'applique
      à aucune release du plan (à ignorer), ont une valeur vide ou inconnue de la configuration, ou ne respectent pas les règles IADT / MOC (Configuration &gt; MOC).
      Choisir la valeur attendue, ou ignorer la ligne ; une ligne ignorée est gardée barrée dans le plan (une exigence inconnue
      n'est pas gardée).` : "Ces numéros ne sont pas des exigences de la base, ou ne s'appliquent pas à la release du fichier : ils ne peuvent qu'être ignorés (ils ne sont pas enregistrés)."}
      <button class="small" data-plan-all="ignore">Tout ignorer</button></p>
    <div class="tablewrap"><table><thead><tr><th>Exigence</th>${plan ? "<th>Dans le document</th><th>IADT</th><th class=\"moc-col\">MOC</th><th>Délégation</th>" : ""}
      <th>Problème</th><th>Choix</th></tr></thead>
    <tbody>${rows.map(r => `<tr><td class="id">${escapeHtml(r.key)}</td>
      ${plan ? `<td class="hint">${r.places.map(([t, n]) => `tableau ${t}, ligne ${n}`).join("<br>")}</td>
      <td>${escapeHtml(r.iadt)}</td><td class="moc-col">${escapeHtml(r.moc)}</td><td>${escapeHtml(r.delegation)}</td>` : ""}
      <td class="wrap">${r.issues.map(x => `<span class="badge ko">${escapeHtml(x)}</span>`).join(" ")}</td>
      <td><div class="plan-choice">${r.unknown ? "" : `<label class="check"><input type="radio" name="plan:${escapeHtml(r.key)}" value="accept">
          ${r.duplicate?.length ? "prendre celle de ce fichier" : "corriger"}${r.choose.length ? " avec" : ""}</label>
        <span class="plan-values">${r.choose.map(f => select(r, f)).join("")}</span>`}
        <label class="check"><input type="radio" name="plan:${escapeHtml(r.key)}" value="ignore">
          ${r.duplicate?.length ? `garder celle de ${escapeHtml(r.duplicate.join(", "))}` : `ignorer ${plan ? "la ligne" : "ce numéro"}`}</label></div></td></tr>`).join("")}
    </tbody></table></div>`;
    const field = (key, name) => document.querySelector(`#conflict-body select[data-plan-key="${CSS.escape(key)}"][data-plan-field="${name}"]`);
    // Réponse d'une ligne : ignorée, ou corrigée avec une valeur pour chaque cellule à choisir ; null tant qu'elle est
    // incomplète.
    const answer = r => {
        const picked = document.querySelector(`#conflict-body input[name="plan:${CSS.escape(r.key)}"]:checked`)?.value;
        const chosen = Object.fromEntries(r.choose.map(f => [f, field(r.key, f).value]));
        return picked === "ignore" ? {ignore: true} : picked === "accept" && Object.values(chosen).every(Boolean) ? chosen : null;
    };
    // Continuer est cliquable une fois que chaque ligne a sa réponse.
    const update = () => {
        const left = rows.filter(r => !answer(r)).length;
        $conflictOk.disabled = left > 0;
        $("#conflict-status").textContent = left ? `${plural(left, "ligne")} à régler : choisir les valeurs attendues ou ignorer.` : "";
    };
    $conflictBody.onclick = e => {
        const all = e.target.dataset.planAll;
        if (all) for (const box of document.querySelectorAll(`#conflict-body input[value="${all}"]`)) box.checked = true;
        update();
    };
    // Choisir une valeur sélectionne « corriger avec » ; choisir l'IADT donne le MOC attendu pour lui.
    $conflictBody.onchange = e => {
        const {planKey: key, planField: name} = e.target.dataset;
        if (!key) return;
        if (name === "iadt") {
            const moc = field(key, "moc");
            moc.disabled = !e.target.value;
            moc.innerHTML = e.target.value ? options("moc", expected(e.target.value)) : `<option value="">MOC (choisir l'IADT)</option>`;
        }
        if (e.target.value) document.querySelector(`#conflict-body input[name="plan:${CSS.escape(key)}"][value="accept"]`).checked = true;
        update();
    };
    update();
    return new Promise(resolve => {
        let decisions = null;
        $conflictOk.onclick = () => {
            if (rows.some(r => !answer(r))) return;
            decisions = {rows: Object.fromEntries(rows.map(r => [r.key, answer(r)]))};
            dialog.close();
        };
        $("#conflict-cancel").onclick = () => dialog.close();
        dialog.addEventListener("close", () => {
            $conflictBody.onchange = null;
            $conflictOk.disabled = false;
            resolve(decisions);
        }, {once: true});
        dialog.showModal();
    });
}

// ==================================================================================================================
// FENÊTRE DES NOUVEAUX RÉFÉRENTIELS : plateformes et autres valeurs inconnues à ajouter
// ==================================================================================================================
// Fenêtre montrée après l'import de plans : liste les plateformes qu'ils nomment ; les inconnues que
// l'utilisateur coche sont ajoutées à la configuration, les autres restent signalées comme erreurs.
const ITEM_KINDS = {
    platforms: {
        title: "Plateformes",
        withDescription: false,
        help: "Cocher les plateformes de délégation inconnues à ajouter à la configuration de NEXUS-V (chacune reçoit la première couleur libre de la palette). Pour celles laissées décochées, les lignes seront à régler ensuite : autre plateforme ou ligne ignorée.",
        isKnown: name => isPlatform(name),
        describe: () => "",
        add: async added => {
            state.config = await store.saveConfig({
                ...state.config, platforms: [...state.config.platforms, ...Object.keys(added)]
            });
            // Le formulaire de configuration suit : noms et couleurs (données par le serveur aux nouvelles plateformes).
            state.draft.platforms = state.config.platforms.map(n => [n, n]);
            state.draft.platformLabels = state.config.platforms.map(n => state.config.platform_labels?.[n] ?? "");
            state.draft.colors.platforms = state.config.platforms.map(n => state.config.colors?.platforms?.[n] ?? "");
            await refresh();   // les lignes de plan sont revérifiées par le serveur
        },
    },
};
let itemsKind = null;
const dialogQueue = [];   // une deuxième fenêtre attend la fermeture de la première

// Propose d'ajouter à la configuration les releases ou plateformes qu'un fichier nomme et qu'elle ne connaît pas.
export function openItemsDialog(kind, fileLabel, items) {
    const $itemsAdd = $("#items-add");
    const $itemsDialog = $("#items-dialog");
    const k = ITEM_KINDS[kind];
    // Montrée seulement quand le fichier nomme des releases / plateformes que la configuration ne connaît pas encore.
    if (!items.some(i => !k.isKnown(i))) return;
    if ($itemsDialog.open) {
        dialogQueue.push([kind, fileLabel, items]);
        return;
    }
    itemsKind = kind;
    items = [...new Set(items)].sort((a, b) => a.localeCompare(b, "fr", {numeric: true}));
    const unknown = items.filter(i => !k.isKnown(i));
    $("#items-title").textContent = `${k.title} de ${fileLabel}`;
    $("#items-summary").textContent = unknown.length ? `${plural(items.length, "plateforme trouvée", "plateformes trouvées")}, dont ${plural(unknown.length, "inconnue")} de la configuration.` : `${plural(items.length, "plateforme trouvée", "plateformes trouvées")}, déjà ${items.length > 1 ? "connues" : "connue"} de la configuration.`;
    $("#items-help").textContent = k.help;
    $("#items-list").innerHTML = items.map(i => k.isKnown(i) ? `<label class="release-row"><input type="checkbox" checked disabled><strong>${escapeHtml(i)}</strong>
         <span class="hint">${escapeHtml(k.describe(i))}</span><span class="tag known">connue</span></label>` : `<label class="release-row"><input type="checkbox" data-new-item="${escapeHtml(i)}"><strong>${escapeHtml(i)}</strong>
         ${k.withDescription ? `<input type="text" data-item-description="${escapeHtml(i)}" placeholder="Description (facultative)">` : `<span class="hint"></span>`}
         <span class="tag new">nouvelle</span></label>`).join("");
    $itemsAdd.textContent = `Ajouter les ${k.title.toLowerCase()} cochées`;
    $itemsAdd.hidden = !unknown.length;
    $("#items-status").textContent = "";
    $itemsDialog.showModal();
}

const $itemsStatus = $("#items-status");
$("#items-add").addEventListener("click", async () => {
    const added = {};
    for (const box of document.querySelectorAll("[data-new-item]:checked")) {
        const name = box.dataset.newItem;
        added[name] = document.querySelector(`[data-item-description="${CSS.escape(name)}"]`)?.value.trim() ?? "";
    }
    if (!Object.keys(added).length) {
        $itemsStatus.textContent = "Rien n'est coché.";
        return;
    }
    try {
        await ITEM_KINDS[itemsKind].add(added);   // se termine par refresh(), qui relance la vérification
        void emit("config:draw");
        $("#items-dialog").close();
    } catch (e) {
        $itemsStatus.textContent = "Non ajoutées : " + (e.message || e);
    }
});
$("#items-close").addEventListener("click", () => $("#items-dialog").close());
$("#items-dialog").addEventListener("close", () => {
    if (dialogQueue.length) openItemsDialog(...dialogQueue.shift());
});
// Saisir une description coche l'élément.
$("#items-list").addEventListener("input", e => {
    const name = e.target.dataset.itemDescription;
    if (name) document.querySelector(`[data-new-item="${CSS.escape(name)}"]`).checked = e.target.value.trim() !== "";
});
