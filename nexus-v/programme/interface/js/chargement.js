/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// refresh(), loadFiles(), vérification check() et avancement des tomes ; en-tête : release, MOC, dernier import.
// Exigence : NXV_CONC_REQ_047.
import {$, ATTACHED, byName, CARD_OF, drawPages, emit, escapeHtml, fold, NOT_AWAITED, NOT_IN_TILE, plural, prefs,
    REJECT_KIND, selectedReleases, SLOT_NAMES, STAGE_NAMES, state, writePrefs} from "./etat.js";
import {jsonOptions, request, store} from "./serveur.js";
import {approveImport, chooseConflicts, chooseImport, choosePlatform, confirmManualFacts, confirmManualRequirements,
    confirmNewPlatforms, confirmOrphanFacts, confirmPlanRows, ensureSettings, openItemsDialog, showRequirements} from "./fenetres.js";

// ==================================================================================================================
// VÉRIFICATION : check() et l'avancement des tomes
// ==================================================================================================================
export const isPlatform = name => state.config.platforms.some(p => fold(p) === fold(name));

// Forme comparable d'un nom de STDHL : lettres et chiffres seulement, en minuscules, sans préfixe « STDHL ».

// Demande au serveur la vérification des releases sélectionnées ; la page ne fait qu'en montrer le résultat (classe
// Verification).
let checkTicket = 0;   // seule la dernière demande compte

// Exigence : NXV_TRACE_REQ_001.
export async function check() {
    const $results = $("#results");
    $("#msg").hidden = true;
    renderReleasePicker();
    // Plusieurs vérifications peuvent tourner à la fois (imports rapides) : seule la réponse de la dernière demandée
    // est montrée, une réponse plus ancienne arrivée en retard est abandonnée.
    const ticket = ++checkTicket;
    let result;
    try {
        result = await store.getVerification([...selectedReleases]);
    } catch (e) {
        $results.hidden = $("#export-bar").hidden = true;
        await emit("results", []);
        return showMessage("Vérification indisponible : " + (e.message || e));
    }
    if (ticket !== checkTicket) return;
    renderTomeStates(result.tome_states ?? []);
    await emit("results", result.rows ?? []);
    if (!result.rows) {
        $results.hidden = $("#export-bar").hidden = true;
        return result.message && showMessage(result.message);
    }
    // La page ne montre que ce que le serveur a calculé : statuts, tuiles, camemberts et verdict arrivent prêts.
    state.result = result;
    await emit("verification");
}

// Avancement des tomes, sous les boîtes : pour chaque tome, ses étapes retenues en chevrons (exigences, plan,
// STDHL, fiches), chacun avec l'icône de son étape et la couleur de son état (gris à faire, jaune en cours, vert validé,
// rouge rejeté). Chaque étape est jugée seule, d'après les exigences du tome (le serveur donne les étapes validées) :
// elle n'attend pas la précédente. Seul un chevron incomplet se clique : il liste les exigences du tome en défaut à
// cette étape (showTomeStage), ou à défaut ouvre le rapport du dernier fichier de son étape qui s'applique au tome ; un
// chevron validé ou à faire ne se clique pas (les rapports s'ouvrent par les listes sous les boîtes).
// Exigences : NXV_PROCESS_REQ_001, NXV_TRACE_REQ_021.
const TOME_STEPS = [   // [code, étape (validée d'après le serveur), boîte du fichier, nom, réglage qui la retient,
                       //  types de fichier de l'étape (rapports de rejet)]
    ["EX", "requirements", "requirements", "Exigences", null, ["requirements"]], ["PL", "plan", "plan", "Plan d'acceptation", "process_plan", ["plans"]], ["ST", "stdhl", "stdhl", "STDHL", "process_stdhl", ["stdhl"]], ["RB", "robot", "robot", "Robot", "process_robot", ["robot"]], ["FE", "fiches", "xml", "Résultats", null, ["fiches"]]];
// Icône de chaque étape dans son chevron : celle de sa page dans le menu ; le plan d'acceptation n'a plus de page.
// Plan d'acceptation : un sceau de validation, la rosette cochée (icône « rosette-discount-check » de Tabler Icons,
// licence MIT) réduite, avec deux rubans en dessous.
const PLAN_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><g transform="translate(2.4 -1.1) scale(0.8)" stroke-width="2.5"><path d="M5 7.2a2.2 2.2 0 0 1 2.2-2.2h1a2.2 2.2 0 0 0 1.55-.64l.7-.7a2.2 2.2 0 0 1 3.12 0l.7.7c.412.41.97.64 1.55.64h1a2.2 2.2 0 0 1 2.2 2.2v1c0 .58.23 1.138.64 1.55l.7.7a2.2 2.2 0 0 1 0 3.12l-.7.7a2.2 2.2 0 0 0-.64 1.55v1a2.2 2.2 0 0 1-2.2 2.2h-1a2.2 2.2 0 0 0-1.55.64l-.7.7a2.2 2.2 0 0 1-3.12 0l-.7-.7a2.2 2.2 0 0 0-1.55-.64h-1a2.2 2.2 0 0 1-2.2-2.2v-1a2.2 2.2 0 0 0-.64-1.55l-.7-.7a2.2 2.2 0 0 1 0-3.12l.7-.7a2.2 2.2 0 0 0 .64-1.55v-1"/><path d="M9 12l2 2 4-4"/></g><path d="M8.6 14.8 7 23l5-2.4 5 2.4-1.6-8.2"/></svg>';
// Justificatifs : un document et une loupe (icône « file-search » de Lucide, licence ISC).
export const JUSTIF_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M4.268 21a2 2 0 0 0 1.727 1H18a2 2 0 0 0 2-2V7l-5-5H6a2 2 0 0 0-2 2v3"/><path d="m9 18-1.5-1.5"/><circle cx="5" cy="14" r="3"/></svg>';
const STEP_TABS = {EX: "requirements", ST: "stdhl", RB: "robot", FE: "fiches", FT: "faits"};
// Couleur d'un chevron selon l'état de l'étape (variables du thème, écrites en entier).
const CHEV_COLORS = {todo: "var(--chev-todo)", doing: "var(--chev-doing)", done: "var(--chev-done)"};
// Symbole d'un chevron : blanc, ou sombre sur une couleur claire.
const CHEV_INKS = {todo: "var(--st-todo-on)", doing: "var(--st-incomplete-on)", done: "var(--st-passed-on)"};
// Boîte de l'accueil → icône.
export const SLOT_STEP = {requirements: "EX", plan: "PL", stdhl: "ST", robot: "RB", xml: "FE", justif: "JU", ft: "FT"};
export const stepIcon = code => code === "PL" ? PLAN_ICON : code === "JU" ? JUSTIF_ICON : document.querySelector(`.nav-item[data-tab="${STEP_TABS[code]}"] svg`)?.outerHTML ?? code;

// Titre de chaque page (sauf Accueil, aux titres numérotés) précédé de l'icône de la page dans la barre latérale,
// à la taille et à la couleur du texte.
for (const panel of document.querySelectorAll('[data-panel]:not([data-panel="check"])')) {
    const title = panel.querySelector(":scope > section > h2:first-child, :scope > section > .page-head > h2");
    const icon = document.querySelector(`.nav-item[data-tab="${panel.dataset.panel}"] svg`);
    if (!title || !icon || title.querySelector(".page-icon")) continue;
    const copy = icon.cloneNode(true);
    copy.classList.add("page-icon");
    title.prepend(copy);
}

// Exigences : NXV_TRACE_REQ_021, NXV_TRACE_REQ_024.
function renderTomeStates(states) {
    const steps = TOME_STEPS.filter(([, , , , key]) => !key || state.config?.[key]);
    // Légende : trois couleurs, les mêmes pour toutes les étapes (un rejet s'ouvre par le bouton Rapport de sa boîte).
    $("#tome-states-keys").innerHTML = states.length ? "<b>Étapes de traçabilité :</b>" + [["todo", "à faire"], ["doing", "incomplet"], ["done", "terminé"]].map(([c, text]) => `<span><i style="background: ${CHEV_COLORS[c]}"></i>${escapeHtml(text)}</span>`).join("") : "";
    // Dernier fichier d'une étape qui s'applique au tome (son tome, ou aucun pour un STDHL ou des fiches) et qui a un
    // rapport.
    const reportOf = (slot, tome) => state.records
        .filter(r => r.slot === slot && r.report && (!r.tome || r.tome.toLowerCase() === tome.toLowerCase()))
        .sort((a, b) => b.id - a.id)[0];
    $("#tome-states").innerHTML = [...states].sort((a, b) => byName(a.tome, b.tome)).map(({
                                                                                              tome,
                                                                                              has_requirements: loaded,
                                                                                              done: validated
                                                                                          }) => {
        const chevrons = steps.map(([code, step, slot, name]) => {
            // Validé (vert) : toutes les exigences attendues du tome ont franchi l'étape ; les exigences, dès qu'il en a.
            const done = step === "requirements" ? loaded : validated.includes(step);
            // En cours (jaune) : l'étape n'est pas validée, mais un fichier de l'étape s'applique déjà au tome.
            const file = loaded ? reportOf(slot, tome) : null;
            const status = done ? "done" : file ? "doing" : "todo";
            const title = `${name} : ${done ? "terminé" : file ? "incomplet — voir les exigences en défaut" : "à faire"}`;
            const list = status === "doing" && TOME_STEP_STAGE[step];
            return `<button type="button" class="chev" style="--chev: ${CHEV_COLORS[status]}; --chev-ink: ${CHEV_INKS[status]}"
        ${status === "todo" ? "disabled" : list ? `data-tome="${escapeHtml(tome)}" data-tome-stage="${list}" data-report="api/files/${file.id}/rapport"` : status === "done" ? 'tabindex="-1"' : ""}
        title="${escapeHtml(title)}" aria-label="${escapeHtml(title)}">${stepIcon(code)}</button>`;
        }).join("");
        return `<div class="tome-state" title="${escapeHtml(tome)}">
      <span class="label">${escapeHtml(tome)}</span><span class="chevrons">${chevrons}</span></div>`;
    }).join("");
}

// Étape d'un chevron -> étape de la vérification (STAGE_NAMES), pour lister ses exigences en défaut.
const TOME_STEP_STAGE = {plan: "plan", stdhl: "stdhl", robot: "robot", fiches: "xml"};

// Les exigences d'un tome en défaut à une étape (chevron incomplet cliqué), comme une tuile de l'étape : sans
// exigence à montrer (vérification pas encore là, étape non retenue), le rapport du fichier de l'étape s'ouvre.
// Exigence : NXV_TRACE_REQ_022.
function showTomeStage(button) {
    const {names, rows} = state.result ?? {};
    const k = names?.indexOf(STAGE_NAMES[button.dataset.tomeStage]) ?? -1;
    const tome = button.dataset.tome.toLowerCase();
    const own = k < 0 ? [] : rows.filter(r => (r.tome ?? "").toLowerCase() === tome);
    const shown = own.filter(r => !NOT_IN_TILE.has(r.statuses[k])).sort((a, b) => byName(a.id, b.id));
    if (!shown.length) return void window.open(button.dataset.report, "_blank", "noopener");
    const expected = own.filter(r => !NOT_AWAITED.has(r.statuses[k])).length;
    showRequirements(`${names[k]} — tome ${button.dataset.tome} — exigences en défaut`,
        `${plural(shown.length, "exigence")} sur ${expected} attendues du tome`, shown);
}

document.addEventListener("click", e => {
    const button = e.target.closest(".chev[data-tome-stage]");
    if (button) showTomeStage(button);
});

// Montre un message au-dessus des résultats.
export function showMessage(text) {
    const $msg = $("#msg");
    $msg.textContent = text;
    $msg.hidden = false;
}

// La release ne change que tant qu'aucun fichier n'est importé (le serveur le refuse aussi).
// La case « MOC utilisé » : elle se décoche toujours ; décochée (dans la configuration enregistrée), elle ne se coche
// plus dès qu'un fichier d'exigences est importé (ses exigences ont été lues sans MOC). Le MOC enregistré (pas celui en
// cours de saisie) masque ou montre ce qui le concerne.
// Exigence : NXV_PROCESS_REQ_005.
export function applyMoc() {
    const locked = state.config?.use_moc === false && state.records.some(r => r.slot === "requirements");
    const box = $("#cfg-use-moc");
    if (box) {
        box.disabled = locked;
        box.closest("label").title = locked ? "Des exigences sont importées, lues sans MOC : supprimer les fichiers d'exigences pour utiliser le MOC." : "";
    }
    document.body.classList.toggle("no-moc", state.config?.use_moc === false);
}

// Le champ Release est verrouillé dès qu'un fichier est importé, celui de la plateforme de niveau système dès qu'un
// STDHL est importé : le STDHL spécifie les tests de cette plateforme.
// Exigences : NXV_CONF_REQ_028, NXV_CONF_REQ_029.
export function lockRelease() {
    const $cfgRelease = $("#cfg-release");
    const loaded = state.records.length > 0;
    $cfgRelease.disabled = loaded;
    $cfgRelease.title = loaded ? "Des fichiers sont importés : les supprimer pour changer de release." : "";
    const $cfgSystem = $("#cfg-system-platform");
    const specified = state.records.some(r => r.slot === "stdhl");
    $cfgSystem.disabled = specified;
    $cfgSystem.title = specified ? "Des STDHL sont importés : les supprimer pour changer de plateforme de niveau système." : "";
    $("#cfg-system-lock").hidden = !specified;
}

// Montre la release de la base dans l'en-tête, suivie du nom de la base (boot).
// Exigences : NXV_GEN_REQ_006, NXV_CONF_REQ_034.
export function renderReleasePicker() {
    const $releaseName = $("#release-name");
    const release = state.config.release ?? "";
    $releaseName.textContent = release ? `Release ${release}` : "Release à définir";
    $releaseName.classList.toggle("missing", !release);
}

// Mémorise le dernier import d'une boîte (gardé dans ce navigateur seulement) : son texte (« import fct1 »,
// « complément fct1 », « import rejeté »), l'adresse de son rapport, s'il a été rejeté, et le nom du fichier (montré au
// survol).
function setLastLoad(slot, text, report = null, rejected = false, file = "") {
    prefs.lastLoad = {...prefs.lastLoad, [CARD_OF[slot] ?? slot]: {text, report, rejected, file}};
    writePrefs();
}

// ==================================================================================================================
// IMPORT DES FICHIERS ET RAFRAÎCHISSEMENT : refresh(), loadFiles(), rapports
// ==================================================================================================================
// Recharge tout depuis le serveur et lance la vérification.
// Exigence : NXV_TRACE_REQ_001.
export async function refresh() {
    // Recharge tout ce que montrent les pages, dans cet ordre : fichiers, contenus des documents, exigences ; puis chaque
    // page est redessinée et la vérification se lance.
    try {
        state.records = await store.list();
    } catch (e) {
        showMessage("Liste des fichiers indisponible : " + (e.message || e));
    }
    lockRelease();   // la release ne change que tant qu'aucun fichier n'est importé
    applyMoc();      // de même pour le MOC utilisé, dès qu'une exigence est importée
    await emit("config:process");
    try {
        [state.plansDb, state.stdhlDb, state.robotDb, state.fichesDb] = // Les contenus sont demandés en même temps.
            await Promise.all([store.getPlans(), store.getStdhl(), store.getRobot(), store.getFiches()]);
    } catch (e) {
        showMessage("Base indisponible : " + (e.message || e));
    }

    try {
        state.reqDb = await store.getRequirements();
    } catch (e) {
        showMessage("Base des exigences indisponible : " + (e.message || e));
    }
    // Faits techniques : avant les exigences, dont la page montre les faits de chacune.
    try {
        [state.faitsDb, state.justifsDb] = await Promise.all([store.getFaits(), store.getJustifs()]);
    } catch (e) {
        showMessage("Faits techniques ou justificatifs indisponibles : " + (e.message || e));
    }
    // Les exigences supprimées à la main restent dans la base (barrées) mais ne sont pas vérifiées.
    state.requirements = Object.entries(state.reqDb.tomes)
        .flatMap(([tome, t]) => t.requirements.filter(r => !r.deleted).map(r => ({...r, tome})));
    // Plans : contenu et lignes vérifiées donnés par le serveur ; tome et releases sont ceux choisis à l'import.
    state.plans = Object.values(state.plansDb.plans).map(p => ({
        id: p.file_id, name: p.name, tome: p.tome, releases: p.releases, rows: p.rows
    }));
    // STDHL et fiches : contenu donné par le serveur.
    state.stdhl = Object.values(state.stdhlDb.stdhl).map(d => ({
        id: d.file_id, name: d.name, tome: d.tome, releases: d.releases, rows: d.rows, issues: d.issues
    }));
    // Fiches Robot : contenu donné par le serveur.
    state.robot = Object.values(state.robotDb.robot).map(d => ({
        id: d.file_id, name: d.name, test: d.test, platform: d.platform, cases: d.cases, releases: d.releases,
        rows: d.rows, issues: d.issues
    }));
    // Résultats : fichiers XML, chacun de la plateforme choisie à son import.
    state.xmls = Object.values(state.fichesDb.fiches)
        .map(x => ({
            id: x.file_id,
            name: x.name,
            releases: x.releases,
            platform: x.platform ?? "",
            tome: x.tome,
            ids: x.ids,
            rows: x.rows ?? [],
            tests: x.tests ?? [],
            source: x.source,
            issues: x.issues ?? []   // anomalies du fichier (NXV_IMPORT_REQ_064)
        }));

    await drawPages();
    renderReportList();
    await check();
}

// Importe les fichiers déposés sur une boîte : analyse, demande du rattachement, puis enregistrement de chacun.
// Exigences : NXV_IMPORT_REQ_002, NXV_IMPORT_REQ_035, NXV_IMPORT_REQ_056.
// Ordre des fichiers d'un lot : leur nom, sans tenir compte des majuscules, les nombres dans l'ordre naturel (FCT2 avant
// FCT10) ; la même règle que la vérification (file_check.file_order, nexus_db.natural_key), pour le même ordre.
// Exigences : NXV_IMPORT_REQ_056, NXV_VERIF_REQ_011, NXV_GEN_REQ_008.
export function byFileName(a, b) {
    const parts = name => name.split(/(\d+)/).map((t, i) => i % 2 ? Number(t) : t.toLowerCase());
    const [x, y] = [parts(a.name), parts(b.name)];
    for (let i = 0; i < Math.min(x.length, y.length); i++) {
        if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;   // même place : deux nombres, ou deux textes
    }
    return x.length - y.length || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
}

// Un seul import à la fois (NXV_GEN_REQ_016) : la boîte dont le lot est en cours, fenêtres de choix comprises ; un
// second import, depuis une autre boîte ou une autre page, est refusé avec un message (le serveur refuse de même un
// enregistrement pendant un autre, venu d'un autre onglet ou d'un autre poste).
let importing = null;
const refusedDuring = new Set();   // boîtes refusées pendant l'import en cours : leur message s'efface à sa fin

// Exigence : NXV_GEN_REQ_016.
export async function loadFiles(slot, files) {
    if (importing) {
        const busy = document.querySelector(`.drop[data-slot="${CARD_OF[importing] ?? importing}"] .kind`);
        state.errors[slot] = `un import est déjà en cours (${busy?.firstChild?.textContent.trim() ?? importing}) : `
            + "attendre sa fin, puis recommencer";
        if (slot !== importing) refusedDuring.add(slot);
        void emit("boxes");   // sans recharger les données, que l'import en cours utilise
        return;
    }
    importing = slot;
    try {
        await importFiles(slot, files);
    } finally {
        importing = null;
        refusedDuring.forEach(s => delete state.errors[s]);
        if (refusedDuring.size) void emit("boxes");
        refusedDuring.clear();
    }
}

async function importFiles(slot, files) {
    files = [...files].sort(byFileName);   // importés dans l'ordre de leur nom, quel que soit l'ordre de la sélection
    const $itemsDialog = $("#items-dialog");
    const card = document.querySelector(`.drop[data-slot="${CARD_OF[slot] ?? slot}"]`);
    // Avancement dans la boîte : le rang et le nom du fichier en cours (« import 3/52 : nom »), pour qu'un long import ne
    // paraisse pas bloqué.
    const progress = (k, file) => {
        const name = card.querySelector(".name");
        name.textContent = `import ${k + 1}/${files.length} : ${file.name}`;
        name.title = name.textContent;
    };
    card.querySelector(".name").textContent = "Lecture…";
    const errors = [];
    let imported = 0, rejected = 0;   // bilan du lot (un import annulé ne compte pas)
    // Plans, STDHL et fiches appartiennent à un tome : les exigences doivent être importées d'abord.
    if (ATTACHED.has(slot) && !Object.keys(state.reqDb.tomes).length) {
        state.errors[slot] = "importer d'abord les exigences";
        return refresh();
    }
    // Premier import d'un STDHL ou d'une fiche Robot : la plateforme de niveau système est demandée ici plutôt que
    // refusée par le serveur. La release, donnée à la création de la base, n'est jamais demandée (NXV_CONF_REQ_028).
    const missing = await ensureSettings(slot);
    if (missing) {
        state.errors[slot] = missing;
        return refresh();
    }
    let platformChoice = null;   // plateforme du fichier de fiches précédent, proposée à nouveau pour le suivant
    const release = state.config.release;   // tout fichier est importé dans la release de la base
    // Plans : un tome concerné par plusieurs plans de la même sélection les fait tous refuser, comme dans la
    // vérification avant import (le serveur donne le tome de chaque plan : celui des exigences qu'il cite).
    const refusedPlans = new Set();
    if (slot === "plan" && files.length > 1) {
        const byTome = {};
        for (const [k, f] of [...files].entries()) {
            progress(k, f);
            let tome = "";
            try {
                tome = (await store.analyseFile(slot, f, await f.arrayBuffer())).tome_name || "";
            } catch { /* illisible : refusé plus bas, à son import */
            }
            if (tome) (byTome[tome] ??= []).push(f);
        }
        for (const [tome, same] of Object.entries(byTome)) {
            if (same.length < 2) continue;
            same.forEach(f => refusedPlans.add(f));
            errors.push(`tome ${tome} concerné par ${same.length} plans (${same.map(f => f.name).join(", ")}) : aucun n'est ` + "importé, n'en choisir qu'un");
        }
    }
    for (const [k, file] of [...files].entries()) {
        if (refusedPlans.has(file)) continue;
        progress(k, file);
        try {
            const buffer = await file.arrayBuffer();
            if (slot === "requirements") {
                // Le serveur lit le fichier : les feuilles d'abord, puis les exigences de la feuille choisie pour le tome
                // choisi.
                // Étapes d'un import d'exigences, chacune une fenêtre que l'utilisateur peut annuler : feuille et tome, numéros
                // répétés, conflits avec la base, puis les différences à approuver. Après chaque choix, le
                // serveur analyse à nouveau le fichier avec tous les choix faits jusque-là (`choices`), pour que la fenêtre
                // suivante montre le résultat.
                const first = await store.analyseRequirements(buffer, {name: file.name});
                const extra = await chooseImport(file.name, first.sheets);
                if (!extra) {
                    errors.push(`${file.name} — import annulé`);
                    continue;
                }
                const params = {sheet: extra.sheet ?? "", tome: extra.tome};
                // Seules les exigences de la release de la base sont importées (le serveur les filtre).
                let analysis = await store.analyseRequirements(buffer, params);
                if (!analysis.count && !analysis.outside?.length) {
                    errors.push(`${file.name} — aucune exigence trouvée dans la feuille « ${analysis.sheet} » : fichier non importé`);
                    continue;
                }
                // Lignes sans la release de la base : ignorées par le serveur, rien à choisir.
                const choices = {};
                if (!analysis.count) {
                    errors.push(`${file.name} — aucune exigence de la release ${state.config.release} à importer : fichier non importé`);
                    continue;
                }
                // Les lignes d'un numéro répété dans le fichier d'abord, puis les conflits avec la base.
                let picked = await chooseConflicts(file.name, analysis);
                if (picked?.row) {
                    choices.row = picked.row;
                    analysis = await store.analyseRequirements(buffer, params, choices);
                    picked = await chooseConflicts(file.name, analysis);
                }
                if (!picked) {
                    errors.push(`${file.name} — import annulé`);
                    continue;
                }
                Object.assign(choices, picked);
                if (Object.keys(choices).length) analysis = await store.analyseRequirements(buffer, params, choices);
                // Chaque nouvelle plateforme des délégations est confirmée avant d'être ajoutée à la liste ; le serveur
                // refuse l'import si l'une n'a pas été acceptée.
                const platforms = await confirmNewPlatforms(file.name, analysis.new_platforms);
                if (!platforms) {
                    errors.push(`${file.name} — nouvelle plateforme refusée : import annulé (corriger la délégation dans le fichier)`);
                    continue;
                }
                if (platforms.length) choices.platforms = platforms;
                // Exigences ajoutées à la main absentes du fichier : gardées par défaut, ou supprimées (NXV_GEN_REQ_053).
                const drop = await confirmManualRequirements(file.name, analysis.manual_absent);
                if (drop === null) {
                    errors.push(`${file.name} — import annulé`);
                    continue;
                }
                if (drop.length) choices.manual_delete = drop;
                // Un import qui laisse des faits techniques sans exigence : les supprimer ou les garder.
                const fate = await confirmOrphanFacts(file.name, analysis.orphan_facts);
                if (fate === null) {
                    errors.push(`${file.name} — import annulé`);
                    continue;
                }
                if (fate) choices.orphan_facts = fate;
                if (!await approveImport(file.name, extra, analysis)) {
                    errors.push(`${file.name} — import annulé`);
                    continue;
                }
                // L'import lui-même, avec chaque choix : le serveur le refuse si quelque chose n'est pas encore réglé.
                const summary = await store.importRequirementsFile(file, buffer, params, choices);
                state.config = await store.getConfig();   // un nouveau tome a pu rejoindre la configuration
                void emit("config:reload");
                setLastLoad(slot, `import ${summary.tome}`, summary.report ? `api/files/${summary.file_id}/rapport` : null, false, file.name);
                imported++;
                continue;
            }
            // Étapes d'un import de plan, STDHL ou fiches : une lecture pour refuser un fichier illisible avant de rien
            // demander ; pour des fiches, la plateforme d'où elles viennent (le seul choix : le tome se déduit des
            // exigences, la release est celle de la base) ; les plateformes inconnues d'un plan, les lignes à régler, et
            // l'import.
            const analysis = await store.analyseFile(slot, file, buffer);
            const fichesFile = slot === "xml";   // un fichier de résultats : sa plateforme est demandée
            if (fichesFile) {
                platformChoice = await choosePlatform(file.name, platformChoice, slot);
                if (!platformChoice) continue;   // annulé : la boîte garde son dernier import
            }
            // Plan : les délégations inconnues de la configuration sont d'abord proposées à l'ajout ; celles non ajoutées
            // sont ensuite réglées avec les autres lignes (une autre plateforme, ou la ligne ignorée).
            if (slot === "plan" && analysis.unknown_platforms?.length) {
                openItemsDialog("platforms", file.name, analysis.unknown_platforms);
                while ($itemsDialog.open) await new Promise(r => $itemsDialog.addEventListener("close", r, {once: true}));
            }
            // Fichier de plan ou de fiches : les lignes à régler, corrigées avec les valeurs attendues, ou ignorées.
            const settle = slot === "plan" || fichesFile ? (await store.analyseFile(slot, file, buffer, {releases: release})).to_confirm ?? [] : [];
            const decisions = settle.length ? await confirmPlanRows(file.name, settle, slot) : null;
            if (settle.length && !decisions) continue;   // annulé
            // Classeur de faits techniques : les faits ajoutés à la main qu'il ne contient pas, gardés ou supprimés.
            const manualFacts = slot === "ft" ? await confirmManualFacts(file.name, analysis.manual_absent) : [];
            if (manualFacts === null) {
                errors.push(`${file.name} — import annulé`);
                continue;
            }
            // Importé avec les décisions (et la plateforme des fiches) ; un message par fichier dit ce qui a été enregistré,
            // ignoré ou mérite une vérification.
            const result = await store.loadFile(slot, file, buffer, {
                releases: release,
                platform: fichesFile ? platformChoice : "", ...(decisions ? {decisions: JSON.stringify(decisions)} : {}),
                ...(manualFacts.length ? {manual_delete: manualFacts.join(",")} : {})
            });
            setLastLoad(slot, `${slot === "plan" ? "vérifié" : "import"} ${slot === "robot" ? result.test : result.tome || "tous les tomes"}`, result.report ? `api/files/${result.file_id}/rapport` : null, false, file.name);
            imported++;
        } catch (e) {
            // Rejeté par le serveur : la boîte le dit, avec le rapport de rejet de ce type de fichier ; une autre erreur
            // (serveur injoignable) reste un message.
            if (e.status === 400) {
                rejected++;
                setLastLoad(slot, slot === "plan" ? "plan rejeté" : "import rejeté", `api/rejects/${REJECT_KIND[slot]}`, true, file.name);
                await showReject(file.name, `api/rejects/${REJECT_KIND[slot]}`);   // le rapport, sans avoir à cliquer
            } else errors.push(`${file.name} — ${e.message || e}`);
        }
    }
    // Bilan du lot, gardé avec le dernier import de la boîte : la boîte n'est en rouge que si aucun fichier n'a été
    // importé (le dernier fichier, rejeté, ne la colore plus seul).
    // Exigence : NXV_IMPORT_REQ_057.
    const key = CARD_OF[slot] ?? slot;
    if (prefs.lastLoad?.[key]) {
        prefs.lastLoad[key] = {...prefs.lastLoad[key], batch: rejected ? {imported, rejected} : null,
            ...(rejected && imported ? {rejected: false} : {})};
        writePrefs();
    }
    // Messages des fichiers de cette boîte (refus, annulations, avertissements), montrés dessous après le
    // rafraîchissement.
    state.errors[slot] = errors.join(" ; ");
    await refresh();
}

// Montre le rapport du rejet d'un fichier, aussitôt, dans une fenêtre de la page ; attend qu'elle soit fermée (le
// rejet suivant remplace ce rapport).
// Exigence : NXV_IMPORT_REQ_011.
async function showReject(fileName, url) {
    $("#reject-title").textContent = `Import rejeté : ${fileName}`;
    $("#reject-frame").src = `${url}?t=${Date.now()}`;   // jamais la version gardée en cache d'un rejet précédent
    $("#reject-dialog").showModal();
    await new Promise(r => $("#reject-dialog").addEventListener("close", r, {once: true}));
}

$("#reject-close").addEventListener("click", () => $("#reject-dialog").close());
// Le rapport des tests de la livraison, dans un nouvel onglet. Exigence : NXV_GEN_REQ_026.
$("#about-test-report").addEventListener("click", () => window.open("api/test-report", "_blank", "noopener"));

/**
 * Fenêtre À propos : les versions données par le serveur (programme, base, Python, SQLite, système, paquets), le
 * navigateur et la couverture de test de la livraison, en texte simple pour être copiées telles quelles dans un message.
 */
// Icône d'un document (page cornée) des boutons de documentation.
const DOC_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6"/><path d="M8 13h8"/><path d="M8 17h5"/></svg>';

// Exigences : NXV_GEN_REQ_011, NXV_GEN_REQ_012, NXV_GEN_REQ_022, NXV_GEN_REQ_023, NXV_GEN_REQ_024, NXV_GEN_REQ_026.
async function openAbout() {
    $("#about-docs").innerHTML = "";
    $("#about-tests").hidden = true;
    $("#about-status").className = "cfg-status";
    $("#about-status").textContent = "";
    $("#about-text").textContent = "Chargement…";
    $("#about-dialog").showModal();
    try {
        const a = await request("api/about").then(r => r.json());
        const width = 22;
        const line = (label, value) => `${label.padEnd(width)}${value}`;
        // Les chiffres de la livraison installée ; une copie de développement n'en a pas.
        const coverage = a.test_coverage ? [
            `Couverture de test (${a.test_coverage.total} exigences à vérifier par Test) :`,
            ...a.test_coverage.statuses.map(s => line(`  ${s.label}`,
                `${String(s.count).padStart(4)}   ${s.percent.toLocaleString("fr-FR", {minimumFractionDigits: 1})} %`)),
        ] : [line("Couverture de test", "non disponible")];
        $("#about-text").textContent = [
            line("Programme NEXUS-V", `version ${a.program_version}`),
            line("Base NEXUS-V", `version ${a.base_version}`),
            line("Commit du code", a.commit),
            line("Python", a.python),
            line("SQLite", a.sqlite),
            line("Système", a.system),
            line("Navigateur", navigator.userAgent),
            "",
            "Paquets Python :",
            ...a.packages.map(p => line(`  ${p.name}`, p.version)),
            "",
            ...coverage,
        ].join("\n");
        // Le rapport des tests de la livraison, à côté de la couverture : seulement quand la livraison l'a.
        $("#about-tests").hidden = !a.test_report;
        // Un bouton par document ; un document absent du dossier documentation reste grisé.
        $("#about-docs").innerHTML = `<span class="hint">Documentation :</span>` + (a.documents ?? []).map(d => `<button type="button" class="small with-icon" data-doc="${escapeHtml(d.key)}" ${d.available ? `title="Ouvrir ${escapeHtml(d.file)}"` : `disabled title="${escapeHtml(d.file)} absent du dossier documentation"`}>${DOC_ICON}${escapeHtml(d.label)}</button>`).join("");
    } catch (e) {
        $("#about-text").textContent = `Versions indisponibles : ${e.message || e}`;
    }
}

/**
 * Note de livraison (fichier texte du programme) mise en forme : titre souligné de « = », parties soulignées de
 * « - », lignes « Nom : valeur » de l'en-tête, puces « - », et la liste des commits en police fixe.
 */
function releaseNoteHtml(text) {
    const lines = text.split(/\r?\n/);
    const out = [];
    let list = null;
    let commits = false;
    const close = () => { if (list) { out.push(`</${list}>`); list = null; } };
    for (let k = 0; k < lines.length; k++) {
        const line = lines[k];
        const under = (lines[k + 1] || "").trim();
        if (line.trim() && /^=+$/.test(under)) {
            close(); out.push(`<h3 class="note-title">${escapeHtml(line)}</h3>`); k++; continue;
        }
        if (line.trim() && /^-{3,}$/.test(under)) {
            close();
            commits = line.startsWith("Commits depuis");
            out.push(`<h4>${escapeHtml(line)}</h4>`); k++; continue;
        }
        if (!line.trim()) { close(); continue; }
        if (commits) {
            if (list !== "pre") { close(); out.push('<pre class="note-commits">'); list = "pre"; }
            out.push(escapeHtml(line) + "\n");
        } else if (line.startsWith("- ")) {
            if (list !== "ul") { close(); out.push("<ul>"); list = "ul"; }
            out.push(`<li>${escapeHtml(line.slice(2))}</li>`);
        } else if (line.startsWith("Approuvée le ")) {
            close(); out.push(`<p class="note-approved">✔ ${escapeHtml(line)}</p>`);
        } else if (/^[^:]{3,30} : /.test(line)) {
            close(); out.push(`<p class="note-meta">${escapeHtml(line)}</p>`);
        } else {
            close(); out.push(`<p>${escapeHtml(line)}</p>`);
        }
    }
    close();
    return out.join("");
}

async function openReleaseNote() {
    $("#note-text").textContent = "Chargement…";
    $("#note-dialog").showModal();
    try {
        const text = await request("api/release-note").then(r => r.text());
        $("#note-text").innerHTML = releaseNoteHtml(text);
    } catch (e) {
        // Pas de note (copie sans note, ou version jamais livrée) : la fenêtre le dit, le bouton reste toujours là.
        $("#note-text").textContent = e.status === 404 ? "Aucune note de livraison pour cette version."
            : `Note de livraison indisponible : ${e.message || e}`;
    }
}

$("#about-note").addEventListener("click", () => void openReleaseNote());
// Documentation : le serveur ouvre le document sur le poste.
$("#about-docs").addEventListener("click", async e => {
    const button = e.target.closest("[data-doc]");
    if (!button) return;
    try {
        await request("api/documentation/open", jsonOptions("POST", {name: button.dataset.doc}));
        $("#about-status").className = "cfg-status ok";
        $("#about-status").textContent = `${button.textContent.trim()} ouvert`;
    } catch (err) {
        $("#about-status").className = "cfg-status ko";
        $("#about-status").textContent = (err.message || String(err));
    }
});
$("#note-close").addEventListener("click", () => $("#note-dialog").close());
$("#about-open").addEventListener("click", () => void openAbout());
$("#about-avatar").addEventListener("click", () => void openAbout());
$("#about-close").addEventListener("click", () => $("#about-dialog").close());
$("#about-copy").addEventListener("click", async () => {
    try {
        await navigator.clipboard.writeText($("#about-text").textContent);
        $("#about-status").textContent = "Copié.";
    } catch {
        $("#about-status").textContent = "Copie impossible : sélectionner le texte et le copier.";
    }
});

// Ouvre le rapport de l'import d'un fichier dans une nouvelle fenêtre.
// Exigence : NXV_IMPORT_REQ_010.
export function openReport(id) {
    window.open(`api/files/${id}/rapport`, "_blank", "noopener");
}

// Dans chaque boîte de l'accueil, sous son icône, la liste de ses fichiers importés qui ont un rapport, le plus récent
// d'abord.
// Exigence : NXV_IMPORT_REQ_010.
function renderReportList() {
    for (const card of document.querySelectorAll(".drop")) {
        const slot = card.dataset.slot;
        const files = state.records.filter(r => r.report && r.slot === slot).sort((a, b) => b.id - a.id);
        const label = escapeHtml(`Rapports : ${SLOT_NAMES[slot] ?? slot}${files.length ? "" : " (aucun)"}`);
        card.querySelector(".reports").innerHTML = `<select data-report-list="${slot}" title="${label}" aria-label="${label}" ${files.length ? "" : "disabled"}>
            <option value="">${files.length ? "Rapport…" : "Aucun"}</option>
            ${files.map(r => `<option value="${r.id}">${escapeHtml(r.name)}${r.tome ? ` — ${escapeHtml(r.tome)}` : ""}</option>`).join("")}</select>`;
    }
}

// Choisir un fichier dans une liste ouvre son rapport ; la liste revient ensuite à « Rapport… ».
for (const row of [".chain", "#chain-below"]) $(row).addEventListener("change", e => {
    const list = e.target.closest("[data-report-list]");
    if (!list) return;
    const id = list.value;
    list.value = "";
    if (id) openReport(id);
});
