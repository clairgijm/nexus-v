/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Constantes, état partagé (state), préférences gardées dans le navigateur, petits outils, inscription des pages et
// événements entre modules.
// Exigence : NXV_CONC_REQ_047.
/** @typedef {import("./serveur.js").ConfigDraft} ConfigDraft */
/** @typedef {import("./serveur.js").VerificationResult} VerificationResult */

// ==================================================================================================================
// CONSTANTES ET ÉTAT DE LA PAGE : étapes, emplacements, état partagé, petits outils
// ==================================================================================================================
const SOURCE_NAME = "Exigences";
export const STAGES = ["plan", "stdhl", "robot", "xml"];
// Exigence : NXV_PROCESS_REQ_001.
export const STAGE_NAMES = {plan: "Plan d'acceptation", stdhl: "STDHL", robot: "Robot", xml: "Résultats"};
// Deux types de fichiers hors des étapes du processus : les justificatifs et les faits techniques.
export const SLOT_NAMES = {requirements: SOURCE_NAME, ...STAGE_NAMES, justif: "Justificatifs", ft: "Faits techniques"};
export const MULTI_SLOTS = new Set(["requirements", "plan", "stdhl", "robot", "xml", "justif", "ft"]);   // plusieurs fichiers à la fois
// Fichiers rattachés, à l'import, à un tome (avec des exigences) et à des releases ; ils sont tous utilisés (pas de
// « Utilisé »).
export const ATTACHED = new Set(["plan", "stdhl", "robot", "xml", "justif", "ft"]);
// Emplacements sans boîte à eux (aucun aujourd'hui) : {emplacement: boîte où ses fichiers sont déposés}.
export const CARD_OF = {};
// Type de fichier d'une boîte, pour son rapport de rejet (api/rejects/<type>).
export const REJECT_KIND = {
    requirements: "requirements", plan: "plans", stdhl: "stdhl", robot: "robot", xml: "fiches", justif: "justifs", ft: "faits"
};
export const SLOTS_OF_CARD = {};   // boîte qui prend plusieurs emplacements : {boîte: [emplacements]} (aucune aujourd'hui)
// Adresses de leurs classes.
export const ATTACHED_API = {plan: "plans", stdhl: "stdhl", robot: "robot", xml: "fiches", justif: "justifs", ft: "faits"};
// Releases sélectionnées dans l'en-tête : chaque vue ne montre que ce qui s'y applique (rien de sélectionné = tout).
export const inSelection = releases => !selectedReleases.size || (releases ?? []).some(x => selectedReleases.has(x));
export const selectionNote = (shown, total, noun) => selectedReleases.size && shown < total ? ` — filtré sur ${selectedReleases.size > 1 ? "les releases" : "la release"} ${[...selectedReleases].sort(byName).join(", ")} :` + ` ${plural(shown, noun)} sur ${total}` : "";

// Configuration utilisée quand la page est ouverte sans le serveur (la même que configuration.py).

// Forme comparable d'un libellé : sans accents, en minuscules, espaces simples.
export const fold = s => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/\s+/g, " ").trim().toLowerCase();
export const state = {
    records: [],         // fichiers connus du magasin, voir la section du magasin
    cache: {},           // id d'enregistrement → données extraites, ou { error }
    errors: {},          // emplacement → erreur du dernier envoi
    reqDb: {tomes: {}},   // exigences enregistrées par tome (voir requirements_db.py)
    plansDb: {plans: {}},   // contenu des plans d'acceptation, par n° de fichier (voir plans_db.py)
    lostStage: "",           // page d'accueil : étape où les exigences montrées sont perdues ("" = toutes)
    chartSlots: {},          // emplacement de couleur de chaque catégorie, par camembert
    stdhlDb: {stdhl: {}},   // contenu des STDHL, par n° de fichier (voir stdhl_db.py)
    robotDb: {robot: {}},   // contenu des fiches Robot, par n° de fichier (voir robot_db.py)
    justifsDb: {justifs: []},   // justificatifs et leurs méthodes (voir justifs_db.py)
    fichesDb: {fiches: {}}, // numéros d'exigence des fichiers de fiches, par n° de fichier (voir fiches_db.py)
    requirements: [],    // chaque exigence de la base : { id, title, releases, iadt, moc, delegation, validation, is_key, is_special, tome }
    plans: [],           // plans d'acceptation utilisés : { name, text, rows }
    stdhl: [],           // documents STDHL utilisés : { name, tome, rows, issues }
    robot: [],           // fiches Robot : { id, name, test, platform, cases, rows, issues }
    xml: null,           // Résultats utilisés : { name, text }
    config: {},          // lue sur le serveur au démarrage de la page
    draft: /** @type {?ConfigDraft} */ (null),   // configuration en cours de modification dans l'onglet Configuration
    result: /** @type {?VerificationResult} */ (null),
};
export const $ = s => document.querySelector(s);
export const escapeHtml = s => String(s ?? "").replace(/[&<>"]/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"
}[c]));

// Sévérités d'un fait technique : valeur enregistrée → nom montré (faits_db.SEVERITIES).
// Exigences : NXV_FT_REQ_009, NXV_FT_REQ_010.
export const FACT_SEVERITIES = {bloquant: "Bloquant", majeur: "Majeur", mineur: "Mineur"};

// L'étiquette de la sévérité d'un fait technique, à côté de lui : son nom, sur la couleur d'un état (classe sev-*,
// nexus-v.css) — échec pour Bloquant, PARTIEL pour Majeur, Incomplet pour Mineur.
// Exigence : NXV_FT_REQ_010.
export function severityLabel(fact) {
    const name = FACT_SEVERITIES[fact?.severity];
    return name ? `<span class="badge sev sev-${fact.severity}">${name}</span>` : "";
}

// Préférences gardées d'une session à l'autre
// v3 : les versions précédentes gardaient l'expression régulière par défaut elle-même, ce qui masquait les changements
// ultérieurs de la configuration.
const PREFS_KEY = "verif-coherence-prefs-v3";

// ==================================================================================================================
// PRÉFÉRENCES GARDÉES DANS LE NAVIGATEUR : localStorage
// ==================================================================================================================
// Choix de ce navigateur, gardés dans localStorage.
function readPrefs() {
    try {
        return JSON.parse(localStorage.getItem(PREFS_KEY)) || {};
    } catch {
        return {};
    }
}

// Mémorise les releases sélectionnées dans l'en-tête.
export function writePrefs() {
    Object.assign(prefs, {releases: [...selectedReleases]});
    try {
        localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
    } catch { /* stockage indisponible */
    }
}

export const prefs = readPrefs();

// En-tête rempli d'après la configuration une fois chargée.
// Exigence : NXV_GEN_REQ_010.
export function applyConfigDefaults() {
    $("#slogan").textContent = state.config.slogan;
}

// ==================================================================================================================
// ACCUEIL : STATISTIQUES : verdict, tuiles, camemberts, exigences en défaut, liste d'une part
// ==================================================================================================================
// Parts des exigences qualifiées et hors scope : montrées ou masquées dans tous les affichages (Configuration >
// Exigences, show_qualified et show_out_of_scope). Renvoie les parts montrées, chacune avec son rang d'origine (at) et
// son pourcentage recalculé sur les parts montrées.
const ENDED_LABELS = {show_qualified: "Qualifiée", show_out_of_scope: "Hors scope"};

// Exigence : NXV_STAT_REQ_013.
export function visibleParts(parts) {
    const hidden = Object.entries(ENDED_LABELS).filter(([name]) => state.config?.[name] === false).map(([, label]) => label);
    const shown = parts.map((p, at) => ({...p, at: p.at ?? at})).filter(p => !hidden.includes(p.label));
    if (shown.length === parts.length) return shown;
    const total = shown.reduce((n, p) => n + p.count, 0);
    return shown.map(p => ({...p, percent: total ? Math.round(1000 * p.count / total) / 10 : 0}));
}

// Camembert donné par le serveur ; une catégorie garde sa couleur quand un filtre en retire d'autres (emplacements
// donnés une fois, dans l'ordre d'apparition), et les parts « rien trouvé » sont grises.
// Palette du jeu de couleurs utilisé, pour ce qui n'a pas de couleur dans un référentiel.
// Exigence : NXV_CONF_REQ_023.
export const chartPalette = () => state.config[`palette_${state.config.color_set}`];

// Numéro d'exigence cliquable : ouvre sa traçabilité (gestionnaire commun, près de openTrace). `known` faux (numéro
// absent de la base) : simple texte.
// Le numéro reste du texte ; l'icône à côté (une loupe sur un chemin) ouvre la traçabilité.
const TRACE_ICON = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"
  stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="7.5"/><path d="M15.5 15.5 21.5 21.5"/>
  <path d="M6 12.5 8.5 9l2.5 2.5L14 7.5" stroke-width="1.6"/><circle cx="6" cy="12.5" r="1" fill="currentColor"
  stroke="none"/><circle cx="14" cy="7.5" r="1" fill="currentColor" stroke="none"/></svg>`;
// Exigence : NXV_SCHEMA_REQ_001.
export const traceLink = (id, title = "", known = true) => `<span class="req-id"${title ? ` title="${escapeHtml(title)}"` : ""}>${escapeHtml(id)}</span>` + (known ? `<button type="button" class="req-trace" data-req-trace="${escapeHtml(id)}" title="Traçabilité de ${escapeHtml(id)}"
        aria-label="Traçabilité de ${escapeHtml(id)}">${TRACE_ICON}</button>` : "");

// Résultat des tests d'une exigence, en étiquette (PASSED vert, PARTIALLY PASSED vert clair, FAILED rouge, NOT RUN gris) : celui de toutes les
// plateformes qui la couvrent (FAILED dès qu'un test a échoué), le détail par plateforme au survol ; avec `platform`,
// celui des seules fiches de cette plateforme. Vide sans fiche qui la couvre.
export function resultTag(r, platform) {
    const value = platform ? r.results_by?.[platform] : r.fiche_result;
    if (!value) return "";
    const detail = platform ? `${platform} : ${value}` : Object.entries(r.results_by ?? {}).map(([p, v]) => `${p} : ${v}`).join(", ");
    return `<span class="tag ${value.toLowerCase().replace(/[ _]/g, "-")}" title="${escapeHtml(detail)}">${escapeHtml(value.replace("_", " "))}</span>`;
}

// Les exigences d'une étape qui ne sont pas OK alors qu'elles y sont attendues (tuile cliquée) : manquantes, test
// manquant, plan à réimporter, sans document... ; celles qui ne sont pas attendues à l'étape (qualifiées, hors scope,
// d'une autre plateforme, par Analyse ou Inspection sans document ou à justifier) et celles à importer n'y sont pas,
// comme dans le calcul de la tuile.
// Exigences : NXV_TRACE_REQ_013, NXV_TRACE_REQ_014.
export const NOT_AWAITED = new Set(["qualified", "scope", "other", "free", "justify"]);
export const NOT_IN_TILE = new Set(["ok", "wait", ...NOT_AWAITED]);

export const selectedReleases = new Set();   // plus de sélection de releases : tout est vérifié

// ==================================================================================================================
// EN-TÊTE ET BOÎTES D'IMPORT : MOC, release, boîtes, dernier import
// ==================================================================================================================
// Noms triés par ordre alphabétique, nombres dans l'ordre naturel (VS2 avant VS10).
// Exigence : NXV_GEN_REQ_008.
export const byName = (a, b) => a.localeCompare(b, "fr", {numeric: true});
// Une liste de noms (tomes, plateformes…) dans l'ordre alphabétique, les numéros dans l'ordre naturel (fct2 avant
// fct10), pour les menus et listes de choix.
export const sortedNames = names => [...names].sort(byName);

// Faits techniques et justificatifs : utilisés ou non (onglet Général). Non utilisés, la page les masque (classes
// faits-part et justifs-part) et fait comme s'il n'y en avait pas ; la base les garde.
// Exigences : NXV_PROCESS_REQ_007, NXV_PROCESS_REQ_008.
export const faitsUsed = () => state.config?.use_faits !== false;
export const justifsUsed = () => state.config?.use_justifs !== false;
export const shownFaits = () => faitsUsed() ? state.faitsDb : null;

export function applyUses() {
    document.body.classList.toggle("no-faits", !faitsUsed());
    document.body.classList.toggle("no-justifs", !justifsUsed());
}

// Zones de dépôt : noms des fichiers utilisés, ou la dernière erreur.
// Contenu d'un fichier de plan, STDHL ou fiches dans la base.
export const stored = r => ["justif", "ft"].includes(r.slot) || (r.slot === "plan" ? state.plansDb.plans[r.id] : r.slot === "stdhl" ? state.stdhlDb.stdhl[r.id] : r.slot === "robot" ? state.robotDb.robot[r.id] : state.fichesDb.fiches[r.id]);

// « 1 ligne », « 3 lignes » (singulier jusqu'à 1, comme en français).
export const plural = (n, singular, several = singular + "s") => `${n} ${n > 1 ? several : singular}`;
export const EMPTY_VALUE = "(Vides)";                 // libellé d'une valeur vide dans un filtre, comme Excel

// Résultat des tests de chaque exigence, donné par la dernière vérification (le même que sur l'accueil et dans le
// rapport) : "tome, numéro" -> ligne de la vérification. NOT RUN pour une exigence non couverte ; vide pour une exigence
// qualifiée, hors scope ou supprimée.
let testResults = new Map();
export const resultKey = r => `${r.tome}\n${r.id}`;
export const testResultOf = r => testResults.get(resultKey(r)) ?? {};
export const frDate = d => d.split("-").reverse().join("/");
// Date et heure du journal (AAAA-MM-JJ HH:MM:SS) telles qu'affichées : JJ/MM/AAAA HH:MM.
// Exigence : NXV_GEN_REQ_017.
export const frDateTime = d => `${frDate(d.slice(0, 10))} ${d.slice(11, 16)}`;
export const pctOf = (n, d) => d ? 100 * n / d : null;

// Résultats des tests de la dernière vérification, par exigence (resultKey) : remplacés par la page Exigences.
export function setTestResults(results) {
    testResults = results;
}

// Pages inscrites et événements entre modules. Un module commun ne connaît aucune page : refresh() fait dessiner les
// pages inscrites (drawPages), et un module annonce ce qui vient de changer (emit) aux modules qui s'y sont abonnés
// (on) ; les abonnés sont appelés dans l'ordre de leur abonnement, la promesse rendue attend les abonnés asynchrones.
// Exigence : NXV_CONC_REQ_047.
const pages = new Map();       // nom de la page -> fonction de dessin
const listeners = {};          // événement -> abonnés

export function registerPage(name, draw) {
    pages.set(name, draw);
}

export function drawPages() {
    return Promise.all([...pages.values()].map(draw => draw()));
}

export function on(event, listener) {
    (listeners[event] ??= []).push(listener);
}

export function emit(event, ...args) {
    return Promise.all((listeners[event] ?? []).map(listener => listener(...args)));
}
