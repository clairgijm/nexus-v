/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Code de la page NEXUS-V (Verification_coherence.html) : import des fichiers, vérification, statistiques,
// évolution, configuration et tables de la base, par l'API du serveur (serveur.py). Script classique, chargé en
// fin de page : les éléments de la page existent déjà quand il s'exécute.
// Exigences : NXV_CONC_REQ_005, NXV_CONC_REQ_008, NXV_CONC_REQ_012.
//
// Sommaire. L'ordre des sections est celui de l'exécution au chargement : n'en déplacer une qu'après avoir vérifié
// qu'aucun code exécuté au chargement n'y utilise une constante définie plus bas.
//    1. Constantes et état de la page : étapes, emplacements, état partagé, petits outils
//    2. Préférences gardées dans le navigateur : localStorage
//    3. Appels au serveur : le magasin (store) : fichiers, configuration, base
//    4. Vérification : check() et l'avancement des tomes
//    5. Accueil : statistiques : verdict, tuiles, camemberts, exigences en défaut, liste d'une part
//    6. Accueil : vérification avant import : loupes des boîtes, rapport de vérification
//    7. Fenêtres d'import : export Excel, choix du tome et de la feuille, plateforme, différences, conflits, lignes de plan
//    8. En-tête et boîtes d'import : MOC, release, boîtes, dernier import
//    9. Page Exigences : tableau et filtres
//   10. Page Faits techniques : liste, ajout, modification
//   11. Page Statistiques : barres par tome et par plateforme, onglet Couverture
//   12. Exigences : modifications à la main : ajout, modification, suppression, fait technique
//   13. Pages STDHL, Robot et Résultats : tableaux, recherche, résultats modifiés
//   14. Page Fichiers : liste par type, sélection, suppression
//   15. Page Tables de la base : un onglet par table, lignes modifiables
//   16. Import des fichiers et rafraîchissement : refresh(), loadFiles(), rapports
//   17. Fenêtre des nouveaux référentiels : plateformes et autres valeurs inconnues à ajouter
//   18. Suppression d'un fichier : et dépôt d'un fichier sur une boîte
//   19. Page Configuration : brouillon, onglets, enregistrement, dossier des fichiers
//   20. Navigation entre les pages : menu de gauche, recherche, exports
//   21. Page Évolution : relevés, tuiles, courbes, barres des résultats
//   22. Page Journal : entrées filtrées
//   23. Traçabilité d'une exigence : fenêtre et traits entre les colonnes
//   24. Schéma des tables : boîtes et liens
//   25. Démarrage : hauteur du bandeau, menu des bases, base fermée, premier chargement

// ==================================================================================================================
// 1. CONSTANTES ET ÉTAT DE LA PAGE : étapes, emplacements, état partagé, petits outils
// ==================================================================================================================
const SOURCE_NAME = "Exigences";
const STAGES = ["plan", "stdhl", "robot", "xml"];
// Exigence : NXV_PROCESS_REQ_001.
const STAGE_NAMES = {plan: "Plan d'acceptation", stdhl: "STDHL", robot: "Robot", xml: "Résultats"};
// Deux types de fichiers hors des étapes du processus : les justificatifs et les faits techniques.
const SLOT_NAMES = {requirements: SOURCE_NAME, ...STAGE_NAMES, justif: "Justificatifs", ft: "Faits techniques"};
const MULTI_SLOTS = new Set(["requirements", "plan", "stdhl", "robot", "xml", "justif", "ft"]);   // plusieurs fichiers à la fois
// Fichiers rattachés, à l'import, à un tome (avec des exigences) et à des releases ; ils sont tous utilisés (pas de
// « Utilisé »).
const ATTACHED = new Set(["plan", "stdhl", "robot", "xml", "justif", "ft"]);
// Emplacements sans boîte à eux (aucun aujourd'hui) : {emplacement: boîte où ses fichiers sont déposés}.
const CARD_OF = {};
// Type de fichier d'une boîte, pour son rapport de rejet (api/rejects/<type>).
const REJECT_KIND = {
    requirements: "requirements", plan: "plans", stdhl: "stdhl", robot: "robot", xml: "fiches", justif: "justifs", ft: "faits"
};
const SLOTS_OF_CARD = {};   // boîte qui prend plusieurs emplacements : {boîte: [emplacements]} (aucune aujourd'hui)
// Adresses de leurs classes.
const ATTACHED_API = {plan: "plans", stdhl: "stdhl", robot: "robot", xml: "fiches", justif: "justifs", ft: "faits"};
// Releases sélectionnées dans l'en-tête : chaque vue ne montre que ce qui s'y applique (rien de sélectionné = tout).
const inSelection = releases => !selectedReleases.size || (releases ?? []).some(x => selectedReleases.has(x));
const selectionNote = (shown, total, noun) => selectedReleases.size && shown < total ? ` — filtré sur ${selectedReleases.size > 1 ? "les releases" : "la release"} ${[...selectedReleases].sort(byName).join(", ")} :` + ` ${plural(shown, noun)} sur ${total}` : "";


// Configuration utilisée quand la page est ouverte sans le serveur (la même que configuration.py).

// Forme comparable d'un libellé : sans accents, en minuscules, espaces simples.
const fold = s => String(s ?? "").normalize("NFD").replace(/[̀-ͯ]/g, "").replace(/\s+/g, " ").trim().toLowerCase();

// Forme des réponses du serveur (JSDoc) : les champs lus par la page, pour l'éditeur et le contrôle du code.
/**
 * @typedef {Object} PieChart  Camembert de la vérification (verification.py, _chart).
 * @property {string} title
 * @property {string} hint
 * @property {Array<*>} parts  {label, count, percent, neutral, ids, color}
 * @property {string} [column]  les camemberts de même colonne (IADT et MOC) sont empilés
 * @property {string} [platform]  plateforme d'un camembert par plateforme (platform_tome_charts)
 */
/**
 * @typedef {Object} VerificationResult  Réponse de api/verification (verification.py).
 * @property {string[]} names  étapes de la vérification
 * @property {Array<*>} rows
 * @property {{kind: string, text: string}} verdict
 * @property {Array<*>} tiles
 * @property {PieChart[]} chats
 * @property {Array<*>} defects
 * @property {Array<*>} lost
 * @property {Object<string, string>} status_labels  libellé de chaque statut
 * @property {PieChart[]} platform_tome_charts
 */
/**
 * @typedef {Object} RequirementsBase  Réponse de api/requirements (requirements_db.py).
 * @property {Object<string, *>} tomes
 * @property {Object<string, string>} [validation_states]  libellé de chaque état de validation
 * @property {Array<*>} [distribution]  part de chaque tome : {tome, color, …}
 * @property {Array<*>} [delegation_shares]
 * @property {Array<*>} [platform_shares]
 * @property {Array<*>} [iadt_shares]
 * @property {Array<*>} [tome_iadt_shares]
 */
/**
 * @typedef {Object} NexusConfig  Réponse de api/config (configuration.py) : réglages de config.json, plus :
 * @property {string[]} [system_platforms]  plateformes possibles comme plateforme de niveau système
 * @property {Object<string, *>} [header_fields]  champs connus des en-têtes de tableaux
 */
/**
 * @typedef {Object} FileAnalysis  Réponse d'une analyse de fichier (api/…/analyse).
 * @property {string[]} [sheets]  feuilles d'un classeur
 * @property {string} [tome_name]
 * @property {Array<*>} [to_confirm]
 * @property {boolean} [tome_exists]
 * @property {number} [count]
 * @property {Array<*>} [repeated]
 * @property {?{added: Array<*>, updated: Array<*>, removed: Array<*>}} [diff]
 */
/**
 * @typedef {Object} JournalEntry  Ligne de api/journal (journal.py).
 * @property {string} journal  « NEXUS-V » (journal du programme) ou le nom de la base
 * @property {string} date
 * @property {string} category
 * @property {string} level
 * @property {string} message
 */
/**
 * @typedef {Object} JournalAnswer  Réponse de api/journal (journal.py).
 * @property {JournalEntry[]} entries  du plus récent au plus ancien
 * @property {string[]} files  chemins des journaux : nexus-v.log (programme), base.log (base ouverte)
 * @property {boolean} truncated  vrai quand seules les entrées les plus récentes sont données
 */
/**
 * @typedef {Object} ReleveTome  Chiffres d'un tome dans un relevé (releves_db.py) ; résultats à null pour un relevé
 * enregistré avant qu'ils soient relevés.
 * @property {string} tome
 * @property {number} requirements
 * @property {number} expected
 * @property {number} stdhl
 * @property {number} fiches
 * @property {?number} passed
 * @property {?number} partial
 * @property {?number} failed
 * @property {?number} not_run
 * @property {?number} not_covered
 * @property {number} [covered]  calculé par la page (loadReleves)
 */
/**
 * @typedef {Object} Releve  Relevé des statistiques de la plateforme de niveau système (releves_db.py).
 * @property {number} id
 * @property {string} date
 * @property {string} time
 * @property {string} release
 * @property {string} platform
 * @property {boolean} stdhl
 * @property {number} fiches
 * @property {number} tests
 * @property {number} test_cases
 * @property {ReleveTome[]} tomes
 */
/** @typedef {{releves: Releve[]}} RelevesAnswer  Réponse de api/releves (releves_db.py). */
/**
 * @typedef {Object} ConfigDraft  Configuration en cours de modification (toDraft) ; une ligne de référentiel finit par
 * son nom enregistré.
 * @property {Array<Array<*>>} platforms  lignes : nom, nom enregistré
 * @property {Object<string, string[]>} colors  couleur de chaque ligne, par référentiel
 * @property {Object<string, *>} colorVars  couleurs des deux jeux (COLOR_VARS)
 * @property {Array<Array<*>>} tomes  lignes : nom, nom enregistré
 * @property {string[]} tomeDescriptions
 * @property {Array<string[]>} iadt  lignes : code, libellé, code enregistré
 * @property {string[]} platformLabels
 * @property {Array<string[]>} mocs  lignes : code, description, code enregistré
 * @property {Object<string, *>} vars  réglages simples (SCALAR_VARS)
 * @property {Object<string, Array<*>>} headers  en-têtes de tableaux (HEADER_SETTINGS)
 * @property {Array<*>} rules  règles : IADT, liste des MOC attendus
 */
const state = {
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
const $ = s => document.querySelector(s);
const escapeHtml = s => String(s ?? "").replace(/[&<>"]/g, c => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"
}[c]));

// Sévérités d'un fait technique : valeur enregistrée → nom montré (faits_db.SEVERITIES).
// Exigences : NXV_FT_REQ_009, NXV_FT_REQ_010.
const FACT_SEVERITIES = {bloquant: "Bloquant", majeur: "Majeur", mineur: "Mineur"};

// L'étiquette de la sévérité d'un fait technique, à côté de lui : son nom, sur la couleur d'un état (classe sev-*,
// nexus-v.css) — échec pour Bloquant, PARTIEL pour Majeur, Incomplet pour Mineur.
// Exigence : NXV_FT_REQ_010.
function severityLabel(fact) {
    const name = FACT_SEVERITIES[fact?.severity];
    return name ? `<span class="badge sev sev-${fact.severity}">${name}</span>` : "";
}

// Préférences gardées d'une session à l'autre
// v3 : les versions précédentes gardaient l'expression régulière par défaut elle-même, ce qui masquait les changements
// ultérieurs de la configuration.
const PREFS_KEY = "verif-coherence-prefs-v3";

// ==================================================================================================================
// 2. PRÉFÉRENCES GARDÉES DANS LE NAVIGATEUR : localStorage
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
function writePrefs() {
    Object.assign(prefs, {releases: [...selectedReleases]});
    try {
        localStorage.setItem(PREFS_KEY, JSON.stringify(prefs));
    } catch { /* stockage indisponible */
    }
}

const prefs = readPrefs();

// En-tête rempli d'après la configuration une fois chargée.
// Exigence : NXV_GEN_REQ_010.
function applyConfigDefaults() {
    $("#slogan").textContent = state.config.slogan;
}

// ==================================================================================================================
// 3. APPELS AU SERVEUR : le magasin (store) : fichiers, configuration, base
// ==================================================================================================================
// Magasin : fichiers et configuration gardés par serveur.py dans son dossier des fichiers,
// ou en mémoire quand la page est ouverte sans le serveur.
// Enregistrement : { id, slot, name, stored_name, tome }
// Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015.
async function request(url, options) {
    let response;
    try {
        response = await fetch(url, options);
    } catch {   // le navigateur ne donne qu'un texte anglais (« Failed to fetch »)
        throw new Error("le serveur NEXUS-V ne répond pas : vérifier qu'il est démarré (nexus-v.py), puis recommencer");
    }
    // Le serveur donne toujours un message en français ; le statut distingue un fichier rejeté (400).
    if (!response.ok) {
        const text = await response.text();
        const error = new Error(text || `réponse incorrecte du serveur (code ${response.status})`);
        error.status = response.status;   // 400 : fichier rejeté
        throw error;
    }
    return response;
}

// Chemin du fichier d'origine d'un fichier choisi dans la fenêtre de choix des fichiers, envoyé à l'import.
// Exigence : NXV_IMPORT_REQ_070.
const sourceParam = file => file.sourcePath ? {path: file.sourcePath} : {};

const jsonOptions = (method, data) => ({
    method, headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
});

// Corps d'une requête d'exigences : les choix de l'utilisateur en JSON, puis le fichier.
function withChoices(buffer, choices) {
    // Tout choix (ligne d'un numéro répété, version gardée) vient en premier.
    const text = new TextEncoder().encode(choices && Object.keys(choices).length ? JSON.stringify(choices) : "");
    return {body: new Blob([text, buffer]), size: text.length};
}

const serverStore = {
    list: () => request("api/files").then(r => r.json()),
    remove: id => request(`api/files/${id}`, {method: "DELETE"}),
    removeMany: ids => request("api/files/delete", jsonOptions("POST", {ids})),
    getConfig: () => request("api/config").then(r => r.json()),
    closeColors: states => request("api/colors/close", jsonOptions("POST", states)).then(r => r.json()),
    saveConfig: config => request("api/config", jsonOptions("PUT", config)).then(r => r.json()),
    getRequirements: () => request("api/requirements").then(r => r.json()),
    getPlans: () => request("api/plans").then(r => r.json()),
    // Fichier de plan, STDHL ou fiches envoyés tel quel : le serveur le lit, le vérifie et l'enregistre (analyse, puis
    // load_file de PlansDatabase, StdhlDatabase ou FichesDatabase).
    analyseFile: (slot, file, buffer, params = {}) => request(`api/${ATTACHED_API[slot]}/analyse?${new URLSearchParams({name: file.name, ...params})}`, {
        method: "POST",
        body: buffer
    }).then(r => r.json()),
    loadFile: (slot, file, buffer, params) => request(`api/${ATTACHED_API[slot]}/load?${new URLSearchParams({name: file.name, ...sourceParam(file), ...params})}`, {
        method: "POST",
        body: buffer
    }).then(r => r.json()),
    getVerification: releases => request(`api/verification?${new URLSearchParams({releases: releases.join(",")})}`).then(r => r.json()),
    getTables: () => request("api/tables").then(r => r.json()),
    getSchema: () => request("api/schema").then(r => r.json()),
    getTrace: id => request(`api/requirements/trace?id=${encodeURIComponent(id)}`).then(r => r.json()),
    getTable: name => request(`api/tables/${name}`).then(r => r.json()),
    addRow: (name, values) => request(`api/tables/${name}`, jsonOptions("POST", values)),
    saveRow: (name, rowid, values) => request(`api/tables/${name}/${rowid}`, jsonOptions("PUT", values)),
    removeRow: (name, rowid) => request(`api/tables/${name}/${rowid}`, {method: "DELETE"}),
    getStdhl: () => request("api/stdhl").then(r => r.json()),
    getRobot: () => request("api/robot").then(r => r.json()),
    getFiches: () => request("api/fiches").then(r => r.json()),
    getJournal: () => request("api/journal").then(r => r.json()),
    // Relevés des statistiques de la plateforme de niveau système (page Évolution) : la liste, le relevé du jour, une
    // suppression.
    getReleves: () => request("api/releves").then(r => r.json()),
    saveReleve: () => request("api/releves", {method: "POST"}).then(r => r.json()),
    removeReleve: id => request(`api/releves/${id}`, {method: "DELETE"}),
    // Fichier d'exigences envoyé tel quel : le serveur le lit (RequirementsDatabase.analyse / import_file).
    analyseRequirements: (buffer, params, choices) => {
        const {body, size} = withChoices(buffer, choices);
        return request(`api/requirements/analyse?${new URLSearchParams({
            ...params,
            choices_size: size
        })}`, {method: "POST", body}).then(r => r.json());
    },
    importRequirementsFile: (file, buffer, params, choices) => {
        const {body, size} = withChoices(buffer, choices);
        return request(`api/requirements/import?${new URLSearchParams({
            name: file.name, ...sourceParam(file), ...params, choices_size: size
        })}`, {method: "POST", body}).then(r => r.json());
    },
    // Fenêtre de choix des fichiers ouverte par le serveur, octets d'un fichier choisi ou d'origine, contrôle des
    // fichiers d'origine, chemin oublié (NXV_IMPORT_REQ_071 à NXV_IMPORT_REQ_075).
    chooseFiles: (slot, multiple) => request(
        `api/files/choose?${new URLSearchParams({slot, multiple: multiple ? "1" : "0"})}`, {method: "POST"}
    ).then(r => r.json()),
    sourceBytes: path => request(`api/files/source?${new URLSearchParams({path})}`).then(r => r.blob()),
    checkSources: () => request("api/files/check", {method: "POST"}).then(r => r.json()),
    forgetSource: id => request(`api/files/${id}/forget`, {method: "POST"}).then(r => r.json()),
    editRequirement: body => request("api/requirements/edit", jsonOptions("POST", body)).then(r => r.json()),
    // Faits techniques : la liste (avec leurs exigences), et une saisie (ajout, modification, suppression).
    getFaits: () => request("api/faits").then(r => r.json()),
    editFait: body => request("api/faits/edit", jsonOptions("POST", body)).then(r => r.json()),
    // Justificatifs : la liste, et une saisie (ajout, modification, suppression).
    getJustifs: () => request("api/justifs").then(r => r.json()),
    editJustif: body => request("api/justifs/edit", jsonOptions("POST", body)).then(r => r.json()),
    setFicheResult: body => request("api/fiches/result", jsonOptions("POST", body)).then(r => r.json()),
    linkFait: body => request("api/faits/link", jsonOptions("POST", body)).then(r => r.json()),
};

const store = serverStore;

// ==================================================================================================================
// 4. VÉRIFICATION : check() et l'avancement des tomes
// ==================================================================================================================
const isPlatform = name => state.config.platforms.some(p => fold(p) === fold(name));

// Forme comparable d'un nom de STDHL : lettres et chiffres seulement, en minuscules, sans préfixe « STDHL ».

// Demande au serveur la vérification des releases sélectionnées ; la page ne fait qu'en montrer le résultat (classe
// Verification).
let checkTicket = 0;   // seule la dernière demande compte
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

// Exigence : NXV_TRACE_REQ_001.
async function check() {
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
        showTestResults([]);
        return showMessage("Vérification indisponible : " + (e.message || e));
    }
    if (ticket !== checkTicket) return;
    renderTomeStates(result.tome_states ?? []);
    showTestResults(result.rows ?? []);
    if (!result.rows) {
        $results.hidden = $("#export-bar").hidden = true;
        return result.message && showMessage(result.message);
    }
    // La page ne montre que ce que le serveur a calculé : statuts, tuiles, camemberts et verdict arrivent prêts.
    state.result = result;
    showResults();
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
const JUSTIF_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M4.268 21a2 2 0 0 0 1.727 1H18a2 2 0 0 0 2-2V7l-5-5H6a2 2 0 0 0-2 2v3"/><path d="m9 18-1.5-1.5"/><circle cx="5" cy="14" r="3"/></svg>';
const STEP_TABS = {EX: "requirements", ST: "stdhl", RB: "robot", FE: "fiches", FT: "faits"};
// Couleur d'un chevron selon l'état de l'étape (variables du thème, écrites en entier).
const CHEV_COLORS = {todo: "var(--chev-todo)", doing: "var(--chev-doing)", done: "var(--chev-done)"};
// Symbole d'un chevron : blanc, ou sombre sur une couleur claire.
const CHEV_INKS = {todo: "var(--st-todo-on)", doing: "var(--st-incomplete-on)", done: "var(--st-passed-on)"};
// Boîte de l'accueil → icône.
const SLOT_STEP = {requirements: "EX", plan: "PL", stdhl: "ST", robot: "RB", xml: "FE", justif: "JU", ft: "FT"};
const stepIcon = code => code === "PL" ? PLAN_ICON : code === "JU" ? JUSTIF_ICON : document.querySelector(`.nav-item[data-tab="${STEP_TABS[code]}"] svg`)?.outerHTML ?? code;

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
function showMessage(text) {
    const $msg = $("#msg");
    $msg.textContent = text;
    $msg.hidden = false;
}

// ==================================================================================================================
// 5. ACCUEIL : STATISTIQUES : verdict, tuiles, camemberts, exigences en défaut, liste d'une part
// ==================================================================================================================
// Parts des exigences qualifiées et hors scope : montrées ou masquées dans tous les affichages (Configuration >
// Exigences, show_qualified et show_out_of_scope). Renvoie les parts montrées, chacune avec son rang d'origine (at) et
// son pourcentage recalculé sur les parts montrées.
const ENDED_LABELS = {show_qualified: "Qualifiée", show_out_of_scope: "Hors scope"};

// Exigence : NXV_STAT_REQ_013.
function visibleParts(parts) {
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
const chartPalette = () => state.config[`palette_${state.config.color_set}`];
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
function showResults() {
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
    renderStats();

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

// Numéro d'exigence cliquable : ouvre sa traçabilité (gestionnaire commun, près de openTrace). `known` faux (numéro
// absent de la base) : simple texte.
// Le numéro reste du texte ; l'icône à côté (une loupe sur un chemin) ouvre la traçabilité.
const TRACE_ICON = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"
  stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="7.5"/><path d="M15.5 15.5 21.5 21.5"/>
  <path d="M6 12.5 8.5 9l2.5 2.5L14 7.5" stroke-width="1.6"/><circle cx="6" cy="12.5" r="1" fill="currentColor"
  stroke="none"/><circle cx="14" cy="7.5" r="1" fill="currentColor" stroke="none"/></svg>`;
// Exigence : NXV_SCHEMA_REQ_001.
const traceLink = (id, title = "", known = true) => `<span class="req-id"${title ? ` title="${escapeHtml(title)}"` : ""}>${escapeHtml(id)}</span>` + (known ? `<button type="button" class="req-trace" data-req-trace="${escapeHtml(id)}" title="Traçabilité de ${escapeHtml(id)}"
        aria-label="Traçabilité de ${escapeHtml(id)}">${TRACE_ICON}</button>` : "");

// Info-bulle d'un statut PARTIEL : les tests demandés par le STDHL et ceux trouvés, dans les fiches Robot (étape
// Robot) ou dans les fichiers de résultats.
const testsTitle = (r, status, stage) => status !== "test" ? "" : stage === STAGE_NAMES.robot
    ? `title="${escapeHtml(`Tests demandés par le STDHL : ${r.tests_asked.join(", ")} — sans fiche Robot qui la cite : ${(r.tests_uncoded ?? []).join(", ")}` + ((r.tests_coded ?? []).length ? ` — fiches Robot : ${r.tests_coded.join(", ")}` : ""))}"`
    : `title="${escapeHtml(`Tests demandés par le STDHL : ${r.tests_asked.join(", ")} — manquants dans les résultats : ${r.tests_absent.join(", ")}` + (r.tests_found.length ? ` — trouvés : ${r.tests_found.join(", ")}` : ""))}"`;

// Résultat des tests d'une exigence, en étiquette (PASSED vert, PARTIALLY PASSED vert clair, FAILED rouge, NOT RUN gris) : celui de toutes les
// plateformes qui la couvrent (FAILED dès qu'un test a échoué), le détail par plateforme au survol ; avec `platform`,
// celui des seules fiches de cette plateforme. Vide sans fiche qui la couvre.
function resultTag(r, platform) {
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
const NOT_AWAITED = new Set(["qualified", "scope", "other", "free", "justify"]);
const NOT_IN_TILE = new Set(["ok", "wait", ...NOT_AWAITED]);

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
// Exigences : NXV_STAT_REQ_005, NXV_STAT_REQ_012.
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

// La fenêtre d'une liste d'exigences (part de camembert, tuile en défaut) : titre, résumé, et une ligne par exigence
// avec son état dans la chaîne ; avec `platform`, la colonne du résultat des tests ne donne que celui de cette
// plateforme.
function showRequirements(title, summary, rows, platform) {
    const labels = state.result.status_labels, badge = s => `<span class="badge ${s}">${labels[s]}</span>`;
    $("#part-title").textContent = title;
    $("#part-summary").textContent = summary;
    // Faits techniques de chaque exigence (une exigence à qualifier qui en a est hors scope) : la colonne n'est montrée
    // que si au moins une exigence de la liste en a.
    const facts = new Map((shownFaits()?.faits ?? []).map(f => [f.id, f]));
    const factsOf = r => (shownFaits()?.by_requirement?.[r.id] ?? []).map(id => facts.get(id)).filter(Boolean)
        .sort((a, b) => byName(a.number, b.number));
    const withFacts = rows.some(r => factsOf(r).length);
    // De même, la colonne des justificatifs.
    const justifsOf = r => (justifsUsed() ? state.justifsDb?.justifs ?? [] : []).filter(j => j.requirement === r.id);
    const withJustifs = rows.some(r => justifsOf(r).length);
    $("#part-body").innerHTML = `<div class="tablewrap"><table><thead><tr><th>Exigence</th><th>Titre</th><th>Tome</th>
    <th>Délégation</th><th>IADT</th>${withFacts ? "<th>Faits techniques</th>" : ""}${withJustifs ? "<th>Justificatifs</th>" : ""}<th>Couverte par</th>${state.result.names.map(n => `<th>${escapeHtml(n)}</th>`).join("")}<th>${platform ? `Résultat des tests (${escapeHtml(platform)})` : "Résultat des tests"}</th></tr></thead>
    <tbody>${rows.map(r => `<tr><td class="id">${traceLink(r.id)}</td>
      <td class="wrap">${escapeHtml(r.title)}</td><td>${escapeHtml(r.tome)}</td><td>${escapeHtml(r.delegation)}</td>
      <td>${escapeHtml(r.iadt)}</td>${withFacts ? `<td class="ft-list">${factsOf(r).map(f => `<span class="ft-chip" title="${escapeHtml(f.description)}">${escapeHtml(f.number)}${severityLabel(f)}</span>`).join("")}</td>` : ""}${withJustifs ? `<td class="wrap">${justifsOf(r).map(j => `<div>${escapeHtml(j.reference)} <span class="hint">${conclusionOf(j)}${j.review.length ? ", à revoir" : ""}</span></div>`).join("")}</td>` : ""}
      <td>${escapeHtml((r.covered_by ?? []).join(", "))}</td>
      ${r.statuses.map(s => `<td class="c" ${testsTitle(r, s)}>${badge(s)}</td>`).join("")}
      <td class="c">${resultTag(r, platform)}</td></tr>`).join("")}</tbody></table></div>`;
    $("#part-dialog").showModal();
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
const conclusionOf = j => j.conform ? "conforme" : "non conforme";
const frenchDay = day => String(day ?? "").split("-").reverse().join("/");   // AAAA-MM-JJ → JJ/MM/AAAA

// Exigence : NXV_JUSTIF_REQ_003.
function openJustifs() {
    justifEdit = justifConfirm = null;
    $("#justif-status").textContent = "";
    $("#justif-search").value = "";
    renderJustifs();
    $("#justif-dialog").showModal();
}

// Exigences : NXV_JUSTIF_REQ_001, NXV_JUSTIF_REQ_003, NXV_JUSTIF_REQ_004.
function renderJustifs() {
    const all = (state.justifsDb?.justifs ?? []).filter(j => !j.deleted);
    const methods = state.justifsDb?.methods ?? {};
    const titles = new Map((state.requirements ?? []).map(r => [r.id, r]));
    const words = fold($("#justif-search").value).split(" ").filter(Boolean);
    const text = j => fold([j.requirement, titles.get(j.requirement)?.title, methods[j.method], j.reference, conclusionOf(j),
        frenchDay(j.date), j.file, j.review.length ? "à revoir" : ""].join(" "));
    const shown = all.filter(j => justifEdit === j.id || words.every(w => text(j).includes(w)))
        .sort((a, b) => b.review.length - a.review.length || byName(a.requirement, b.requirement) || byName(a.reference, b.reference));
    $("#justif-count").textContent = words.length ? `${shown.length} sur ${all.length}` : plural(all.length, "justificatif");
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
    const viewRow = j => `<tr data-justif="${j.id}"><td class="id">${traceLink(j.requirement, titles.get(j.requirement)?.title ?? "", titles.has(j.requirement))}
        ${j.review.length ? `<div><span class="badge nodoc">À REVOIR</span> <span class="hint">${j.review.map(c => `${escapeHtml(c.field)} : « ${escapeHtml(c.before)} » → « ${escapeHtml(c.after)} »`).join(" ; ")}</span></div>` : ""}</td>
      <td>${escapeHtml(methods[j.method] ?? j.method)}</td><td class="wrap">${escapeHtml(j.reference)}</td>
      <td><span class="tag ${j.conform ? "passed" : "failed"}">${conclusionOf(j)}</span></td><td>${frenchDay(j.date)}</td>
      <td class="wrap">${j.file ? escapeHtml(j.file) : `<span class="hint">saisi à la main</span>`}</td>
      <td class="actions">${justifConfirm === j.id ? `<button class="small icon ok" data-justif-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
        <button class="small icon ko" data-justif-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-justif-edit title="${j.review.length ? "Revoir : l'enregistrer de nouveau le confirme" : "Modifier"}">✎</button>
        <button class="small" data-justif-delete title="Supprimer">✕</button>`}</td></tr>`;
    $("#justif-table").innerHTML = `<thead><tr><th>Exigence</th><th>Méthode</th><th>Référence</th><th>Conclusion</th><th>Date</th><th>Fichier</th><th></th></tr></thead><tbody>`
        + (justifEdit === "new" ? editRow({}) : "") + shown.map(j => justifEdit === j.id ? editRow(j) : viewRow(j)).join("")
        + (shown.length || justifEdit === "new" ? "" : `<tr><td colspan="7" class="empty">${all.length ? "Aucun justificatif ne correspond à la recherche." : "Aucun justificatif : en importer depuis la boîte Justificatifs, ou en ajouter un."}</td></tr>`) + "</tbody>";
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
$("#justif-search").addEventListener("input", () => renderJustifs());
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
// 6. ACCUEIL : VÉRIFICATION AVANT IMPORT : loupes des boîtes, rapport de vérification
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

// ==================================================================================================================
// 7. FENÊTRES D'IMPORT : export Excel, choix du tome et de la feuille, plateforme, différences, conflits, lignes de plan
// ==================================================================================================================
// Le serveur écrit le rapport Excel complet ; le navigateur l'enregistre.
// Exigences : NXV_EXPORT_REQ_001, NXV_EXPORT_REQ_007.
function exportReport() {
    location.assign(`api/verification/report?${new URLSearchParams({releases: [...selectedReleases].join(",")})}`);
}

// Demande, à l'import d'un fichier d'exigences, quelle feuille lire (seulement quand il y en a plusieurs) et à quel
// tome appartiennent les exigences : un tome existant ou un nouveau, ajouté alors à la configuration.
// Quand le tome a déjà des exigences, demande si le fichier les complète ou les remplace.
// Résout en { sheet, tome, mode }, ou null en cas d'annulation.
// Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_017, NXV_IMPORT_REQ_018, NXV_IMPORT_REQ_019.
function chooseImport(fileName, sheetNames) {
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
        // Le complément ou le remplacement n'est demandé que lorsque le tome choisi a déjà des exigences.
        const showMode = () => {
            const choice = document.querySelector("[name=import-tome]:checked");
            const tome = !choice || choice.id === "import-new-tome-choice" ? $importNewTome.value.trim() : choice.value;
            const existing = state.reqDb.tomes[tome];
            $("#import-mode-part").hidden = !existing;
            $("#import-mode-count").textContent = existing ? plural(existing.requirements.length, "exigence") : "";
        };
        document.querySelector("[name=import-mode][value=complement]").checked = true;
        $importTomes.onchange = showMode;
        $importNewTomeChoice.onchange = showMode;
        $importNewTome.oninput = () => {
            $importNewTomeChoice.checked = true;
            showMode();
        };
        showMode();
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
                    renderConfig();
                }
            } catch (e) {
                $importStatus.textContent = "Tome non créé : " + (e.message || e);
                return;
            }
            const sheet = sheetNames.length > 1 ? document.querySelector("[name=import-sheet]:checked")?.value : undefined;
            const mode = state.reqDb.tomes[tome] ? document.querySelector("[name=import-mode]:checked").value : "replace";
            result = {tome, mode, ...(sheet ? {sheet} : {})};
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
function choosePlatform(fileName, previous, slot) {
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
    state.draft = toDraft(state.config);
    renderConfig();
    renderReleasePicker();   // l'en-tête montre aussitôt la release définie
}

// Réglage sans lequel un STDHL ou une fiche Robot ne s'importe pas, demandé au premier import au lieu d'un refus du
// serveur : la plateforme de niveau système, choisie parmi les plateformes auxquelles les exigences importées sont
// déléguées. La release n'est pas demandée : elle est donnée à la création de la base, et le serveur refuse tout import
// d'une base qui n'en a pas (NXV_CONF_REQ_028).
// `step` : la boîte (requirements, plan, stdhl, robot, xml) ou l'étape vérifiée (requirements, plans, stdhl, robot,
// fiches). Résout en "" quand tout est réglé, sinon en la raison de l'annulation.
// Exigence : NXV_IMPORT_REQ_039.
async function ensureSettings(step) {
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
async function confirmNewPlatforms(fileName, found) {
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
async function confirmOrphanFacts(fileName, facts) {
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

// Faits techniques saisis à la main et absents du classeur de faits techniques importé ([{id, number, description}]) :
// le classeur remplace la liste, l'utilisateur choisit de les supprimer ou de les garder. Résout en « delete » ou
// « keep », "" quand il n'y en a pas, ou null en cas d'annulation.
// Exigence : NXV_FT_REQ_008.
async function confirmManualFacts(fileName, facts) {
    if (!facts?.length) return "";
    let fate = null;
    const several = facts.length > 1;
    const done = await askSetting({
        title: `${plural(facts.length, "fait technique saisi", "faits techniques saisis")} à la main, absent${several ? "s" : ""} de ${fileName}`,
        hint: `Le classeur remplace la liste des faits techniques ; ${several ? "ces faits, saisis" : "ce fait, saisi"} à la main, n'y ${several ? "sont" : "est"} pas : ` +
            facts.map(f => f.number + (f.description ? ` (${f.description})` : "")).join(", ") + ".",
        body: [["delete", several ? "Les supprimer, avec leurs associations" : "Le supprimer, avec ses associations"],
            ["keep", several ? "Les garder" : "Le garder"]]
            .map(([value, label]) => `<label class="release-row"><input type="radio" name="setting-facts" value="${value}"><strong>${label}</strong></label>`).join(""),
        ok: "Continuer",
        cancel: "Annuler l'import",
        read: fail => document.querySelector("[name=setting-facts]:checked")?.value ?? fail("Choisir ce que deviennent ces faits techniques."),
        save: value => { fate = value; }
    });
    return done ? fate : null;
}

// Différences entre les exigences d'un tome et celles d'un fichier, pour un import « complement » ou « replace ».
const DIFF_FIELDS = {
    title: "Titre", releases: "Releases", validation: "Validation", iadt: "IADT", moc: "MOC", delegation: "Délégation",
    is_key: "Clé", is_special: "Spéciale"
};


// Fenêtre d'approbation de l'import, montrée avant d'enregistrer un fichier d'exigences dans un tome qui a déjà des
// exigences : les différences (ajoutées en vert, modifiées, retirées en rouge). Résout en true si l'utilisateur
// approuve (ou pour un nouveau tome).
/**
 * @param {string} fileName
 * @param {{tome: string, mode: string}} choice
 * @param {FileAnalysis} analysis
 */
// Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_019.
function approveImport(fileName, {tome, mode}, analysis) {
    const $diffBody = $("#diff-body");
    if (!analysis.tome_exists) return Promise.resolve(true);
    const dialog = $("#diff-dialog");
    const modeLabel = !analysis.tome_exists ? "nouveau tome" : mode === "replace" ? "remplacement" : "complément";
    $("#diff-title").textContent = `Import de ${fileName} dans ${tome} (${modeLabel})`;
    const list = (rows, cls) => `<div class="tablewrap"><table><thead><tr><th>Exigence</th><th>Titre</th><th>Releases</th></tr></thead>
    <tbody>${rows.map(r => `<tr class="${cls}"><td class="id">${escapeHtml(r.id)}</td><td class="wrap">${escapeHtml(r.title)}</td>
      <td>${escapeHtml(r.releases.join(", "))}</td></tr>`).join("")}</tbody></table></div>`;
    const diff = analysis.diff;
    $("#diff-summary").textContent = (diff ? `${plural(diff.added.length, "exigence ajoutée", "exigences ajoutées")}, ${plural(diff.updated.length, "modifiée")}, ${plural(diff.removed.length, "retirée")}.` + (mode === "replace" ? " Les fichiers précédemment importés dans ce tome seront supprimés." : "") : `${plural(analysis.count, "exigence")} à importer.`);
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
// Dans un complément d'un tome (`mode` « complement »), la version du nouveau fichier est cochée par défaut ; sinon
// seule une exigence identique est cochée, sur sa version existante.
// Exigences : NXV_IMPORT_REQ_008, NXV_IMPORT_REQ_025.
function chooseConflicts(fileName, analysis) {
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
function confirmPlanRows(fileName, rows, slot = "plan") {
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

const selectedReleases = new Set();   // plus de sélection de releases : tout est vérifié

// ==================================================================================================================
// 8. EN-TÊTE ET BOÎTES D'IMPORT : MOC, release, boîtes, dernier import
// ==================================================================================================================
// Noms triés par ordre alphabétique, nombres dans l'ordre naturel (VS2 avant VS10).
// Exigence : NXV_GEN_REQ_008.
const byName = (a, b) => a.localeCompare(b, "fr", {numeric: true});
// Une liste de noms (tomes, plateformes…) dans l'ordre alphabétique, les numéros dans l'ordre naturel (fct2 avant
// fct10), pour les menus et listes de choix.
const sortedNames = names => [...names].sort(byName);

// La release ne change que tant qu'aucun fichier n'est importé (le serveur le refuse aussi).
// La case « MOC utilisé » : elle se décoche toujours ; décochée (dans la configuration enregistrée), elle ne se coche
// plus dès qu'un fichier d'exigences est importé (ses exigences ont été lues sans MOC). Le MOC enregistré (pas celui en
// cours de saisie) masque ou montre ce qui le concerne.
// Exigence : NXV_PROCESS_REQ_005.
function applyMoc() {
    const locked = state.config?.use_moc === false && state.records.some(r => r.slot === "requirements");
    const box = $("#cfg-use-moc");
    if (box) {
        box.disabled = locked;
        box.closest("label").title = locked ? "Des exigences sont importées, lues sans MOC : supprimer les fichiers d'exigences pour utiliser le MOC." : "";
    }
    document.body.classList.toggle("no-moc", state.config?.use_moc === false);
}

// Faits techniques et justificatifs : utilisés ou non (onglet Général). Non utilisés, la page les masque (classes
// faits-part et justifs-part) et fait comme s'il n'y en avait pas ; la base les garde.
// Exigences : NXV_PROCESS_REQ_007, NXV_PROCESS_REQ_008.
const faitsUsed = () => state.config?.use_faits !== false;
const justifsUsed = () => state.config?.use_justifs !== false;
const shownFaits = () => faitsUsed() ? state.faitsDb : null;

function applyUses() {
    document.body.classList.toggle("no-faits", !faitsUsed());
    document.body.classList.toggle("no-justifs", !justifsUsed());
}

// Le champ Release est verrouillé dès qu'un fichier est importé, celui de la plateforme de niveau système dès qu'un
// STDHL est importé : le STDHL spécifie les tests de cette plateforme.
// Exigences : NXV_CONF_REQ_028, NXV_CONF_REQ_029.
function lockRelease() {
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
// Exigences : NXV_GEN_REQ_006, NXV_CONF_REQ_024.
function renderReleasePicker() {
    const $releaseName = $("#release-name");
    const release = state.config.release ?? "";
    $releaseName.textContent = release ? `Release ${release}` : "Release à définir";
    $releaseName.classList.toggle("missing", !release);
}

// Zones de dépôt : noms des fichiers utilisés, ou la dernière erreur.
// Contenu d'un fichier de plan, STDHL ou fiches dans la base.
const stored = r => ["justif", "ft"].includes(r.slot) || (r.slot === "plan" ? state.plansDb.plans[r.id] : r.slot === "stdhl" ? state.stdhlDb.stdhl[r.id] : r.slot === "robot" ? state.robotDb.robot[r.id] : state.fichesDb.fiches[r.id]);

// Dessine les boîtes d'import de la page d'accueil : nombre de fichiers et dernier message.
// Exigences : NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_003, NXV_PROCESS_REQ_009, NXV_PROCESS_REQ_010, NXV_IMPORT_REQ_003,
// NXV_IMPORT_REQ_004, NXV_ROBOT_REQ_001.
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

// « 1 ligne », « 3 lignes » (singulier jusqu'à 1, comme en français).
const plural = (n, singular, several = singular + "s") => `${n} ${n > 1 ? several : singular}`;

// Mémorise le dernier import d'une boîte (gardé dans ce navigateur seulement) : son texte (« import fct1 »,
// « complément fct1 », « import rejeté »), l'adresse de son rapport, s'il a été rejeté, et le nom du fichier (montré au
// survol).
function setLastLoad(slot, text, report = null, rejected = false, file = "") {
    prefs.lastLoad = {...prefs.lastLoad, [CARD_OF[slot] ?? slot]: {text, report, rejected, file}};
    writePrefs();
}

// Le bouton Rapport d'une boîte ouvre le rapport dans une nouvelle fenêtre (sans ouvrir le choix de fichiers).
document.addEventListener("click", e => {
    const button = e.target.closest("[data-open]");
    if (!button) return;
    e.stopPropagation();
    window.open(button.dataset.open, "_blank", "noopener");
}, true);

// Page « Exigences » : un seul tableau, tous tomes. Les colonnes Tome, IADT, MOC, Délégation, Validation, Clé,
// Spéciale et Résultat (résultat des tests) ont un filtre comme celui d'une colonne Excel (valeurs à cocher) ; les autres, un champ
// de recherche. Les filtres et les recherches ne sont pas mémorisés ; les colonnes montrées le sont, dans config.json.
const REQ_FILTERS = ["tome", "iadt", "moc", "delegation", "validation", "is_key", "is_special", "result"];
const EMPTY_VALUE = "(Vides)";                 // libellé d'une valeur vide dans un filtre, comme Excel
let reqHidden = {};                            // colonne -> valeurs décochées
const hiddenOf = column => reqHidden[column] ??= new Set();
// Colonnes IADT, MOC, Clé, Spéciale, Faits techniques et Résultat, montrées ou cachées par un interrupteur
// chacune dans l'en-tête : colonne -> réglage de config.json (requirements_show_*).
// Exigence : NXV_EXIG_REQ_005.
const COLUMN_SETTINGS = {
    iadt: "requirements_show_iadt", moc: "requirements_show_moc", is_key: "requirements_show_key",
    is_special: "requirements_show_special", faits: "requirements_show_facts",
    result: "requirements_show_results"
};
const OPTIONAL_COLUMNS = Object.keys(COLUMN_SETTINGS);
const columnShown = k => (k !== "faits" || faitsUsed()) && (!(k in COLUMN_SETTINGS) || state.config?.[COLUMN_SETTINGS[k]] !== false);
// Réglages mémorisés par les versions précédentes de la page : effacés.
try {
    for (const key of ["nexus-v-req-hidden", "nexus-v-req-hidden-tomes", "nexus-v-req-shown-columns"]) localStorage.removeItem(key);
} catch { /* stockage indisponible */
}
// Filtres appliqués : ceux de ces colonnes seulement quand elles sont montrées.
const activeFilters = () => REQ_FILTERS.filter(columnShown);
const reqSearch = {};      // colonne -> texte recherché
let reqExport = null;      // [[tome, numéro]] des exigences à exporter (filtre actif), null : toutes
let filterInfo = {};       // colonne -> [{value, count, title}] : les valeurs de chaque filtre (renderTomes)
const FUNNEL_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3 4h18l-7 8.5V19l-4 2v-8.5z"/></svg>';

// Colonnes du tableau des exigences : [clé, titre, classe, info-bulle du titre] ; la clé nomme aussi le champ de recherche de la colonne.
// Les colonnes « narrow » (tome, IADT, MOC, clé, spéciale, résultat) ne prennent que la largeur de leur contenu.
// IADT, MOC, Clé, Spéciale, Faits techniques et Résultat (classes col-…) sont cachées sauf si leur
// interrupteur, dans l'en-tête, est mis.
const REQ_COLUMNS = [["tome", "Tome", "narrow"], ["id", "Exigence", ""], ["title", "Titre", ""], ["iadt", "IADT", "col-iadt narrow"],
    ["moc", "MOC", "col-moc moc-col narrow"], ["delegation", "Délégation", ""], ["validation", "Validation", ""],
    ["is_key", "Clé", "col-is_key narrow"], ["is_special", "Spéciale", "col-is_special narrow"], ["faits", "Faits techniques", "col-faits"],
    ["result", "Résultat", "col-result narrow", "Résultat des tests ou des justificatifs"]];

// Résultat des tests de chaque exigence, donné par la dernière vérification (le même que sur l'accueil et dans le
// rapport) : "tome, numéro" -> ligne de la vérification. NOT RUN pour une exigence non couverte ; vide pour une exigence
// qualifiée, hors scope ou supprimée.
let testResults = new Map();
const resultKey = r => `${r.tome}\n${r.id}`;
const testResultOf = r => testResults.get(resultKey(r)) ?? {};

// Reprend les lignes d'une vérification dans la page Exigences. Pendant une saisie dans le tableau, seules les cellules
// du résultat changent : la saisie n'est pas perdue.
function showTestResults(rows) {
    testResults = new Map(rows.map(r => [resultKey(r), r]));
    if (!reqEdit && ftEntry === null) return renderTomes();
    for (const tr of document.querySelectorAll("#tome-table tr[data-req]")) {
        tr.querySelector(".col-result").innerHTML = resultTag(testResultOf({tome: tr.dataset.tome, id: tr.dataset.req}));
    }
}

// ==================================================================================================================
// 9. PAGE EXIGENCES PAR TOME : tableau et filtres
// ==================================================================================================================
// Dessine la page Exigences : un tableau de toutes les exigences (tomes cochés, recherche de chaque colonne, état
// choisi), avec la ligne en cours de modification. L'en-tête (titres, filtre des tomes, champs de recherche) n'est
// refait que si les tomes changent : la saisie dans un champ de recherche n'est pas interrompue.
// Exigences : NXV_GEN_REQ_007, NXV_EXIG_REQ_001, NXV_EXIG_REQ_003, NXV_EXIG_REQ_004.
function renderTomes() {
    const tomes = sortedNames(Object.keys(state.reqDb.tomes));
    // Pastille du menu : le nombre de fichiers d'exigences importés ; l'info-bulle donne les tomes et les exigences.
    // Exigences : NXV_GEN_REQ_007, NXV_GEN_REQ_020.
    const total = tomes.reduce((n, t) => n + state.reqDb.tomes[t].requirements.length, 0);
    $("#requirements-count").textContent = state.records.filter(r => r.slot === "requirements").length || "";
    document.querySelector('.nav-item[data-tab="requirements"]').title = "Exigences" + (tomes.length ? ` : ${plural(tomes.length, "tome")}, ${plural(total, "exigence")}` : "");
    // Toutes les exigences des releases choisies, tome par tome dans l'ordre des tomes.
    const all = tomes.flatMap(t => state.reqDb.tomes[t].requirements.filter(r => inSelection(r.releases)).map(r => ({...r, tome: t})));
    const fileName = id => state.records.find(r => r.id === id)?.name ?? "";
    const validationLabel = v => state.reqDb.validation_states?.[v] ?? v ?? "";
    // Faits techniques de chaque exigence (donnés par le serveur) : leurs numéros, dans l'ordre des numéros.
    const facts = shownFaits()?.faits ?? [];
    const factsOf = r => (shownFaits()?.by_requirement?.[r.id] ?? []).map(id => facts.find(f => f.id === id))
        .filter(Boolean).sort((a, b) => byName(a.number, b.number));
    // Une exigence à qualifier associée à un fait technique est hors scope (sa validation enregistrée ne change pas).
    const byFact = r => r.validation === "to_qualify" && factsOf(r).length > 0;
    const shownValidation = r => byFact(r) ? "out_of_scope" : r.validation;
    const shownLabel = r => validationLabel(shownValidation(r)) + (byFact(r) ? " (FT)" : "");
    // Exigence clé, exigence spéciale : « oui », ou rien.
    const yes = v => v ? "oui" : "";
    // Texte de chaque colonne pour sa recherche : tous les mots saisis doivent s'y trouver.
    const columnText = {
        tome: r => r.tome, id: r => r.id, title: r => r.title, iadt: r => r.iadt, moc: r => r.moc,
        delegation: r => r.delegation, validation: shownLabel,
        is_key: r => yes(r.is_key), is_special: r => yes(r.is_special), faits: r => factsOf(r).map(f => f.number).join(" "),
        result: r => testResultOf(r).fiche_result ?? ""
    };
    // La recherche d'une colonne cachée ne compte pas.
    const searches = Object.entries(reqSearch).filter(([k]) => columnShown(k)).map(([k, v]) => [k, fold(v).split(" ").filter(Boolean)]).filter(([, w]) => w.length);
    // Valeur d'une exigence dans un filtre (vide : « (Vides) ») ; valeurs de chaque filtre, avec leur nombre
    // d'exigences (non supprimées) : les tomes dans leur ordre, les autres par nom, « (Vides) » à la fin.
    const valueOf = (k, r) => columnText[k](r) || EMPTY_VALUE;
    filterInfo = Object.fromEntries(REQ_FILTERS.map(k => {
        const counts = new Map(k === "tome" ? tomes.map(t => [t, 0]) : []);
        for (const r of all) counts.set(valueOf(k, r), (counts.get(valueOf(k, r)) ?? 0) + (r.deleted ? 0 : 1));
        const values = k === "tome" ? [...counts.keys()] : sortedNames([...counts.keys()].filter(v => v !== EMPTY_VALUE))
            .concat(counts.has(EMPTY_VALUE) ? [EMPTY_VALUE] : []);
        return [k, values.map(v => ({value: v, count: counts.get(v),
            title: k === "tome" ? state.reqDb.tomes[v].files.map(id => `n° ${id} ${fileName(id)}`).join(", ") : ""}))];
    }));
    // Un filtre est actif quand une de ses valeurs présentes est décochée.
    const active = k => filterInfo[k].filter(v => hiddenOf(k).has(v.value)).length;
    const editing = r => reqEdit && reqEdit.id === r.id && reqEdit.tome === r.tome;
    const shown = all.filter(r => editing(r) || activeFilters().every(k => !hiddenOf(k).has(valueOf(k, r)))
        && searches.every(([k, words]) => words.every(w => fold(columnText[k](r)).includes(w))));
    const filtering = searches.length > 0 || activeFilters().some(active);
    for (const k of OPTIONAL_COLUMNS) {
        $("#tome-table").classList.toggle(`show-${k}`, columnShown(k));
        $(`[data-show-column="${k}"]`).checked = state.config?.[COLUMN_SETTINGS[k]] !== false;
    }
    $("#req-filters").hidden = $("#tome-toolbar").hidden = !tomes.length;
    $("#req-filter-count").textContent = filtering ? `${plural(shown.length, "exigence affichée", "exigences affichées")} sur ${all.length}` : "";
    // L'export suit le filtre : les exigences montrées (non supprimées), ou toutes sans filtre.
    reqExport = filtering ? shown.filter(r => !r.deleted).map(r => [r.tome, r.id]) : null;
    $("#req-export").title = filtering ? `Les ${plural(reqExport.length, "exigence affichée", "exigences affichées")} par le filtre, non supprimées : une feuille par plateforme de délégation` : "Toutes les exigences non supprimées : une feuille par plateforme de délégation, dans l'ordre alphabétique";
    // Seule la sélection des releases est rappelée (le nombre d'exigences affichées est à côté de l'export).
    const raw = tomes.reduce((n, t) => n + state.reqDb.tomes[t].requirements.length, 0);
    $("#tome-hint").textContent = tomes.length ? selectionNote(all.length, raw, "exigence").replace(/^ — /, "") : "Aucun tome : importer un fichier d'Exigences depuis la page Accueil.";
    $("#tome-hint").hidden = !$("#tome-hint").textContent;
    if (!tomes.length) {
        $("#tome-table").innerHTML = "";
        return;
    }
    // Une ligne en cours de modification : IADT, MOC, délégation et validation choisis parmi les valeurs de la
    // configuration (et du serveur).
    const choices = (values, current, labels = {}) => values.map(v => `<option value="${escapeHtml(v)}" ${v === current ? "selected" : ""}>${escapeHtml(labels[v] ?? v)}</option>`).join("");
    const referenceCells = r => `
      <td class="col-iadt"><select data-field="iadt" aria-label="IADT">${choices(Object.keys(state.config.iadt ?? {}), r.iadt ?? "")}</select></td>
      <td class="col-moc moc-col"><select data-field="moc" aria-label="MOC">${choices(Object.keys(state.config.mocs ?? {}), r.moc ?? "")}</select></td>
      <td><select data-field="delegation" aria-label="Délégation">${choices(sortedNames(state.config.platforms ?? []), r.delegation ?? "")}</select></td>
      <td><select data-field="validation" aria-label="Validation" ${factsOf(r).length ? `disabled
        title="Exigence associée à un fait technique : retirer ses faits techniques pour changer sa validation"` : ""}>${choices(Object.keys(state.reqDb.validation_states ?? {}), r.validation ?? "to_qualify", state.reqDb.validation_states ?? {})}</select>${byFact(r) ? `<div class="hint">hors scope (FT)</div>` : ""}</td>
      <td class="col-is_key"><select data-field="is_key" aria-label="Clé">${choices(["", "oui"], yes(r.is_key))}</select></td>
      <td class="col-is_special"><select data-field="is_special" aria-label="Spéciale">${choices(["", "oui"], yes(r.is_special))}</select></td>`;
    // Ligne en cours de modification (ou d'ajout) : champs de saisie.
    // Nouvelle exigence : son tome est choisi (le premier tome montré par défaut) ; une exigence modifiée garde le sien.
    const editRow = r => `<tr class="req-manual" data-req="${escapeHtml(r.id ?? "")}" data-tome="${escapeHtml(r.tome ?? "")}">
      <td>${r.id ? escapeHtml(r.tome) : `<select data-field="tome" aria-label="Tome">${tomes.map(t => `<option value="${escapeHtml(t)}" ${t === (tomes.find(x => !hiddenOf("tome").has(x)) ?? tomes[0]) ? "selected" : ""}>${escapeHtml(t)}</option>`).join("")}</select>`}</td>
      <td><input type="text" class="mono" data-field="id" value="${escapeHtml(r.id ?? "")}" placeholder="ID"></td>
      <td><input type="text" data-field="title" value="${escapeHtml(r.title ?? "")}" placeholder="Titre"></td>
${referenceCells(r)}
      <td class="col-faits ft-list">${factsOf(r).map(f => `<span class="ft-chip" title="${escapeHtml(f.description)}">${escapeHtml(f.number)}${severityLabel(f)}</span>`).join("")}</td>
      <td class="col-result">${resultTag(testResultOf(r))}</td>
      <td class="actions"><button class="small icon ok" data-req-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-req-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    const viewRow = r => {
        // Le fond suit la validation (hors scope orange, déjà qualifiée vert), le texte les changements à la main.
        const cls = [r.deleted ? "req-deleted" : r.manual ? "req-manual" : "", {
            out_of_scope: "req-scope",
            qualified: "req-qualified"
        }[shownValidation(r)] ?? ""].join(" ").trim();
        const title = r.deleted ? "supprimée à la main" : r.manual === "added" ? "ajoutée à la main" : r.manual ? "modifiée à la main" : "";
        const actions = r.deleted ? `<button class="small" data-req-restore title="Rétablir">Rétablir</button>` : reqConfirm === r.id ? `<button class="small icon ok" data-req-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
          <button class="small icon ko" data-req-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-req-edit title="Modifier">✎</button>
         <button class="small" data-req-delete title="Supprimer">✕</button>`;
        return `<tr class="${cls}" data-req="${escapeHtml(r.id)}" data-tome="${escapeHtml(r.tome)}" title="${title}"><td>${escapeHtml(r.tome)}</td><td class="id">${traceLink(r.id)}</td>
      <td class="wrap">${escapeHtml(r.title)}</td>
      <td class="col-iadt">${escapeHtml(r.iadt ?? "")}</td><td class="col-moc moc-col">${escapeHtml(r.moc ?? "")}</td><td>${escapeHtml(r.delegation ?? "")}</td>
      <td${byFact(r) ? ` title="À qualifier dans le fichier ; hors scope tant qu'un fait technique lui est associé"` : ""}>${escapeHtml(shownLabel(r))}</td>
      <td class="col-is_key">${yes(r.is_key)}</td><td class="col-is_special">${yes(r.is_special)}</td>
      <td class="col-faits ft-list">${factsOf(r).map(f => `<span class="ft-chip" title="${escapeHtml(f.description)}">${escapeHtml(f.number)}${severityLabel(f)}<button
        type="button" data-ft-remove="${escapeHtml(f.number)}" title="Retirer ce fait technique de l'exigence"
        aria-label="Retirer ${escapeHtml(f.number)}">✕</button></span>`).join("")}${ftEntry === r.id ? `<span class="ft-entry">${(() => {
            // Les faits techniques pas encore associés à l'exigence : le choix d'un fait l'associe aussitôt.
            const free = facts.filter(f => !factsOf(r).includes(f)).sort((a, b) => byName(a.number, b.number));
            return free.length ? `<select data-ft-input aria-label="Fait technique à associer"><option value="">Choisir un fait technique…</option>${free.map(f => `<option value="${escapeHtml(f.number)}">${escapeHtml(f.number)} (${FACT_SEVERITIES[f.severity] ?? ""})${f.description ? " — " + escapeHtml(f.description) : ""}</option>`).join("")}</select>` : `<span class="hint">${facts.length ? "tous les faits sont déjà associés" : "aucun fait : en créer dans la page Faits techniques"}</span>`;
        })()}<button class="small icon ko" data-ft-cancel title="Fermer" aria-label="Fermer">✕</button></span>` : `<button type="button" class="ft-add" data-ft-add title="Associer un fait technique" aria-label="Associer un fait technique">+</button>`}</td>
      <td class="col-result">${resultTag(testResultOf(r))}</td>
      <td class="actions">${actions}</td></tr>`;
    };
    // En-tête : titres (le filtre des tomes dans celui de la colonne Tome) et une ligne de champs de recherche ; refait
    // seulement quand la liste des tomes change.
    const $table = $("#tome-table");
    if ($table.dataset.tomes !== tomes.join("\n") || !$table.tHead) {
        $table.dataset.tomes = tomes.join("\n");
        // Colonnes à filtre (comme Excel) : un bouton à la place du champ de recherche ; la liste des valeurs, une pour
        // tout le tableau, s'ouvre sous le bouton.
        $table.innerHTML = `<thead><tr>${REQ_COLUMNS.map(([, label, cls, title]) => `<th class="${cls}"${title ? ` title="${title}"` : ""}>${label}</th>`).join("")}<th></th></tr>
          <tr class="col-search">${REQ_COLUMNS.map(([key, label, cls]) => `<th class="${cls}">${REQ_FILTERS.includes(key) ? `<button type="button" class="col-filter-open" data-filter-open="${key}"
          aria-haspopup="true" aria-expanded="false"></button>${key === "tome" ? `<div class="col-filter" id="req-col-filter" role="dialog" hidden></div>` : ""}` : `<input type="search" data-col-search="${key}" value="${escapeHtml(reqSearch[key] ?? "")}"
          title="Rechercher dans la colonne ${label}" aria-label="Rechercher dans la colonne ${label}" spellcheck="false">`}</th>`).join("")}<th class="actions"><button type="button" class="small" id="req-filter-clear" hidden title="Tous les filtres et toutes les recherches du tableau effacés">Effacer</button></th></tr></thead><tbody></tbody>`;
    }
    // « Effacer le filtre », au-dessus des boutons des lignes, quand un filtre ou une recherche est actif.
    $("#req-filter-clear").hidden = !filtering;
    for (const k of REQ_FILTERS) filterButton($table.querySelector(`[data-filter-open="${k}"]`), REQ_COLUMNS.find(c => c[0] === k)[1], active(k), filterInfo[k].length);
    $table.tBodies[0].innerHTML = (reqEdit?.id === null ? editRow({}) : "") + shown.map(r => editing(r) ? editRow(r) : viewRow(r)).join("")
        + (shown.length || reqEdit?.id === null ? "" : `<tr><td colspan="${REQ_COLUMNS.length + 1}" class="empty">Aucune exigence ne correspond aux filtres.</td></tr>`);
}

// Page Faits techniques : la liste, avec les exigences de chaque fait ; ajout, modification et suppression.
let faitEdit = null;      // id du fait en cours de modification ; "new" : nouveau fait
let faitConfirm = null;   // id du fait dont la suppression attend une confirmation

// ==================================================================================================================
// 10. PAGE FAITS TECHNIQUES : liste, ajout, modification
// ==================================================================================================================
// Exigences : NXV_FT_REQ_003, NXV_FT_REQ_010.
function renderFaits() {
    const facts = state.faitsDb?.faits ?? [];
    // Pastille du menu : le nombre de fichiers de faits techniques importés (NXV_GEN_REQ_007).
    $("#faits-count").textContent = state.records.filter(r => r.slot === "ft").length || "";
    document.querySelector('.nav-item[data-tab="faits"]').title = "Faits techniques" + (facts.length ? ` : ${plural(facts.length, "fait technique", "faits techniques")}` : "");
    const words = fold($("#faits-search").value).split(" ").filter(Boolean);
    const text = f => fold([f.number, f.description, FACT_SEVERITIES[f.severity] ?? "", f.file, ...f.requirements].join(" "));
    const shown = facts.filter(f => words.every(w => text(f).includes(w)) || faitEdit === f.id);
    $("#faits-filter-count").textContent = words.length ? `${shown.length} sur ${facts.length}` : "";
    // Les exigences de la base, lues dans state.reqDb : refresh dessine cette page avant de calculer state.requirements.
    const inBase = new Set(Object.values(state.reqDb?.tomes ?? {})
        .flatMap(t => t.requirements.filter(r => !r.deleted).map(r => r.id)));
    const requirementsOf = f => f.requirements.map(i => traceLink(i, "", inBase.has(i))).join(", ") || `<span class="hint">aucune</span>`;
    const editRow = f => `<tr data-fait="${f.id ?? "new"}">
      <td><input type="text" class="mono" data-field="number" value="${escapeHtml(f.number ?? "")}" placeholder="Numéro"></td>
      <td><input type="text" data-field="description" value="${escapeHtml(f.description ?? "")}" placeholder="Description"></td>
      <td><select data-field="severity" aria-label="Sévérité"><option value="">Sévérité…</option>${Object.entries(FACT_SEVERITIES).map(([value, label]) => `<option value="${value}"${f.severity === value ? " selected" : ""}>${label}</option>`).join("")}</select></td>
      <td class="ft-list">${f.id ? requirementsOf(f) : ""}</td><td>${escapeHtml(f.file ?? "")}</td>
      <td class="actions"><button class="small icon ok" data-fait-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-fait-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    const viewRow = f => `<tr data-fait="${f.id}"><td class="id">${escapeHtml(f.number)}</td>
      <td class="wrap">${escapeHtml(f.description)}</td><td>${severityLabel(f)}</td><td class="ft-list wrap">${requirementsOf(f)}</td>
      <td class="wrap">${f.file ? escapeHtml(f.file) : `<span class="hint">saisi à la main</span>`}</td>
      <td class="actions">${faitConfirm === f.id ? `<button class="small icon ok" data-fait-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
           <button class="small icon ko" data-fait-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-fait-edit title="Modifier">✎</button>
           <button class="small" data-fait-delete title="Supprimer (ses associations aux exigences aussi)">✕</button>`}</td></tr>`;
    $("#faits-table").innerHTML = facts.length || faitEdit === "new" ? `<thead><tr><th>Numéro</th><th>Description</th><th>Sévérité</th><th>Exigences</th><th>Fichier</th><th></th></tr></thead><tbody>` + (faitEdit === "new" ? editRow({}) : "") + shown.map(f => faitEdit === f.id ? editRow(f) : viewRow(f)).join("") + "</tbody>" : `<tbody><tr><td class="hint">Aucun fait technique : en importer depuis la page Accueil, ou « Ajouter un fait technique ».</td></tr></tbody>`;
}

// Envoie une saisie d'un fait technique, puis recharge tout (la page Exigences montre les faits de chacune).
// Exigences : NXV_FT_REQ_002, NXV_FT_REQ_003.
async function saveFait(body) {
    try {
        await store.editFait(body);
        $("#faits-status").textContent = "";
        faitEdit = null;
        faitConfirm = null;
        await refresh();
    } catch (e) {
        $("#faits-status").textContent = (e.message || String(e));
    }
}

$("#faits-search").addEventListener("input", () => renderFaits());
$("#faits-add").addEventListener("click", () => {
    faitEdit = "new";
    faitConfirm = null;
    $("#faits-status").textContent = "";
    renderFaits();
    $("#faits-table [data-field=number]")?.focus();
});
$("#faits-table").addEventListener("click", e => {
    const row = e.target.closest("tr[data-fait]");
    if (!row) return;
    const id = row.dataset.fait === "new" ? null : Number(row.dataset.fait);
    if (e.target.matches("[data-fait-edit]")) {
        faitEdit = id;
        faitConfirm = null;
        renderFaits();
        $(`#faits-table tr[data-fait="${id}"] [data-field=number]`)?.focus();
    } else if (e.target.matches("[data-fait-cancel]")) {
        faitEdit = null;
        faitConfirm = null;
        $("#faits-status").textContent = "";
        renderFaits();
    } else if (e.target.matches("[data-fait-delete]")) {
        faitConfirm = id;
        renderFaits();
    } else if (e.target.matches("[data-fait-delete-ok]")) void saveFait({
        action: "delete",
        id
    }); else if (e.target.matches("[data-fait-save]")) {
        const value = f => row.querySelector(`[data-field=${f}]`).value;
        void saveFait({action: id === null ? "add" : "update", id, number: value("number"), description: value("description"), severity: value("severity")});
    }
});
// Entrée enregistre, Échap annule, dans la ligne en cours de modification.
$("#faits-table").addEventListener("keydown", e => {
    if (!e.target.matches("input[data-field], select[data-field]")) return;
    if (e.key === "Enter") e.target.closest("tr").querySelector("[data-fait-save]").click();
    if (e.key === "Escape") e.target.closest("tr").querySelector("[data-fait-cancel]").click();
});

// Filtres de la page Exigences : la recherche de chaque colonne, appliquée pendant la saisie.
// Interrupteurs IADT et MOC de l'en-tête : montrent ou cachent leur colonne.
// Exigences : NXV_GEN_REQ_010, NXV_EXIG_REQ_005.
for (const box of document.querySelectorAll("[data-show-column]")) box.addEventListener("change", () => {
    void savePageSettings({[COLUMN_SETTINGS[box.dataset.showColumn]]: box.checked}, $("#req-status"));
    renderTomes();
});
$("#tome-table").addEventListener("input", e => {
    if (!e.target.matches("[data-col-search]")) return;
    reqSearch[e.target.dataset.colSearch] = e.target.value;
    renderTomes();
});
// Effacer le filtre : toutes les valeurs, aucune recherche.
$("#tome-table").addEventListener("click", e => {
    if (!e.target.closest("#req-filter-clear")) return;
    for (const key of Object.keys(reqSearch)) delete reqSearch[key];
    for (const input of document.querySelectorAll("#tome-table [data-col-search]")) input.value = "";
    reqHidden = {};
    renderTomes();
});

// Filtre d'une colonne, comme celui d'Excel, pour les tableaux des pages Exigences et STDHL : un champ Rechercher,
// « (Sélectionner tout) », une case par valeur (son nombre de lignes), puis OK et Annuler ; les cases ne s'appliquent
// qu'à OK. La liste est placée sous le bouton, au-dessus de la page : le cadre défilant du tableau ne la coupe pas ; elle
// se ferme (comme Annuler) par Échap, par un clic ailleurs ou quand la page ou le tableau défile.
// `table` : sélecteur du tableau ; `popup` : id de la liste (placée dans l'en-tête du tableau) ; `label(colonne)` ;
// `info()` : {colonne: [{value, count, title}]} ; `hidden` : {colonne: Set des valeurs décochées} ; `render()` redessine.
// Exigences : NXV_EXIG_REQ_002, NXV_STDHL_REQ_002.
function columnFilters({table, popup, label, info, hidden, render}) {
    let column = null;   // colonne dont le filtre est ouvert
    let draft = null;    // valeurs cochées dans le filtre ouvert, appliquées par OK
    const $table = $(table);
    function open(col) {
        const $filter = $(`#${popup}`);
        if (!$filter) return;
        for (const b of $table.querySelectorAll("[data-filter-open]")) b.setAttribute("aria-expanded", String(b.dataset.filterOpen === col));
        column = col;
        if (!col) {
            $filter.hidden = true;
            return;
        }
        draft = new Set(info()[col].map(v => v.value).filter(v => !hidden()[col]?.has(v)));
        $filter.setAttribute("aria-label", `Filtre de la colonne ${label(col)}`);
        $filter.innerHTML = `<input type="search" class="col-filter-search" placeholder="Rechercher" aria-label="Rechercher une valeur" spellcheck="false">
      <div class="col-filter-list"></div>
      <div class="col-filter-buttons"><button type="button" class="small" data-filter-ok>OK</button>
        <button type="button" class="small" data-filter-cancel>Annuler</button></div>`;
        list();
        const at = $table.querySelector(`[data-filter-open="${col}"]`).getBoundingClientRect();
        $filter.hidden = false;
        $filter.style.top = `${at.bottom + 4}px`;
        $filter.style.left = `${Math.max(8, Math.min(at.left - 8, innerWidth - $filter.offsetWidth - 8))}px`;
        $filter.querySelector(".col-filter-search").focus();
    }
    // Les cases du filtre ouvert, d'après sa recherche : « (Sélectionner tout) » coche ou décoche les valeurs montrées.
    function list() {
        const $filter = $(`#${popup}`);
        const words = fold($filter.querySelector(".col-filter-search").value).split(" ").filter(Boolean);
        const listed = info()[column].filter(v => words.every(w => fold(v.value).includes(w)));
        const picked = listed.filter(v => draft.has(v.value)).length;
        $filter.querySelector(".col-filter-list").innerHTML = listed.length ? `<label class="check all"><input type="checkbox" data-filter-all ${picked && picked === listed.length ? "checked" : ""}> (Sélectionner tout)</label>`
            + listed.map(v => `<label class="check"${v.title ? ` title="${escapeHtml(v.title)}"` : ""}><input type="checkbox" data-filter-pick="${escapeHtml(v.value)}" ${draft.has(v.value) ? "checked" : ""}> ${escapeHtml(v.value)} <span class="n">(${v.count})</span></label>`).join("")
            : `<span class="hint">Aucune valeur ne correspond.</span>`;
        const $all = $filter.querySelector("[data-filter-all]");
        if ($all) $all.indeterminate = picked > 0 && picked < listed.length;
        // OK n'est possible qu'avec au moins une valeur cochée (comme Excel).
        $filter.querySelector("[data-filter-ok]").disabled = draft.size === 0;
    }
    $table.addEventListener("click", e => {
        const button = e.target.closest("[data-filter-open]");
        if (button) open(column === button.dataset.filterOpen ? null : button.dataset.filterOpen);
        else if (e.target.closest("[data-filter-cancel]")) open(null);
        else if (e.target.closest("[data-filter-ok]")) {
            hidden()[column] = new Set(info()[column].map(v => v.value).filter(v => !draft.has(v)));
            open(null);
            render();
        }
    });
    $table.addEventListener("change", e => {
        if (e.target.matches("[data-filter-all]")) {
            for (const box of $(`#${popup}`).querySelectorAll("[data-filter-pick]")) {
                if (e.target.checked) draft.add(box.dataset.filterPick); else draft.delete(box.dataset.filterPick);
            }
        } else if (e.target.matches("[data-filter-pick]")) {
            if (e.target.checked) draft.add(e.target.dataset.filterPick); else draft.delete(e.target.dataset.filterPick);
        } else return;
        list();
    });
    // La recherche du filtre (elle ne filtre que sa liste de valeurs) ; Entrée vaut OK.
    $table.addEventListener("input", e => {
        if (e.target.matches(".col-filter-search")) list();
    });
    $table.addEventListener("keydown", e => {
        if (e.target.matches(".col-filter-search") && e.key === "Enter") $(`#${popup} [data-filter-ok]:not(:disabled)`)?.click();
    });
    document.addEventListener("click", e => {
        if (column && !e.target.closest(`#${popup}, ${table} [data-filter-open]`)) open(null);
    });
    document.addEventListener("keydown", e => {
        if (e.key === "Escape" && column) open(null);
    });
    document.addEventListener("scroll", e => {
        if (column && !e.target.closest?.(`#${popup}`)) open(null);
    }, true);
}

columnFilters({
    table: "#tome-table", popup: "req-col-filter", label: col => REQ_COLUMNS.find(c => c[0] === col)[1],
    info: () => filterInfo, hidden: () => reqHidden, render: () => renderTomes()
});

// Bouton d'un filtre : « Tous », ou un entonnoir et le nombre de valeurs montrées quand des valeurs sont masquées
// (comme Excel) ; la flèche ▾ à droite.
function filterButton($open, label, off, n) {
    $open.classList.toggle("active", off > 0);
    $open.innerHTML = `<span>${off ? `${FUNNEL_ICON} ${n - off}/${n}` : "Tous"}</span><span class="arrow">▾</span>`;
    $open.title = off ? `Filtre ${label} : ${n - off} valeurs montrées sur ${n}` : `Filtrer la colonne ${label}`;
}

// ==================================================================================================================
// 11. PAGE STATISTIQUES : barres par tome et par plateforme, onglet Couverture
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


// Faits techniques d'une exigence, associés ou retirés un à un dans sa ligne ; ftEntry : l'exigence dont le champ
// « associer un fait » est ouvert.
let ftEntry = null;

// ==================================================================================================================
// 12. EXIGENCES : MODIFICATIONS À LA MAIN : ajout, modification, suppression, faits liés
// ==================================================================================================================
// Exigence : NXV_FT_REQ_004.
async function linkFait(reqId, number, action) {
    const $reqStatus = $("#req-status");
    try {
        await store.linkFait({req_id: reqId, number, action});
        $reqStatus.textContent = "";
        if (action === "add") ftEntry = null;
        // Associer ou retirer un fait change l'état de l'exigence (hors scope) : tout est relu et revérifié.
        await refresh();
        if (action === "add") $(`#tome-table tr[data-req="${CSS.escape(reqId)}"] [data-ft-add]`)?.focus();
    } catch (e) {
        $reqStatus.textContent = (e.message || String(e));
    }
}

// Modifications à la main des exigences (un import en remplacement les écrase ; un complément, seulement celles que le fichier contient).
let reqEdit = null;      // { tome, id } de la ligne en cours de modification ; id null : nouvelle exigence
let reqConfirm = null;   // ID dont la suppression attend une confirmation

// Envoie une modification à la main d'une exigence, puis recharge tout.
// Exigences : NXV_EXIG_REQ_006, NXV_EXIG_REQ_011.
async function saveRequirementChange(tome, body) {
    const $reqStatus = $("#req-status");
    try {
        await store.editRequirement({tome, ...body});
        $reqStatus.textContent = "";
        reqEdit = null;
        reqConfirm = null;
        await refresh();
    } catch (e) {
        $reqStatus.textContent = (e.message || String(e));
    }
}

$("#req-add").addEventListener("click", () => {
    reqEdit = {tome: null, id: null};
    reqConfirm = null;
    $("#req-status").textContent = "";
    renderTomes();
    $("#tome-table [data-field=id]")?.focus();
});

// Ligne en cours de modification : amenée à l'écran, le curseur dans son premier champ.
function showEditedRow(selector) {
    const row = document.querySelector(selector);
    if (!row) return;
    row.scrollIntoView({block: "nearest"});
    row.querySelector("input, select")?.focus();
}

$("#tome-table").addEventListener("click", e => {
    const row = e.target.closest("tr[data-req]");
    if (!row) return;
    const id = row.dataset.req, tome = row.dataset.tome;
    if (e.target.closest("[data-req-trace]")) return;   // traçabilité : gestionnaire commun (traceLink)
    if (e.target.matches("[data-ft-add]")) {
        ftEntry = id;
        $("#req-status").textContent = "";
        renderTomes();
        $(`#tome-table tr[data-req="${CSS.escape(id)}"] [data-ft-input]`)?.focus();
        return;
    }
    if (e.target.matches("[data-ft-cancel]")) {
        ftEntry = null;
        renderTomes();
        return;
    }
    if (e.target.matches("[data-ft-remove]")) {
        void linkFait(id, e.target.dataset.ftRemove, "remove");
        return;
    }
    if (e.target.matches("[data-req-edit]")) {
        reqEdit = {tome, id};
        reqConfirm = null;
        renderTomes();
        showEditedRow(`#tome-table tr[data-req="${CSS.escape(id)}"]`);
    } else if (e.target.matches("[data-req-cancel]")) {
        reqEdit = null;
        reqConfirm = null;
        $("#req-status").textContent = "";
        renderTomes();
    } else if (e.target.matches("[data-req-delete]")) {
        reqConfirm = id;
        renderTomes();
    } else if (e.target.matches("[data-req-delete-ok]")) void saveRequirementChange(tome, {
        action: "delete",
        id
    }); else if (e.target.matches("[data-req-restore]")) void saveRequirementChange(tome, {
        action: "restore",
        id
    }); else if (e.target.matches("[data-req-save]")) {
        const value = f => row.querySelector(`[data-field=${f}]`).value;
        void saveRequirementChange(reqEdit.id === null ? value("tome") : tome, {
            action: reqEdit.id === null ? "add" : "update", id: reqEdit.id, requirement: {
                id: value("id"),
                title: value("title"),
                iadt: value("iadt"),
                moc: value("moc"),
                delegation: value("delegation"),
                validation: value("validation"),
                is_key: value("is_key") === "oui",
                is_special: value("is_special") === "oui"
            }
        });
    }
});

// Entrée enregistre, Échap annule, dans la ligne en cours de modification.
// Un fait choisi dans la liste « associer un fait » est associé aussitôt.
$("#tome-table").addEventListener("change", e => {
    if (!e.target.matches("[data-ft-input]") || !e.target.value) return;   // (filtre des tomes : plus haut)
    void linkFait(e.target.closest("tr[data-req]").dataset.req, e.target.value, "add");
});
$("#tome-table").addEventListener("keydown", e => {
    // Liste « associer un fait » : Échap la ferme.
    if (e.target.matches("[data-ft-input]")) {
        if (e.key === "Escape") e.target.closest("td").querySelector("[data-ft-cancel]").click();
        return;
    }
    if (!e.target.matches("input[data-field]")) return;
    if (e.key === "Enter") e.target.closest("tr").querySelector("[data-req-save]").click();
    if (e.key === "Escape") e.target.closest("tr").querySelector("[data-req-cancel]").click();
});

// Page STDHL : un seul tableau, tous STDHL. Les colonnes STDHL et Tome ont un filtre comme celui d'une colonne Excel ;
// Exigence, Titre et Test demandé, un champ de recherche. Rien n'est mémorisé.
// La colonne STDHL (nom du fichier, classe col-doc) est cachée sauf si son interrupteur, dans l'en-tête, est mis.
const STDHL_COLUMNS = [["tome", "Tome", "narrow"], ["doc", "STDHL", "col-doc narrow"], ["id", "Exigence", ""],
    ["title", "Titre (base des exigences)", ""], ["test", "Test demandé", ""]];
const STDHL_FILTERS = ["tome", "doc"];
let stdhlExport = [];        // lignes montrées (non supprimées), pour l'export Excel
// Exigence : NXV_STDHL_REQ_003.
let stdhlShowDoc = false;    // colonne STDHL montrée (interrupteur de l'en-tête, non mémorisé)
// Filtres appliqués : celui de la colonne STDHL seulement quand elle est montrée.
const stdhlFilters = () => STDHL_FILTERS.filter(k => k !== "doc" || stdhlShowDoc);
let stdhlHidden = {};        // colonne -> valeurs décochées
const stdhlSearch = {};      // colonne -> texte recherché
let stdhlFilterInfo = {};    // colonne -> [{value, count, title}]
try {
    localStorage.removeItem("nexus-v-stdhl-tab");   // onglet mémorisé par la version précédente de la page
} catch { /* stockage indisponible */
}

// ==================================================================================================================
// 13. PAGES STDHL ET FICHES D'ESSAI : tableaux, recherche, résultats modifiés
// ==================================================================================================================
// Dessine la page STDHL : toutes les lignes des STDHL en un tableau, puis les anomalies des documents montrés.
// Exigences : NXV_STDHL_REQ_001, NXV_STDHL_REQ_002.
function renderStdhl() {
    // Documents dans l'ordre alphabétique des noms, les numéros dans l'ordre naturel (FCT2 avant FCT10).
    const docs = state.stdhl.filter(d => inSelection(d.releases)).sort((a, b) => byName(a.name, b.name));
    const docName = d => d.name.replace(/\.docx$/i, "");
    $("#stdhl-count").textContent = docs.length || "";
    document.querySelector('.nav-item[data-tab="stdhl"]').title = "STDHL" + (docs.length ? ` : ${plural(docs.length, "document")}` : "");
    // Les titres et les tomes ne sont pas enregistrés avec le STDHL : ils sont pris dans les exigences.
    const known = new Map();
    for (const r of state.requirements) if (!known.has(r.id)) known.set(r.id, r);
    const all = docs.flatMap(d => d.rows.flatMap(row => row.requirements.map(id => ({
        file: d.id, doc: docName(d), id, title: known.get(id)?.title ?? "", tome: known.get(id)?.tome ?? "",
        test: row.test, deleted: row.deleted, manual: row.manual
    }))));
    const columnText = {doc: l => l.doc, tome: l => l.tome, id: l => l.id, title: l => l.title, test: l => l.test};
    const valueOf = (k, l) => columnText[k](l) || EMPTY_VALUE;
    const tomeOrder = sortedNames(Object.keys(state.reqDb.tomes ?? {}));
    stdhlFilterInfo = Object.fromEntries(STDHL_FILTERS.map(k => {
        const counts = new Map(k === "doc" ? docs.map(d => [docName(d), 0]) : []);
        for (const l of all) counts.set(valueOf(k, l), (counts.get(valueOf(k, l)) ?? 0) + (l.deleted ? 0 : 1));
        const named = [...counts.keys()].filter(v => v !== EMPTY_VALUE);
        const values = (k === "tome" ? named.sort((a, b) => (tomeOrder.indexOf(a) + 1 || 1e9) - (tomeOrder.indexOf(b) + 1 || 1e9) || byName(a, b)) : named)
            .concat(counts.has(EMPTY_VALUE) ? [EMPTY_VALUE] : []);
        return [k, values.map(v => ({value: v, count: counts.get(v),
            title: k === "doc" ? (d => d ? `${d.name} — ${d.tome ? `tome ${d.tome}` : "tous les tomes"}` : "")(docs.find(d => docName(d) === v)) : v === EMPTY_VALUE ? "exigences inconnues de la base" : ""}))];
    }));
    const hiddenIn = k => stdhlHidden[k] ??= new Set();
    const active = k => stdhlFilterInfo[k].filter(v => hiddenIn(k).has(v.value)).length;
    const searches = Object.entries(stdhlSearch).map(([k, v]) => [k, fold(v).split(" ").filter(Boolean)]).filter(([, w]) => w.length);
    const key = l => `${l.file}|${l.id}|${l.test}`;
    if (stdhlEdit && stdhlEdit.key !== null && !all.some(l => key(l) === stdhlEdit.key)) stdhlEdit = null;
    const editing = l => stdhlEdit?.key === key(l);
    const shown = all.filter(l => editing(l) || stdhlFilters().every(k => !hiddenIn(k).has(valueOf(k, l)))
        && searches.every(([k, words]) => words.every(w => fold(columnText[k](l)).includes(w))));
    const filtering = searches.length > 0 || stdhlFilters().some(active);
    $("#stdhl-table").classList.toggle("show-doc", stdhlShowDoc);
    $("#stdhl-show-doc").checked = stdhlShowDoc;
    $("#stdhl-filters").hidden = $("#stdhl-toolbar").hidden = !docs.length;
    // L'export Excel prend les lignes montrées, sans les supprimées (toutes sans filtre).
    stdhlExport = shown.filter(l => !l.deleted).map(l => [l.tome, l.doc, l.id, l.title, l.test]);
    $("#stdhl-export").title = `${filtering ? "Les lignes affichées par le filtre" : "Toutes les lignes"}, non supprimées (${stdhlExport.length}) : une seule feuille`;
    $("#stdhl-filter-count").textContent = filtering ? `${plural(shown.length, "ligne affichée", "lignes affichées")} sur ${all.length}` : "";
    $("#stdhl-hint").textContent = docs.length ? selectionNote(docs.length, state.stdhl.length, "STDHL").replace(/^ — /, "") : "Aucun STDHL : en importer depuis la page Accueil (après les Exigences).";
    $("#stdhl-hint").hidden = !$("#stdhl-hint").textContent;
    // Anomalies des documents montrés par le filtre STDHL.
    const issues = docs.filter(d => !stdhlShowDoc || !hiddenIn("doc").has(docName(d))).flatMap(d => d.issues.map(e => `<div class="doc"><b>${escapeHtml(docName(d))}</b> : ${escapeHtml(e)}</div>`));
    $("#stdhl-issues").innerHTML = issues.length ? `<h3>Anomalies des STDHL (${issues.length})</h3>` + issues.join("") : "";
    const $table = $("#stdhl-table");
    if (!docs.length) {
        $table.innerHTML = "";
        $table.dataset.docs = "";
        return;
    }
    // Choix proposés à la saisie : les exigences de la base, et les tests déjà connus.
    $("#stdhl-req-list").innerHTML = state.requirements.map(r => `<option value="${escapeHtml(r.id)}">${escapeHtml(r.title)}</option>`).join("");
    $("#stdhl-test-list").innerHTML = [...new Set(state.stdhl.flatMap(d => d.rows.map(r => r.test)).filter(Boolean))].sort(byName)
        .map(t => `<option value="${escapeHtml(t)}"></option>`).join("");
    // Ligne en cours de modification (ou d'ajout) : champs de saisie, comme dans la page Exigences ; une nouvelle ligne
    // choisit son STDHL (le premier montré par défaut).
    // Colonne STDHL cachée : le choix du STDHL d'une nouvelle ligne passe dans la cellule Tome (vide pour elle).
    const firstShown = docs.find(d => !stdhlShowDoc || !hiddenIn("doc").has(docName(d))) ?? docs[0];
    const docChoice = `<select data-stdhl-field="file" aria-label="STDHL" title="STDHL de la nouvelle ligne">${docs.map(d => `<option value="${d.id}" ${d === firstShown ? "selected" : ""}>${escapeHtml(docName(d))}</option>`).join("")}</select>`;
    const editRow = l => `<tr class="req-manual" data-stdhl-file="${l.file ?? ""}" data-stdhl-req="${escapeHtml(l.id ?? "")}" data-stdhl-test="${escapeHtml(l.test ?? "")}">
      <td>${l.file ? escapeHtml(l.tome ?? "") : stdhlShowDoc ? "" : docChoice}</td>
      <td class="col-doc">${l.file ? escapeHtml(l.doc) : stdhlShowDoc ? docChoice : ""}</td>
      <td><input type="text" class="mono" data-stdhl-field="requirement" list="stdhl-req-list" value="${escapeHtml(l.id ?? "")}"
        placeholder="Exigence" spellcheck="false"></td>
      <td class="wrap">${escapeHtml(l.title ?? "")}</td>
      <td><input type="text" class="mono" data-stdhl-field="test" list="stdhl-test-list" value="${escapeHtml(l.test ?? "")}"
        placeholder="Test demandé (fiche SYS_)" spellcheck="false"></td>
      <td class="actions"><button class="small icon ok" data-stdhl-save title="Enregistrer" aria-label="Enregistrer">✓</button>
        <button class="small icon ko" data-stdhl-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    const viewRow = l => `<tr class="${l.deleted ? "req-deleted" : l.manual ? "req-manual" : ""}" data-stdhl-file="${l.file}" data-stdhl-req="${escapeHtml(l.id)}"
          data-stdhl-test="${escapeHtml(l.test)}" title="${l.deleted ? "supprimée à la main" : l.manual ? "ajoutée à la main" : ""}">
        <td>${escapeHtml(l.tome)}</td><td class="col-doc">${escapeHtml(l.doc)}</td><td class="id">${traceLink(l.id)}</td><td class="wrap">${escapeHtml(l.title)}</td><td>${escapeHtml(l.test)}</td>
        <td class="actions">${l.deleted ? `<button class="small" data-stdhl-action="restore" title="Rétablir la ligne">Rétablir</button>` : `<button class="small" data-stdhl-edit title="Modifier" aria-label="Modifier la ligne ${escapeHtml(l.id)}">✎</button>
             <button class="small" data-stdhl-action="delete" title="Supprimer la ligne (gardée barrée, non vérifiée)"
               aria-label="Supprimer la ligne ${escapeHtml(l.id)}">✕</button>`}</td></tr>`;
    // En-tête : titres, puis les filtres et les champs de recherche ; refait seulement quand la liste des STDHL change.
    if ($table.dataset.docs !== docs.map(d => d.id).join(",") || !$table.tHead) {
        $table.dataset.docs = docs.map(d => d.id).join(",");
        $table.innerHTML = `<thead><tr>${STDHL_COLUMNS.map(([, label, cls]) => `<th class="${cls}">${label}</th>`).join("")}<th></th></tr>
          <tr class="col-search">${STDHL_COLUMNS.map(([k, label, cls]) => `<th class="${cls}">${STDHL_FILTERS.includes(k) ? `<button type="button" class="col-filter-open" data-filter-open="${k}"
          aria-haspopup="true" aria-expanded="false"></button>${k === "doc" ? `<div class="col-filter" id="stdhl-col-filter" role="dialog" hidden></div>` : ""}` : `<input type="search" data-col-search="${k}" value="${escapeHtml(stdhlSearch[k] ?? "")}"
          title="Rechercher dans la colonne ${label}" aria-label="Rechercher dans la colonne ${label}" spellcheck="false">`}</th>`).join("")}<th class="actions"><button type="button" class="small" id="stdhl-filter-clear" hidden title="Tous les filtres et toutes les recherches du tableau effacés">Effacer</button></th></tr></thead><tbody></tbody>`;
    }
    $("#stdhl-filter-clear").hidden = !filtering;
    for (const k of STDHL_FILTERS) filterButton($table.querySelector(`[data-filter-open="${k}"]`), STDHL_COLUMNS.find(c => c[0] === k)[1], active(k), stdhlFilterInfo[k].length);
    $table.tBodies[0].innerHTML = (stdhlEdit?.key === null ? editRow({}) : "") + shown.map(l => editing(l) ? editRow(l) : viewRow(l)).join("")
        + (shown.length || stdhlEdit?.key === null ? "" : `<tr><td colspan="${STDHL_COLUMNS.length + 1}" class="empty">${all.length ? "Aucune ligne ne correspond aux filtres." : "Aucune exigence de la base dans ces STDHL."}</td></tr>`);
}

columnFilters({
    table: "#stdhl-table", popup: "stdhl-col-filter", label: col => STDHL_COLUMNS.find(c => c[0] === col)[1],
    info: () => stdhlFilterInfo, hidden: () => stdhlHidden, render: () => renderStdhl()
});
// Interrupteur « Fichier STDHL » : montre ou cache la colonne du nom du fichier.
$("#stdhl-show-doc").addEventListener("change", e => {
    stdhlShowDoc = e.target.checked;
    renderStdhl();
});
// Recherche de chaque colonne, appliquée pendant la saisie ; « Effacer » : toutes les valeurs, aucune recherche.
$("#stdhl-table").addEventListener("input", e => {
    if (!e.target.matches("[data-col-search]")) return;
    stdhlSearch[e.target.dataset.colSearch] = e.target.value;
    renderStdhl();
});
$("#stdhl-table").addEventListener("click", e => {
    if (!e.target.closest("#stdhl-filter-clear")) return;
    for (const k of Object.keys(stdhlSearch)) delete stdhlSearch[k];
    for (const input of document.querySelectorAll("#stdhl-table [data-col-search]")) input.value = "";
    stdhlHidden = {};
    renderStdhl();
});

// Modifications à la main des lignes des STDHL : ✎ met la ligne en saisie, ✓ l'enregistre, ✕ annule ; ✕ sur une
// ligne la supprime (gardée barrée), « Rétablir » annule la suppression ; « Ajouter une exigence » ajoute une ligne au
// STDHL choisi.
let stdhlEdit = null;   // { key: "n° du STDHL|exigence|test" } de la ligne modifiée ; key null : nouvelle ligne
// Exigences : NXV_STDHL_REQ_004, NXV_STDHL_REQ_005.
async function saveStdhlChange(fileId, body) {
    try {
        await request("api/stdhl/edit", jsonOptions("POST", {file_id: fileId, ...body}));
        $("#stdhl-status").textContent = "";
        stdhlEdit = null;
        await refresh();
    } catch (err) {
        $("#stdhl-status").textContent = err.message;
    }
}

// Export Excel des lignes montrées : envoyées au serveur, le fichier reçu est enregistré sous le nom qu'il donne.
$("#stdhl-export").addEventListener("click", async () => {
    try {
        const response = await request("api/stdhl/export", jsonOptions("POST", {rows: stdhlExport}));
        const name = /filename="([^"]+)"/.exec(response.headers.get("Content-Disposition") ?? "")?.[1] ?? "NEXUS-V_STDHL.xlsx";
        const link = Object.assign(document.createElement("a"), {href: URL.createObjectURL(await response.blob()), download: name});
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
        $("#stdhl-status").textContent = "";
    } catch (e) {
        $("#stdhl-status").textContent = (e.message || String(e));
    }
});

$("#stdhl-add").addEventListener("click", () => {
    stdhlEdit = {key: null};
    $("#stdhl-status").textContent = "";
    renderStdhl();
    document.querySelector('#stdhl-table input[data-stdhl-field="requirement"]')?.focus();
});
$("#stdhl-table").addEventListener("click", e => {
    const tr = e.target.closest("tr[data-stdhl-req]");
    if (!tr) return;
    const file = Number(tr.dataset.stdhlFile) || null;
    const old = {requirement: tr.dataset.stdhlReq, test: tr.dataset.stdhlTest};
    const value = f => tr.querySelector(`[data-stdhl-field="${f}"]`)?.value.trim() ?? "";
    const act = e.target.closest("[data-stdhl-action]");
    if (act) return saveStdhlChange(file, {action: act.dataset.stdhlAction, ...old});
    if (e.target.closest("[data-stdhl-edit]")) {
        stdhlEdit = {key: `${file}|${old.requirement}|${old.test}`};
        $("#stdhl-status").textContent = "";
        renderStdhl();
        showEditedRow(`#stdhl-table tr[data-stdhl-file="${file}"][data-stdhl-req="${CSS.escape(old.requirement)}"][data-stdhl-test="${CSS.escape(old.test)}"]`);
    } else if (e.target.closest("[data-stdhl-cancel]")) {
        stdhlEdit = null;
        $("#stdhl-status").textContent = "";
        renderStdhl();
    } else if (e.target.closest("[data-stdhl-save]")) {
        if (stdhlEdit?.key === null) void saveStdhlChange(Number(value("file")), {
            action: "add", requirement: value("requirement"), test: value("test")
        }); else void saveStdhlChange(file, {
            action: "update", ...old, new_requirement: value("requirement"), new_test: value("test")
        });
    }
});
$("#stdhl-table").addEventListener("keydown", e => {
    if (!e.target.matches("input[data-stdhl-field]")) return;
    if (e.key === "Enter") e.target.closest("tr").querySelector("[data-stdhl-save]").click();
    if (e.key === "Escape") e.target.closest("tr").querySelector("[data-stdhl-cancel]").click();
});

const FICHES_TAB_KEY = "nexus-v-fiches-tab";
let fichesTab = (() => {
    try {
        return localStorage.getItem(FICHES_TAB_KEY);
    } catch {
        return null;
    }
})();

// Dessine la page Résultats : un onglet par fichier, avec ses tests, test cases et exigences.
// Exigences : NXV_GEN_REQ_018, NXV_RESULT_REQ_001, NXV_RESULT_REQ_002, NXV_RESULT_REQ_003, NXV_RESULT_REQ_006.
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
    // Le serveur donne PASSED, FAILED, NOT_RUN ou PARTIAL (test cases PASSED et NOT RUN).
    const label = r => r === "PARTIAL" ? "PARTIALLY PASSED" : (r || "NOT_RUN").replace("_", " ");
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
        searched([], "fiches", () => []);
        $("#fiches-hint").textContent = "Aucun fichier de résultats : en importer depuis la page Accueil (après les Exigences).";
        $("#fiches-table").innerHTML = "";
        return;
    }
    const reqs = ids => ids.map(i => `<div class="id">${traceLink(i, byId.get(i)?.title ?? "exigence inconnue", byId.has(i))}</div>`).join("");
    // Le test : ses test cases, fichier par fichier, filtrés sur le test case, le résultat, les exigences et leurs titres.
    const lines = tab.parts.flatMap(p => p.t.cases.map(c => ({p, c})));
    const shown = searched(lines, "fiches", ({c}) => [c.test_case, label(c.result), ...c.requirements, ...c.requirements.map(i => byId.get(i)?.title ?? "")]);
    const several = tab.parts.length > 1;
    $("#fiches-hint").innerHTML = `${escapeHtml(tab.label)} ${tag(tab.result)} — ${plural(lines.length, "test case")}, ` + `${plural(new Set(lines.flatMap(l => l.c.requirements)).size, "exigence")} — ` + escapeHtml(tab.parts.map(p => `${p.doc.name} (${p.doc.platform || "plateforme inconnue"})`).join(", ")) + `. <span title="FAILED dès qu'un test case a échoué, NOT RUN quand aucun n'est exécuté, PARTIALLY PASSED quand certains seulement sont passés, PASSED sinon">Le résultat du test vient de ceux de ses test cases.</span>` + escapeHtml(selectionNote(docs.length, state.xmls.length, "fichier"));
    const result = (c, p) => `<select class="tag ${cls(c.result)}" data-fiche-result data-file="${p.doc.id}"
      data-test="${escapeHtml(p.t.test)}" data-case="${escapeHtml(c.test_case)}" aria-label="Résultat de ${escapeHtml(c.test_case)}">${["PASSED", "FAILED", "NOT RUN"].map(v => `<option ${v === label(c.result) ? "selected" : ""}>${v}</option>`).join("")}</select>`;
    $("#fiches-table").innerHTML = `<thead><tr><th>Test case</th><th>Résultat</th><th>Exigences</th></tr></thead><tbody>${tab.parts.map(p => {
        const rows = shown.filter(l => l.p === p);
        if (!rows.length) return "";
        return (several ? `<tr class="fe-test"><td colspan="3"><strong>${escapeHtml(p.doc.name)}</strong>
          <span class="hint">${escapeHtml(p.doc.platform || "plateforme inconnue")}</span> ${tag(p.t.result)}</td></tr>` : "") + rows.map(({c}) => `<tr><td class="wrap">${escapeHtml(c.test_case)}</td><td>${result(c, p)}</td>
            <td>${reqs(c.requirements)}</td></tr>`).join("");
    }).join("")}</tbody>`;
}

// Page Robot : un test (une fiche Robot) à la fois, choisi dans la liste de gauche, le dernier ouvert étant mémorisé.
const ROBOT_TAB_KEY = "nexus-v-robot-tab";
let robotTab = (() => {
    try {
        return localStorage.getItem(ROBOT_TAB_KEY);
    } catch {
        return null;
    }
})();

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
        searched([], "robot", () => []);
        $("#robot-hint").textContent = "Aucune fiche Robot : en importer depuis la page Accueil (après les Exigences).";
        $("#robot-table").innerHTML = "";
        $("#robot-issues").innerHTML = "";
        return;
    }
    const lines = doc.rows.map(l => ({id: l.requirements[0], title: byId.get(l.requirements[0])?.title ?? "", cases: l.test_cases}));
    const shown = searched(lines, "robot", l => [l.id, l.title, l.cases]);
    $("#robot-hint").textContent = `${doc.test} — ${doc.name} — ${doc.platform || "plateforme inconnue"} — ${doc.cases || "aucun test case"}, ${plural(doc.rows.length, "exigence")}.` + selectionNote(docs.length, state.robot.length, "fiche");
    $("#robot-table").innerHTML = `<thead><tr><th>Exigence</th><th>Titre (base des exigences)</th><th>Test cases qui la citent</th></tr></thead>` + `<tbody>${shown.map(l => `<tr><td class="id">${traceLink(l.id, l.title, byId.has(l.id))}</td>
        <td class="wrap">${escapeHtml(l.title)}</td><td class="wrap">${escapeHtml(l.cases)}</td></tr>`).join("") || `<tr><td colspan="3" class="empty">${lines.length ? "Aucune ligne ne correspond au filtre." : "Aucune exigence enregistrée pour cette fiche Robot."}</td></tr>`}</tbody>`;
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

// Lignes de la page `key` (robot, fiches) qui contiennent chaque mot de son champ de recherche (casse et accents
// ignorés), et l'état de sa barre de recherche : montrée quand la page a des lignes, compte et bouton d'effacement
// pendant une recherche.
function searched(lines, key, fields) {
    const words = fold($(`#${key}-search`).value).split(" ").filter(Boolean);
    const kept = words.length ? lines.filter(l => {
        const text = fold(fields(l).join(" "));
        return words.every(w => text.includes(w));
    }) : lines;
    $(`#${key}-filters`).hidden = !lines.length && !words.length;
    $(`#${key}-filter-clear`).hidden = !words.length;
    $(`#${key}-filter-count`).textContent = words.length ? `${plural(kept.length, "ligne affichée", "lignes affichées")} sur ${lines.length}` : "";
    return kept;
}

for (const [key, render] of [["robot", () => renderRobot()], ["fiches", () => renderFiches()]]) {
    $(`#${key}-search`).addEventListener("input", render);
    $(`#${key}-filter-clear`).addEventListener("click", () => {
        $(`#${key}-search`).value = "";
        render();
    });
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


// Page de gestion des fichiers : un onglet par type de fichier, le dernier ouvert étant mémorisé.
const FILES_TAB_KEY = "nexus-v-files-tab";
let filesSelected = new Set(), filesShown = [], filesConfirm = false;
let filesTab = (() => {
    try {
        return localStorage.getItem(FILES_TAB_KEY);
    } catch {
        return null;
    }
})();
if (!(filesTab in SLOT_NAMES)) filesTab = "requirements";

// ==================================================================================================================
// 14. PAGE FICHIERS : liste par type, sélection, suppression
// ==================================================================================================================
// Dessine la page Gestion des fichiers pour le type de fichier en cours.
// Exigences : NXV_IMPORT_REQ_052, NXV_IMPORT_REQ_055.
// États d'un fichier comparé à son fichier d'origine (file_database.SOURCE_STATES), et pastille du menu de chaque type
// de fichier (les plans sont avec les exigences, les justificatifs avec les résultats).
// Exigences : NXV_IMPORT_REQ_072, NXV_IMPORT_REQ_073, NXV_IMPORT_REQ_075.
const SOURCE_LABELS = {
    ok: "à jour", modified: "modifié depuis son import", missing: "introuvable", nopath: "sans chemin"
};
const BADGE_SLOTS = {"requirements-count": ["requirements", "plan"], "stdhl-count": ["stdhl"], "robot-count": ["robot"],
    "fiches-count": ["xml", "justif"], "faits-count": ["ft"]};

// Pastilles du menu en orange (un fichier modifié depuis son import) ou en rouge (un fichier introuvable), avec les
// nombres dans l'infobulle ; bandeau de l'accueil qui compte les fichiers à mettre à jour.
// Exigences : NXV_IMPORT_REQ_073, NXV_IMPORT_REQ_074, NXV_GEN_REQ_018.
function renderSources() {
    const records = state.records ?? [];
    const count = (list, s) => list.filter(r => r.source_state === s).length;
    for (const [id, slots] of Object.entries(BADGE_SLOTS)) {
        const badge = $(`#${id}`);
        const mine = records.filter(r => slots.includes(r.slot));
        const modified = count(mine, "modified"), missing = count(mine, "missing");
        badge.classList.toggle("missing", missing > 0);
        badge.classList.toggle("modified", modified > 0 && !missing);
        const parts = [modified && plural(modified, "modifié depuis son import", "modifiés depuis leur import"),
            missing && plural(missing, "introuvable", "introuvables")].filter(Boolean);
        badge.title = parts.length ? `${plural(mine.length, "fichier")}, dont ${parts.join(" et ")}` : "";
    }
    const modified = count(records, "modified"), missing = count(records, "missing");
    const banner = $("#sources-banner");
    banner.hidden = !modified && !missing;
    banner.classList.toggle("missing", missing > 0);
    $("#sources-text").textContent = [
        modified && `${plural(modified, "fichier modifié", "fichiers modifiés")} depuis leur import`,
        missing && plural(missing, "fichier introuvable", "fichiers introuvables")].filter(Boolean).join(", ");
}

// Réimporte des fichiers depuis le chemin de leur fichier d'origine, type par type, par le même import qu'un choix dans
// la fenêtre de choix des fichiers (vérification et décisions comprises).
// Exigences : NXV_IMPORT_REQ_074, NXV_IMPORT_REQ_075.
async function reimport(records) {
    const slots = [...new Set(records.map(r => r.slot))];
    for (const slot of slots) {
        const files = await Promise.all(records.filter(r => r.slot === slot)
            .map(r => sourceFile(r.name, r.source_path)));
        await loadFiles(slot, files);
    }
}

// Introuvable : le chercher par la fenêtre de choix des fichiers et le réimporter, oublier son chemin, ou supprimer ses
// données de la base (après confirmation).
// Exigences : NXV_IMPORT_REQ_074, NXV_IMPORT_REQ_075.
async function settleMissing(action, id) {
    const record = state.records.find(r => r.id === id);
    if (!record) return;
    if (action === "find") {
        const files = await pickFiles(record.slot, false);
        if (files.length) await loadFiles(record.slot, files);
    } else if (action === "forget") {
        await store.forgetSource(id);
        await refresh();
    } else if (action === "delete") {
        await deleteFile(id);
    }
}

// Fenêtre de mise à jour : les fichiers modifiés, cochés par défaut, à réimporter depuis leur chemin ; pour chaque
// fichier introuvable, ses trois décisions.
// Exigence : NXV_IMPORT_REQ_074.
function openSourcesDialog() {
    const dialog = $("#sources-dialog");
    const row = (r, tail) => `<div class="source-row">${tail}<div><strong>${escapeHtml(r.name)}</strong>
        <div class="hint">${escapeHtml(SLOT_NAMES[r.slot] ?? r.slot)} — ${escapeHtml(r.source_path)}</div></div></div>`;
    const draw = () => {
        const modified = state.records.filter(r => r.source_state === "modified");
        const missing = state.records.filter(r => r.source_state === "missing");
        if (!modified.length && !missing.length) {
            dialog.close();
            return false;
        }
        $("#sources-body").innerHTML = (modified.length ? `<h3>Modifiés depuis leur import</h3>` + modified.map(r =>
                row(r, `<input type="checkbox" data-source-pick="${r.id}" checked
                               aria-label="Réimporter ${escapeHtml(r.name)}">`)).join("") : "")
            + (missing.length ? `<h3>Introuvables</h3>` + missing.map(r => row(r, "")
                + `<div class="toolbar"><button class="small" data-missing="find" data-id="${r.id}">Chercher…</button>
                   <button class="small" data-missing="forget" data-id="${r.id}">Oublier le chemin</button>
                   <button class="small danger" data-missing="delete" data-id="${r.id}">Supprimer de la base</button>
                   </div>`).join("") : "");
        $("#sources-reimport").hidden = !modified.length;
        return true;
    };
    $("#sources-body").onclick = async e => {
        const button = e.target.closest("[data-missing]");
        if (!button) return;
        try {
            if (button.dataset.missing !== "forget") dialog.close();
            await settleMissing(button.dataset.missing, Number(button.dataset.id));
            if (dialog.open) draw();
        } catch (err) {
            showMessage(err.message || String(err));
        }
    };
    $("#sources-reimport").onclick = async () => {
        const ids = new Set([...document.querySelectorAll("[data-source-pick]:checked")]
            .map(c => Number(c.dataset.sourcePick)));
        if (!ids.size) return;
        dialog.close();
        try {
            await reimport(state.records.filter(r => ids.has(r.id)));
        } catch (err) {
            showMessage(err.message || String(err));
        }
    };
    $("#sources-close").onclick = () => dialog.close();
    if (draw() && !dialog.open) dialog.showModal();
}

$("#sources-update").addEventListener("click", openSourcesDialog);

// Contrôle des fichiers d'origine à la demande (page Fichiers).
// Exigences : NXV_IMPORT_REQ_072, NXV_IMPORT_REQ_075.
$("#files-check").addEventListener("click", async () => {
    $("#files-check-status").textContent = "Contrôle…";
    try {
        await store.checkSources();
        await refresh();
        const records = state.records;
        const n = s => records.filter(r => r.source_state === s).length;
        $("#files-check-status").textContent = "Contrôle fait : "
            + `${plural(n("modified"), "fichier modifié", "fichiers modifiés")}, `
            + `${plural(n("missing"), "fichier introuvable", "fichiers introuvables")}.`;
    } catch (err) {
        $("#files-check-status").textContent = "";
        showMessage(err.message || String(err));
    }
});

// Exigence : NXV_IMPORT_REQ_075.
function renderFiles() {
    $("#files-tabs").innerHTML = Object.entries(SLOT_NAMES).map(([slot, name]) => `<button class="subtab ${slot === filesTab ? "active" : ""}" role="tab" aria-selected="${slot === filesTab}" data-files-tab="${slot}">` + `${escapeHtml(name)}<span class="n">(${state.records.filter(r => r.slot === slot).length})</span></button>`).join("");
    const all = state.records.filter(r => r.slot === filesTab);
    // Les plans, STDHL et fiches s'appliquent à des releases : seuls ceux de la sélection sont montrés.
    const records = all.filter(r => !ATTACHED.has(r.slot) || inSelection(r.releases)).sort((a, b) => b.id - a.id);
    filesSelected = new Set(records.map(r => r.id).filter(id => filesSelected.has(id)));   // seulement ce qui est montré
    filesShown = records.map(r => r.id);
    $("#files-table").innerHTML = `<thead><tr><th><input type="checkbox" id="files-all" title="Tout sélectionner" aria-label="Tout sélectionner"></th><th>N°</th><th>Fichier</th><th>Tome</th>` + `${filesTab === "stdhl" || filesTab === "xml" ? "<th>Format</th>" : filesTab === "robot" ? "<th>Test cases</th>" : ""}<th>État</th><th>Rapport</th><th></th></tr></thead>` + `<tbody>${records.map(r => `<tr>
        <td><input type="checkbox" data-file-select="${r.id}" ${filesSelected.has(r.id) ? "checked" : ""}
                   aria-label="Sélectionner ${escapeHtml(r.name)}"></td>
        <td>${r.id}</td>
        <td>${escapeHtml(r.name)}<div class="hint">${escapeHtml(r.stored_name)}</div></td>
        <td>${escapeHtml(r.tome ?? (["stdhl", "robot", "xml"].includes(filesTab) ? "tous" : ""))}</td>
        ${filesTab === "stdhl" || filesTab === "xml" || filesTab === "robot" ? `<td>${escapeHtml(r.format ?? "")}</td>` : ""}
        <td><span class="source-state ${r.source_state}"
                  title="${escapeHtml(r.source_path || "chemin du fichier d'origine inconnu")}">${
                      SOURCE_LABELS[r.source_state] ?? ""}</span>
            ${r.source_state === "modified" ? `<button class="small" data-reimport="${r.id}">Réimporter</button>` : ""}
            ${r.source_state === "missing" ? `
              <button class="small" data-missing="find" data-id="${r.id}">Chercher…</button>
              <button class="small" data-missing="forget" data-id="${r.id}">Oublier le chemin</button>` : ""}</td>
        <td>${r.report ? `<button class="small" data-report="${r.id}">Ouvrir</button>` : "—"}</td>
        <td><button class="small" data-delete="${r.id}">Supprimer</button></td></tr>`).join("") || `<tr><td colspan="8" class="empty">Aucun fichier de ce type importé.</td></tr>`}</tbody>`;
    drawFilesSelection();
}

// Ce qui vient d'un groupe de fichiers (Set de numéros) et part avec eux, hors exigences : « 3 justificatifs, 2 faits
// techniques », ou "".
// Exigence : NXV_IMPORT_REQ_053.
function ownedData(group) {
    const own = list => (list ?? []).filter(x => group.has(x.file_id)).length;
    const justifs = own(state.justifsDb?.justifs), facts = own(state.faitsDb?.faits);
    return [justifs && plural(justifs, "justificatif"), facts && plural(facts, "fait technique", "faits techniques")].filter(Boolean).join(", ");
}

// Sélection de fichiers à supprimer en une fois : nombre choisi, exigences qui partent avec eux, confirmation.
// Exigence : NXV_IMPORT_REQ_055.
function drawFilesSelection() {
    const n = filesSelected.size;
    if (!n) filesConfirm = false;
    // Avec les fichiers de leur groupe (fichiers d'exigences d'un même tome), supprimés ensemble.
    const grouped = new Set([...filesSelected].flatMap(fileGroup));
    const extra = grouped.size - n;
    $("#files-toolbar").hidden = !n;
    const all = $("#files-all");
    all.checked = n > 0 && n === filesShown.length;
    all.indeterminate = n > 0 && n < filesShown.length;
    const linked = Object.values(state.reqDb?.tomes ?? {})
        .flatMap(t => t.requirements).filter(r => grouped.has(r.file_id)).length;
    const files = plural(n, "fichier sélectionné", "fichiers sélectionnés");
    const owned = ownedData(grouped);
    const more = extra ? `, avec ${plural(extra, "autre fichier")} du même tome (premier import ou complément)` : "";
    $("#files-selection").textContent = filesConfirm ? `Supprimer ${plural(grouped.size, "fichier")}${linked ? ` et ${plural(linked, "exigence")} de la base` : ""}${owned ? `, avec ${owned} (même modifiés à la main)` : ""} ?` : files + more + (linked ? ` (${plural(linked, "exigence liée", "exigences liées")})` : "");
    // La confirmation nomme tous les fichiers supprimés (NXV_IMPORT_REQ_054).
    $("#files-names").hidden = !filesConfirm;
    $("#files-names").innerHTML = state.records.filter(r => grouped.has(r.id)).map(r => `<li>${escapeHtml(r.stored_name)}</li>`).join("");
    $("#files-delete").hidden = filesConfirm;
    $("#files-delete-ok").hidden = $("#files-delete-cancel").hidden = !filesConfirm;
}

$("#files-delete").addEventListener("click", () => {
    filesConfirm = true;
    drawFilesSelection();
});
$("#files-delete-cancel").addEventListener("click", () => {
    filesConfirm = false;
    drawFilesSelection();
});
$("#files-delete-ok").addEventListener("click", async () => {
    try {
        await store.removeMany([...filesSelected]);
        filesSelected = new Set();
        filesConfirm = false;
        await refresh();
    } catch (e) {
        showMessage("Suppression impossible : " + (e.message || e));
    }
});
$("#files-table").addEventListener("change", e => {
    if (e.target.id === "files-all") {
        filesSelected = new Set(e.target.checked ? filesShown : []);
        for (const box of document.querySelectorAll("[data-file-select]")) box.checked = e.target.checked;
    } else if (e.target.dataset.fileSelect) {
        const id = Number(e.target.dataset.fileSelect);
        if (e.target.checked) filesSelected.add(id); else filesSelected.delete(id);
    } else return;
    filesConfirm = false;
    drawFilesSelection();
});

$("#files-tabs").addEventListener("click", e => {
    const tab = e.target.closest("[data-files-tab]");
    if (!tab) return;
    filesTab = tab.dataset.filesTab;
    filesSelected = new Set();
    try {
        localStorage.setItem(FILES_TAB_KEY, filesTab);
    } catch { /* stockage indisponible */
    }
    renderFiles();
});

// ==================================================================================================================
// 15. PAGE TABLES DE LA BASE : un onglet par table, lignes modifiables
// ==================================================================================================================
// Tables de la base : un onglet par table ; le serveur lit et modifie les lignes (NexusDatabase).
const DB_TAB_KEY = "nexus-v-db-tab";
let dbTab = (() => {
    try {
        return localStorage.getItem(DB_TAB_KEY);
    } catch {
        return null;
    }
})();
let dbList = [], dbData = null;
let dbEdit = null;      // ligne en cours de modification : son rowid, ou « new »
let dbConfirm = null;   // ligne dont la suppression est en cours de confirmation
let dbQuery = "";

const dbCell = v => v === null || v === undefined ? "" : String(v);

// Lit la liste des tables et la table en cours, puis les dessine.
// Exigence : NXV_BASE_REQ_001.
async function renderTables() {
    try {
        dbList = await store.getTables();
        if (!dbList.some(t => t.name === dbTab)) dbTab = dbList[0]?.name ?? null;
        dbData = dbTab ? await store.getTable(dbTab) : null;
    } catch (e) {
        dbList = [];
        dbData = null;
        $("#db-status").textContent = "Tables indisponibles : " + (e.message || e);
    }
    drawTable();
}

// Dessine les onglets et les lignes de la table en cours d'après ce qui est déjà lu.
// Exigence : NXV_BASE_REQ_001.
function drawTable() {
    const $dbHint = $("#db-hint");
    const $dbTable = $("#db-table");
    // Trois rangées d'onglets : fichiers et contenu des documents, listes de la configuration (list_*), les autres
    // tables.
    const tab = t => `<button class="subtab ${t.name === dbTab ? "active" : ""}" role="tab" aria-selected="${t.name === dbTab}" data-db-tab="${escapeHtml(t.name)}">` + `${escapeHtml(t.name)}<span class="n">(${t.rows})</span></button>`;
    $("#db-tabs").innerHTML = [1, 2].map(g => dbList.filter(t => (t.group ?? 2) === g))
        .filter(row => row.length).map(row => `<div class="subtabs db-tab-row">${row.map(tab).join("")}</div>`).join("");
    if (!dbData) {
        $dbTable.innerHTML = "";
        $dbHint.textContent = "";
        return;
    }
    const {columns, rows} = dbData;
    const query = dbQuery.trim().toUpperCase();
    const shown = rows.filter(r => r.rowid === dbEdit || !query || columns.some(c => dbCell(r.values[c.name]).toUpperCase().includes(query)));
    $dbHint.textContent = `${plural(shown.length, "ligne")}${shown.length < rows.length ? ` sur ${rows.length}` : ""}.`;
    const editRow = r => `<tr class="req-manual" data-rowid="${r?.rowid ?? "new"}">${columns.map(c => {
        const value = dbCell(r?.values[c.name]);
        // Les nombres courts ont un champ étroit ; un champ texte est aussi large que sa plus longue ligne, entre 110 et
        // 320 px.
        const longest = Math.max(...value.split("\n").map(line => line.length));
        const num = /INT|REAL|NUM/i.test(c.type) ? ` class="num"` : ` style="min-width: ${Math.min(Math.max(longest * 8 + 24, 110), 320)}px"`;
        return `<td><textarea${num} rows="${Math.min(value.split("\n").length, 5)}" data-db-field="${escapeHtml(c.name)}" spellcheck="false">${escapeHtml(value)}</textarea></td>`;
    }).join("")}<td class="actions"><button class="small icon ok" data-db-save title="Enregistrer" aria-label="Enregistrer">✓</button>
      <button class="small icon ko" data-db-cancel title="Annuler" aria-label="Annuler">✕</button></td></tr>`;
    const viewRow = r => `<tr data-rowid="${r.rowid}">${columns.map(c => {
        const value = dbCell(r.values[c.name]);
        return `<td title="${escapeHtml(value)}">${escapeHtml(value.replaceAll("\n", " · "))}</td>`;
    }).join("")}<td class="actions">${dbConfirm === r.rowid ? `<button class="small icon ok" data-db-delete-ok title="Confirmer la suppression" aria-label="Confirmer la suppression">✓</button>
         <button class="small icon ko" data-db-cancel title="Annuler" aria-label="Annuler">✕</button>` : `<button class="small" data-db-edit title="Modifier">✎</button>
         <button class="small" data-db-delete title="Supprimer">✕</button>`}</td></tr>`;
    $dbTable.innerHTML = `<thead><tr>${columns.map(c => `<th>${escapeHtml(c.name)}<small>${escapeHtml(c.type.toLowerCase())}${c.key ? ", clé" : ""}</small></th>`).join("")}<th></th></tr></thead>` + `<tbody>${dbEdit === "new" ? editRow(null) : ""}${shown.map(r => r.rowid === dbEdit ? editRow(r) : viewRow(r)).join("")}</tbody>`;
}

// Après une modification : cette table, puis tout ce qui montre les données de la base.
async function afterTableChange() {
    dbEdit = dbConfirm = null;
    $("#db-status").textContent = "";
    await renderTables();
    state.config = await store.getConfig();
    state.draft = toDraft(state.config);
    renderConfig();
    await refresh();
}

// Envoie la ligne en cours de modification : seulement les valeurs changées, ou chaque valeur d'une nouvelle ligne.
// Exigence : NXV_BASE_REQ_001.
async function saveTableRow(tr) {
    const original = dbData.rows.find(r => r.rowid === dbEdit);
    const values = {};
    for (const field of tr.querySelectorAll("[data-db-field]")) {
        const name = field.dataset.dbField;
        if (!original || field.value !== dbCell(original.values[name])) values[name] = field.value;
    }
    if (original) await store.saveRow(dbTab, dbEdit, values); else await store.addRow(dbTab, values);
}

const $dbStatus = $("#db-status");
$("[data-panel=tables]").addEventListener("click", async e => {
    const target = e.target;
    const tr = target.closest("tr");
    const rowid = Number(tr?.dataset.rowid);
    try {
        if (target.dataset.dbTab) {
            dbTab = target.dataset.dbTab;
            dbEdit = dbConfirm = null;
            dbQuery = $("#db-search").value = "";
            $dbStatus.textContent = "";
            try {
                localStorage.setItem(DB_TAB_KEY, dbTab);
            } catch { /* stockage indisponible */
            }
            await renderTables();
        } else if (target.id === "db-add") {
            dbEdit = "new";
            dbConfirm = null;
            drawTable();
        } else if (target.matches("[data-db-edit]")) {
            dbEdit = rowid;
            dbConfirm = null;
            drawTable();
        } else if (target.matches("[data-db-delete]")) {
            dbConfirm = rowid;
            dbEdit = null;
            drawTable();
        } else if (target.matches("[data-db-cancel]")) {
            dbEdit = dbConfirm = null;
            $dbStatus.textContent = "";
            drawTable();
        } else if (target.matches("[data-db-save]")) {
            await saveTableRow(tr);
            await afterTableChange();
        } else if (target.matches("[data-db-delete-ok]")) {
            await store.removeRow(dbTab, rowid);
            await afterTableChange();
        }
    } catch (err) {
        $dbStatus.textContent = err.message || err;
    }
});
$("#db-search").addEventListener("input", e => {
    dbQuery = e.target.value;
    drawTable();
});

// ==================================================================================================================
// 16. IMPORT DES FICHIERS ET RAFRAÎCHISSEMENT : refresh(), loadFiles(), rapports
// ==================================================================================================================
// Recharge tout depuis le serveur et lance la vérification.
// Exigence : NXV_TRACE_REQ_001.
async function refresh() {
    // Recharge tout ce que montrent les pages, dans cet ordre : fichiers, contenus des documents, exigences ; puis chaque
    // page est redessinée et la vérification se lance.
    try {
        state.records = await store.list();
    } catch (e) {
        showMessage("Liste des fichiers indisponible : " + (e.message || e));
    }
    lockRelease();   // la release ne change que tant qu'aucun fichier n'est importé
    applyMoc();      // de même pour le MOC utilisé, dès qu'une exigence est importée
    if (state.draft) renderProcess();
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
    renderFaits();
    // Les exigences supprimées à la main restent dans la base (barrées) mais ne sont pas vérifiées.
    state.requirements = Object.entries(state.reqDb.tomes)
        .flatMap(([tome, t]) => t.requirements.filter(r => !r.deleted).map(r => ({...r, tome})));
    renderTomes();
    renderJustifs();
    // Plans : contenu et lignes vérifiées donnés par le serveur ; tome et releases sont ceux choisis à l'import.
    state.plans = Object.values(state.plansDb.plans).map(p => ({
        id: p.file_id, name: p.name, tome: p.tome, releases: p.releases, rows: p.rows
    }));
    renderStats();
    // STDHL et fiches : contenu donné par le serveur.
    state.stdhl = Object.values(state.stdhlDb.stdhl).map(d => ({
        id: d.file_id, name: d.name, tome: d.tome, releases: d.releases, rows: d.rows, issues: d.issues
    }));
    renderStdhl();
    // Fiches Robot : contenu donné par le serveur.
    state.robot = Object.values(state.robotDb.robot).map(d => ({
        id: d.file_id, name: d.name, test: d.test, platform: d.platform, cases: d.cases, releases: d.releases,
        rows: d.rows, issues: d.issues
    }));
    renderRobot();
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
    renderFiches();

    renderCards();
    renderReportList();
    renderFiles();
    renderSources();
    await check();
}

// Importe les fichiers déposés sur une boîte : analyse, demande du rattachement, puis enregistrement de chacun.
// Exigences : NXV_IMPORT_REQ_002, NXV_IMPORT_REQ_035, NXV_IMPORT_REQ_056.
// Ordre des fichiers d'un lot : leur nom, sans tenir compte des majuscules, les nombres dans l'ordre naturel (FCT2 avant
// FCT10) ; la même règle que la vérification (file_check.file_order, nexus_db.natural_key), pour le même ordre.
// Exigences : NXV_IMPORT_REQ_056, NXV_VERIF_REQ_011, NXV_GEN_REQ_008.
function byFileName(a, b) {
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
async function loadFiles(slot, files) {
    if (importing) {
        const busy = document.querySelector(`.drop[data-slot="${CARD_OF[importing] ?? importing}"] .kind`);
        state.errors[slot] = `un import est déjà en cours (${busy?.firstChild?.textContent.trim() ?? importing}) : `
            + "attendre sa fin, puis recommencer";
        if (slot !== importing) refusedDuring.add(slot);
        renderCards();   // sans recharger les données, que l'import en cours utilise
        return;
    }
    importing = slot;
    try {
        await importFiles(slot, files);
    } finally {
        importing = null;
        refusedDuring.forEach(s => delete state.errors[s]);
        if (refusedDuring.size) renderCards();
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
                const params = {sheet: extra.sheet ?? "", tome: extra.tome, mode: extra.mode};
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
                let picked = await chooseConflicts(file.name, analysis, params.mode);
                if (picked?.row) {
                    choices.row = picked.row;
                    analysis = await store.analyseRequirements(buffer, params, choices);
                    picked = await chooseConflicts(file.name, analysis, params.mode);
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
                // Un remplacement qui laisse des faits techniques sans exigence : les supprimer ou les garder.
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
                state.draft = toDraft(state.config);
                renderConfig();
                setLastLoad(slot, `${summary.mode === "complement" && !summary.created ? "complément" : "import"} ${summary.tome}`, summary.report ? `api/files/${summary.file_id}/rapport` : null, false, file.name);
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
            // Classeur de faits techniques : les faits saisis à la main qu'il ne contient pas, supprimés ou gardés.
            const manualFacts = slot === "ft" ? await confirmManualFacts(file.name, analysis.manual_absent) : "";
            if (manualFacts === null) {
                errors.push(`${file.name} — import annulé`);
                continue;
            }
            // Importé avec les décisions (et la plateforme des fiches) ; un message par fichier dit ce qui a été enregistré,
            // ignoré ou mérite une vérification.
            const result = await store.loadFile(slot, file, buffer, {
                releases: release,
                platform: fichesFile ? platformChoice : "", ...(decisions ? {decisions: JSON.stringify(decisions)} : {}),
                ...(manualFacts ? {manual_facts: manualFacts} : {})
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
function openReport(id) {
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

// ==================================================================================================================
// 17. FENÊTRE DES NOUVEAUX RÉFÉRENTIELS : plateformes et autres valeurs inconnues à ajouter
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
function openItemsDialog(kind, fileLabel, items) {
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
        renderConfig();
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

// ==================================================================================================================
// 18. SUPPRESSION D'UN FICHIER : et dépôt d'un fichier sur une boîte
// ==================================================================================================================
// Supprime un fichier après confirmation, en nommant les exigences qui partent avec lui.
// Fichiers supprimés ensemble (comme le fait le serveur) : un fichier d'exigences part avec les autres fichiers
// d'exigences de son tome, le premier import et ses compléments.
// Exigence : NXV_IMPORT_REQ_054.
function fileGroup(id) {
    const record = state.records.find(r => r.id === id);
    if (!record || record.slot !== "requirements" || !record.tome) return [id];
    return state.records.filter(r => r.slot === "requirements" && (r.tome ?? "").toLowerCase() === record.tome.toLowerCase())
        .map(r => r.id);
}

// Exigences : NXV_IMPORT_REQ_053, NXV_IMPORT_REQ_054.
async function deleteFile(id) {
    const record = state.records.find(r => r.id === id);
    const group = new Set(fileGroup(id));
    const others = state.records.filter(r => group.has(r.id) && r.id !== id);
    // Exigences importées de ces fichiers, par tome : elles sont supprimées avec eux.
    const linked = Object.entries(state.reqDb?.tomes ?? {})
        .map(([tome, t]) => [tome, t.requirements.filter(r => group.has(r.file_id)).length]).filter(([, n]) => n);
    const total = linked.reduce((sum, [, n]) => sum + n, 0);
    const with_ = others.length ? `\n\nLes autres fichiers du tome « ${record.tome} » (premier import et compléments) sont supprimés avec lui :\n` + others.map(r => `  • ${r.stored_name}`).join("\n") : "";
    const question = total ? `« ${record.stored_name} » est relié à la base des exigences :\n` + linked.map(([tome, n]) => `  • tome « ${tome} » : ${plural(n, "exigence")}`).join("\n") + with_ + `\n\nSupprimer ${others.length ? "ces fichiers" : "le fichier"} ET ${total > 1 ? `ces ${total} exigences` : "cette exigence"} de la base ?` : `Supprimer « ${record.stored_name} » ?${with_}` + (ownedData(group) ? `\n\nCe qui en vient est supprimé avec lui, même modifié à la main : ${ownedData(group)}. Ce qu'un autre fichier importé donne aussi est gardé.` : "");
    if (!confirm(question)) return;
    await store.remove(id);
    await refresh();
}

// Fichiers choisis dans la fenêtre de choix des fichiers du système, ouverte par le serveur : chacun devient un File
// qui garde son chemin (sourcePath), envoyé à l'import. [] si l'utilisateur annule.
// Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_071.
async function pickFiles(slot, multiple = MULTI_SLOTS.has(slot)) {
    const {files} = await store.chooseFiles(slot, multiple);
    return Promise.all(files.map(f => sourceFile(f.name, f.path)));
}

// Le fichier d'un chemin (choisi, ou d'origine d'un fichier importé), lu par le serveur, avec son chemin.
// Exigences : NXV_IMPORT_REQ_070, NXV_IMPORT_REQ_074.
async function sourceFile(name, path) {
    const file = new File([await store.sourceBytes(path)], name);
    file.sourcePath = path;
    return file;
}

// Un clic sur une boîte ouvre la fenêtre de choix des fichiers du système, sauf sur ses règles et sa liste de rapports.
// Le glisser-déposer n'est pas proposé : il ne donne pas le chemin du fichier.
// Exigences : NXV_IMPORT_REQ_001, NXV_IMPORT_REQ_071.
for (const card of document.querySelectorAll(".drop")) {
    const slot = card.dataset.slot;
    // L'icône de l'étape, sous le type de fichier, et la place de la liste de ses rapports.
    card.querySelector(".step").insertAdjacentHTML("beforeend", stepIcon(SLOT_STEP[slot]));
    card.querySelector(".name").insertAdjacentHTML("afterend", '<span class="reports"></span>');
    card.addEventListener("click", async e => {
        if (e.target.closest("[data-open], .reports")) return;
        try {
            const files = await pickFiles(slot);
            if (files.length) await loadFiles(slot, files);
        } catch (err) {
            showMessage(err.message || String(err));
        }
    });
}

$("#files-table").addEventListener("click", e => {
    if (e.target.dataset.delete) deleteFile(Number(e.target.dataset.delete)).catch(err => showMessage(err.message));
    if (e.target.dataset.report) openReport(e.target.dataset.report);
    // Exigence : NXV_IMPORT_REQ_075.
    if (e.target.dataset.reimport) {
        reimport(state.records.filter(r => r.id === Number(e.target.dataset.reimport)))
            .catch(err => showMessage(err.message));
    }
    if (e.target.dataset.missing) {
        settleMissing(e.target.dataset.missing, Number(e.target.dataset.id)).catch(err => showMessage(err.message));
    }
});

// ==================================================================================================================
// 19. PAGE CONFIGURATION : brouillon, onglets, enregistrement, dossier des fichiers
// ==================================================================================================================
// Onglet Configuration : modifie un brouillon, enregistré avec le bouton « Enregistrer ».
// Les listes du brouillon sont des tableaux ([nom] ou [code, libellé]) pour que les lignes gardent leur ordre pendant
// la modification.
// Variables à une seule valeur modifiées avec un champ [data-var], et leur type.
const SCALAR_VARS = {
    release: "str",
    slogan: "str",
    requirements_folder: "str",
    plan_folder: "str",
    stdhl_folder: "str",
    robot_folder: "str",
    robot_test_name_regex: "str",
    robot_test_cases_section: "str",
    robot_variables_section: "str",
    robot_documentation_keyword: "str",
    robot_requirements_tag: "str",
    robot_requirements_param: "str",
    fiches_folder: "str",
    justifs_folder: "str",
    faits_folder: "str",
    requirement_regex: "str",
    release_separator_regex: "str",
    code_separator_regex: "str",
    fiche_regex: "str",
    test_tag: "str",
    test_case_tag: "str",
    step_tag: "str",
    title_property: "str",
    requirement_property: "str",
    result_property: "str",
    server_port: "int",
    chart_max_parts: "int",
    chart_max_parts_platforms: "int",
    open_browser: "bool",
    system_platform: "str",
    stdhl2_test_regex: "str",
    stdhl2_requirements_label: "str",
    stdhl2_test_case_regex: "str",
    plan_validation_to_qualify: "str",
    plan_validation_qualified: "str",
    plan_validation_out_of_scope: "str",
    process_plan: "bool",
    process_stdhl: "bool",
    process_robot: "bool",
    use_moc: "bool",
    use_faits: "bool",
    use_justifs: "bool",
    skip_non_delegated_req: "bool",
    stdhl2_skip_gaps: "bool",
    stdhl_skip_unknown: "bool",
    stdhl_skip_other_platform: "bool",
    robot_skip_unknown: "bool",
    robot_skip_other_platform: "bool",
    robot_skip_gaps: "bool",
    color_set: "str",
    show_qualified: "bool",
    show_out_of_scope: "bool"
};

// Réglages des en-têtes de tableaux de la configuration : réglage -> { title, hint }. Les champs que NEXUS-V
// lit dans les colonnes, et leur libellé, viennent du serveur (fieldsOf) : ces colonnes sont obligatoires (texte
// modifiable, non retirable). Les autres comptent pour valider le tableau (« check ») ou non (« ignore »), et peuvent
// être ajoutées ou retirées.
// Champs lus dans les colonnes d'un réglage d'en-têtes, avec leur libellé (données par le serveur).
const fieldsOf = name => state.config?.header_fields?.[name] ?? {};
// Colonnes lues qui peuvent manquer dans le fichier importé (valeur « non » pour toutes ses exigences).
const OPTIONAL_HEADERS = ["is_key", "is_special"];
const HEADER_SETTINGS = {
    headers_requirements: {
        title: "Fichier d'Exigences (Excel, ligne 1)",
        hint: "Les colonnes sont repérées par leur en-tête, dans n'importe quel ordre.",
    }, headers_plan: {
        title: "Tableaux des Plans d'acceptation (Word)",
        hint: "Un tableau est reconnu par son en-tête, dans n'importe quel ordre. S'il lui manque une colonne attendue, le tableau est ignoré sans bloquer la lecture du plan.",
    }, headers_stdhl: {
        title: "Tableaux des STDHL (Word)", hint: "Un tableau est reconnu par son en-tête, dans n'importe quel ordre.",
    }, headers_justifs: {
        title: "Fichier de justificatifs (Excel, ligne 1)",
        hint: "La feuille lue est celle qui a toutes ces colonnes, dans n'importe quel ordre.",
    }, headers_faits: {
        title: "Fichier de faits techniques (Excel, ligne 1)",
        hint: "La feuille lue est celle qui a toutes ces colonnes, dans n'importe quel ordre.",
    },
};

// Réglages des couleurs : deux par jeu, les couleurs d'état et la palette.
const COLOR_VARS = ["state_colors_normal", "palette_normal", "state_colors_daltonian", "palette_daltonian"];

// Copie modifiable de la configuration.
// Couleur de chaque ligne du référentiel, dans leur ordre : {type: [couleur]}.
const draftColors = config => Object.fromEntries(["platforms", "tomes", "iadt", "mocs"].map(kind => {
    const values = config[kind] ?? [];
    return [kind, (Array.isArray(values) ? values : Object.keys(values)).map(n => config.colors?.[kind]?.[n] ?? "")];
}));

/** @returns {ConfigDraft} */
function toDraft(config) {
    // Chaque ligne d'un référentiel garde son nom enregistré, en dernier : changer le nom renomme la valeur.
    const rows = values => Object.entries(values ?? {}).map(([code, label]) => [code, label, code]);
    return {
        platforms: config.platforms.map(n => [n, n]),
        colors: draftColors(config),
        colorVars: structuredClone(Object.fromEntries(COLOR_VARS.map(name => [name, config[name]]))),
        tomes: (config.tomes ?? []).map(n => [n, n]),
        tomeDescriptions: (config.tomes ?? []).map(n => config.tome_descriptions?.[n] ?? ""),
        iadt: rows(config.iadt),
        platformLabels: (config.platforms ?? []).map(n => config.platform_labels?.[n] ?? ""),
        mocs: rows(config.mocs),
        vars: Object.fromEntries(Object.keys(SCALAR_VARS).map(name => [name, config[name]])),
        headers: Object.fromEntries(Object.keys(HEADER_SETTINGS).map(name => [name, Object.entries(config[name])])),
        rules: Object.entries(config.iadt_moc_rules ?? {}).map(([iadt, mocs]) => [iadt, [...mocs]])
    };
}

// Variables simples du brouillon, converties dans leur type.
function scalarsFromDraft(vars) {
    const result = {};
    for (const [name, type] of Object.entries(SCALAR_VARS)) {
        const value = vars[name];
        if (type === "int") {
            const n = Number(value);
            if (!Number.isInteger(n)) throw new Error(`${name} doit être un nombre entier`);
            result[name] = n;
        } else if (type === "bool") result[name] = !!value; else result[name] = String(value ?? "").trim();
    }
    try {
        new RegExp(result.requirement_regex);
    } catch (e) {
        throw new Error("expression régulière invalide : " + e.message);
    }
    return result;
}

// Noms d'une liste à une colonne du brouillon, sans blancs ni doublons.
function names(list, what) {
    const result = list.map(([n]) => n.trim()).filter(Boolean);
    const duplicate = result.find((n, i) => result.findIndex(m => fold(m) === fold(n)) !== i);
    if (duplicate) throw new Error(`${what} en double : ${duplicate}`);
    return result;
}

// Configuration à enregistrer, d'après le brouillon. Lève une erreur sur une valeur vide ou en double.
function fromDraft(draft) {
    const platforms = names(draft.platforms, "plateforme");
    const codes = (list, what) => {
        const result = {};
        for (const [code, label] of list) {
            const c = code.trim().toUpperCase();
            if (!c) continue;
            if (c in result) throw new Error(`code ${what} en double : ${c}`);
            result[c] = label.trim();
        }
        return result;
    };
    const headers = {};
    for (const [name, setting] of Object.entries(HEADER_SETTINGS)) {
        headers[name] = {};
        for (const [text, field] of draft.headers[name]) {
            const t = text.trim();
            if (!t) throw new Error(`en-tête vide : ${setting.title}${field in fieldsOf(name) ? ` — ${fieldsOf(name)[field]}` : ""}`);
            if (Object.keys(headers[name]).some(x => fold(x) === fold(t))) throw new Error(`en-tête en double : ${setting.title} — ${t}`);
            headers[name][t] = field;
        }
    }
    // Lignes dont le nom a changé : une seule mise à jour sur le serveur, au lieu d'un retrait et d'un ajout.
    const changed = (list, clean = s => s) => Object.fromEntries(list
        .map(row => [row.at(-1), clean(row[0].trim())]).filter(([saved, name]) => name && name !== saved));
    const upper = s => s.toUpperCase();
    const renames = {
        platforms: changed(draft.platforms.filter(r => r.length === 2)),
        tomes: changed(draft.tomes.filter(r => r.length === 2)),
        iadt: changed(draft.iadt.filter(r => r.length === 3), upper),
        mocs: changed(draft.mocs.filter(r => r.length === 3), upper)
    };
    const rules = {};
    for (const [iadt, mocs] of draft.rules) {
        if (!iadt) throw new Error("règle IADT / MOC : choisir l'IADT");
        if (iadt in rules) throw new Error(`règle IADT / MOC en double : ${iadt}`);
        if (!mocs.length) throw new Error(`règle de l'IADT ${iadt} : cocher au moins un MOC`);
        rules[iadt] = mocs;
    }
    // Couleur de chaque valeur du référentiel, par son nom (code en majuscules) une fois enregistrée.
    const colors = Object.fromEntries(["platforms", "tomes", "iadt", "mocs"].map(kind => [kind, Object.fromEntries(draft[kind].map((row, i) => [kind === "iadt" || kind === "mocs" ? row[0].trim().toUpperCase() : row[0].trim(), draft.colors[kind][i]]).filter(([name, color]) => name && color))]));
    // Description de chaque tome, par son nom une fois enregistrée.
    const tome_descriptions = Object.fromEntries(draft.tomes.map((row, i) => [row[0].trim(), draft.tomeDescriptions[i] ?? ""])
        .filter(([name]) => name));
    // Libellés des plateformes, par nom (le nouveau nom d'une plateforme renommée : le serveur renomme d'abord).
    const platform_labels = Object.fromEntries(draft.platforms.map((row, i) => [row[0].trim(), draft.platformLabels[i] ?? ""])
        .filter(([name]) => name));
    return {
        platforms,
        colors,
        tome_descriptions,
        platform_labels,
        tomes: names(draft.tomes, "tome"),
        renames,
        iadt: codes(draft.iadt, "IADT"),
        mocs: codes(draft.mocs, "MOC"),
        iadt_moc_rules: rules,
        ...draft.colorVars, ...scalarsFromDraft(draft.vars), ...headers
    };
}

// Dessine les listes et les champs de la page Configuration d'après le brouillon.
// Étapes du processus : [réglage qui la retient (null : toujours là), nom, code de l'étape (son icône)] ; en dernier, la
// boîte collée dessous, qui n'est pas une étape (faits techniques, justificatifs), sous la même forme.
const PROCESS_STEPS = [[null, "Exigences", "EX", ["use_faits", "Faits techniques", "FT"]], ["process_plan", "Plan d'acceptation", "PL"],
    ["process_stdhl", "STDHL", "ST"], ["process_robot", "Robot", "RB"], [null, "Résultats", "FE", ["use_justifs", "Justificatifs", "JU"]]];

// Exigences : NXV_PROCESS_REQ_002, NXV_PROCESS_REQ_007, NXV_PROCESS_REQ_008, NXV_GEN_REQ_009.
function renderProcess() {
    const d = /** @type {ConfigDraft} */ (state.draft);
    const lock = '<svg class="lock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
    // Boîte obligatoire (Exigences, Résultats) : cadenas ; boîte au choix : interrupteur.
    const box = ([key, name, code], [yes, no, verb]) => {
        const on = !key || !!d.vars[key];
        const text = (small) => `<span class="step-text"><b>${escapeHtml(name)}</b><small>${small}</small></span>${stepIcon(code)}`;
        if (!key) return `<div class="step-box on fixed" title="Étape obligatoire : toujours dans le processus">${text(`${lock}obligatoire`)}</div>`;
        const label = on ? yes : no;
        const title = `${label[0].toUpperCase()}${label.slice(1)} : cliquer pour ${on ? "ne plus" : ""} ${verb}`.replace("  ", " ");
        return `<button type="button" class="step-box ${on ? "on" : ""}" data-process="${key}" title="${escapeHtml(title)}"
           aria-pressed="${on}">${text(`<span class="switch"></span>${label}`)}</button>`;
    };
    $("#cfg-process").innerHTML = PROCESS_STEPS.map(step => `<div class="step-pair">${box(step, ["retenu", "non retenu", "le retenir"])}${
        step[3] ? box(step[3], ["utilisés", "non utilisés", "les utiliser"]) : ""}</div>`).join('<span class="arrow" aria-hidden="true">→</span>');
}

$("#cfg-process").addEventListener("click", e => {
    const box = e.target.closest("[data-process]");
    if (!box || box.disabled) return;
    state.draft.vars[box.dataset.process] = !state.draft.vars[box.dataset.process];
    renderProcess();
    setConfigStatus("Modifications non enregistrées.");
});

// Les deux jeux de couleurs de l'onglet Général : l'interrupteur du jeu pour daltoniens, puis les couleurs d'état et la palette de chacun.
// Exigences : NXV_CONF_REQ_021, NXV_CONF_REQ_022.
function renderColors() {
    const d = /** @type {ConfigDraft} */ (state.draft);
    const {sets, states} = state.config.color_choices;
    $("#cfg-daltonian").checked = d.vars.color_set === "daltonian";
    const picker = (key, value, title) => `<input type="color" data-set-color="${key}" value="${escapeHtml(value)}" title="${escapeHtml(title)}" aria-label="${escapeHtml(title)}">`;
    $("#cfg-colors").innerHTML = Object.entries(sets).map(([name, label]) => `<div class="color-set ${d.vars.color_set === name ? "used" : ""}" data-color-set="${name}">
      <h4>${escapeHtml(label)}<button type="button" class="small" data-color-reset="${name}" title="Remettre les couleurs d'état et la palette de ce jeu à leurs valeurs par défaut">Valeurs par défaut</button></h4>
      <h5>États</h5>
      <div class="color-states">${Object.entries(states).map(([key, text]) => `<label>${picker(`state_colors_${name}:${key}`, d.colorVars[`state_colors_${name}`][key], text)}${escapeHtml(text)}</label>`).join("")}</div>
      <h5>Palette des tomes, plateformes, IADT et MOC</h5>
      <div class="color-palette">${d.colorVars[`palette_${name}`].map((c, i) => picker(`palette_${name}:${i}`, c, `Couleur ${i + 1}`)).join("")}</div>
      ${name === "daltonian" ? '<div class="color-close" id="cfg-color-close" role="status" hidden></div>' : ""}</div>`).join("");
    void showCloseColors();
}

// Signale les couleurs d'état trop proches du jeu pour daltoniens, sans empêcher l'enregistrement. L'écart est calculé
// par le serveur.
// Exigence : NXV_CONF_REQ_022.
let closeTicket = 0;   // seule la dernière demande compte
async function showCloseColors() {
    const ticket = ++closeTicket;
    /** @type {Array<{first: string, second: string, gap: number, view: string}>} */
    let close;
    try {
        close = await store.closeColors(state.draft.colorVars.state_colors_daltonian);
    } catch {
        return;   // serveur arrêté : le message de la page le dit déjà
    }
    const box = $("#cfg-color-close");
    if (ticket !== closeTicket || !box) return;
    box.hidden = !close.length;
    box.innerHTML = close.length ? `Couleurs trop proches pour être distinguées à coup sûr (écart inférieur à ${state.config.color_choices.minimum_gap}) :
      <ul>${close.map(c => `<li>${escapeHtml(c.first)} et ${escapeHtml(c.second)} : écart ${String(c.gap).replace(".", ",")} (${escapeHtml(c.view)})</li>`).join("")}</ul>` : "";
}

// L'interrupteur choisit le jeu utilisé : il est encadré, et les couleurs des listes le suivent.
$("#cfg-daltonian").addEventListener("change", e => {
    state.draft.vars.color_set = e.target.checked ? "daltonian" : "normal";
    renderConfig();
    setConfigStatus("Modifications non enregistrées.");
});
$("#cfg-colors").addEventListener("input", e => {
    const [name, key] = (e.target.dataset.setColor ?? "").split(":");
    if (!key) return;
    state.draft.colorVars[name][key] = e.target.value;
    if (name === "state_colors_daltonian") void showCloseColors();
    setConfigStatus("Modifications non enregistrées.");
});
$("#cfg-colors").addEventListener("change", e => {
    if (e.target.dataset.setColor?.startsWith("palette_")) renderConfig();   // les couleurs des listes suivent
});
$("#cfg-colors").addEventListener("click", e => {
    const name = e.target.dataset.colorReset;
    if (!name) return;
    const {default_states, default_palettes} = state.config.color_choices;
    state.draft.colorVars[`state_colors_${name}`] = {...default_states[name]};
    state.draft.colorVars[`palette_${name}`] = [...default_palettes[name]];
    renderConfig();
    setConfigStatus("Modifications non enregistrées.");
});

// Première couleur libre de la palette du jeu normal, pour une valeur ajoutée à un référentiel ; toutes prises, la palette
// recommence à la première (comme couleurs.first_free sur le serveur).
// Exigences : NXV_CONF_REQ_009, NXV_CONF_REQ_023.
function firstFreeColor(taken) {
    const palette = state.draft.colorVars.palette_normal;
    const used = palette.map(c => taken.filter(t => t.toLowerCase() === c.toLowerCase()).length);
    return palette[used.indexOf(Math.min(...used))];
}

// Sélecteur de couleur d'une ligne de référentiel : sa couleur dans le jeu normal ; dans le jeu pour daltoniens, la couleur
// de son rang, qui ne se change que dans la palette.
// Exigences : NXV_CONF_REQ_009, NXV_CONF_REQ_023.
function colorPicker(kind, i) {
    const d = state.draft, palette = d.colorVars.palette_daltonian;
    return d.vars.color_set === "daltonian"
        ? `<input type="color" value="${escapeHtml(palette[i % palette.length])}" disabled title="Couleur de son rang dans la palette du jeu pour daltoniens (onglet Général)" aria-label="Couleur">`
        : `<input type="color" data-color="${kind}:${i}" value="${escapeHtml(d.colors[kind][i] || firstFreeColor(d.colors[kind].filter(Boolean)))}" title="Couleur dans les camemberts" aria-label="Couleur">`;
}

// Exigences : NXV_CONF_REQ_001, NXV_CONF_REQ_002.
function renderConfig() {
    const d = /** @type {ConfigDraft} */ (state.draft);
    renderProcess();
    renderColors();
    applyMoc();
    const remove = (list, i) => `<button class="small" data-remove="${list}:${i}" title="Supprimer">✕</button>`;
    // Règles IADT / MOC : l'IADT choisi dans la liste des codes IADT, les MOC attendus cochés parmi les codes MOC.
    const iadtCodes = d.iadt.map(r => r[0].trim().toUpperCase()).filter(Boolean);
    const mocCodes = d.mocs.map(r => r[0].trim().toUpperCase()).filter(Boolean);
    $("#cfg-rules").innerHTML = d.rules.map(([iadt, mocs], i) => `<div class="cfg-row rule">
      <select data-rule-iadt="${i}" aria-label="IADT">${[...new Set(["", ...iadtCodes, iadt])].map(c => `<option value="${escapeHtml(c)}" ${c === iadt ? "selected" : ""}>${c ? escapeHtml(c) : "IADT…"}</option>`).join("")}</select>
      <div class="rule-mocs"><span class="hint">MOC attendu :</span>${[...new Set([...mocCodes, ...mocs])].map(m => `<label class="check"><input type="checkbox" data-rule-moc="${i}:${escapeHtml(m)}" ${mocs.includes(m) ? "checked" : ""}> ${escapeHtml(m)}</label>`).join("")}</div>
      <button class="small" data-rule-remove="${i}" title="Supprimer la règle">✕</button></div>`).join("") || `<p class="hint">Aucune règle : les lignes des plans ne sont pas contrôlées.</p>`;
    /** @type {string[]} */
    const platformRows = d.platforms.map(([name], i) => `<div class="cfg-row platform-row"><input type="text" data-edit="platforms:${i}:0" value="${escapeHtml(name)}" placeholder="Nom de la plateforme">
       <input type="text" data-platform-label="${i}" value="${escapeHtml(d.platformLabels[i] ?? "")}" placeholder="Libellé">
       ${colorPicker("platforms", i)}${remove("platforms", i)}</div>`);
    $("#cfg-platforms").innerHTML = platformRows.join("");
    /** @type {string[]} */
    const tomeRows = d.tomes.map(([name], i) => `<div class="cfg-row tome-row"><input type="text" data-edit="tomes:${i}:0" value="${escapeHtml(name)}" placeholder="Nom du tome">
       <input type="text" data-tome-description="${i}" value="${escapeHtml(d.tomeDescriptions[i] ?? "")}" placeholder="Description : contenu du tome">
       ${colorPicker("tomes", i)}${remove("tomes", i)}</div>`);
    $("#cfg-tomes").innerHTML = tomeRows.join("");
    $("#cfg-iadt").innerHTML = d.iadt.map(([code, label], i) => `<div class="cfg-row two colored"><input type="text" data-edit="iadt:${i}:0" value="${escapeHtml(code)}" placeholder="Code">
       <input type="text" data-edit="iadt:${i}:1" value="${escapeHtml(label)}" placeholder="Libellé">
       ${colorPicker("iadt", i)}${remove("iadt", i)}</div>`).join("");
    $("#cfg-mocs").innerHTML = d.mocs.map(([code, description], i) => `<div class="cfg-row two colored"><input type="text" data-edit="mocs:${i}:0" value="${escapeHtml(code)}" placeholder="Code">
       <textarea rows="1" data-edit="mocs:${i}:1" placeholder="Description">${escapeHtml(description)}</textarea>
       ${colorPicker("mocs", i)}${remove("mocs", i)}</div>`).join("");
    lockRelease();
    // Chaque type de fichier montre ses propres en-têtes de tableaux, dans son onglet.
    for (const [name, setting] of Object.entries(HEADER_SETTINGS)) document.querySelector(`[data-headers="${name}"]`).innerHTML = `
    <p class="hint">${escapeHtml(setting.title)} : ${escapeHtml(setting.hint)}</p>
    <div class="cfg-list">${d.headers[name].map(([text, field], i) => `
      <div class="cfg-row two${field === "moc" ? " moc-col" : ""}">
        <input type="text" data-header="${name}:${i}" value="${escapeHtml(text)}" placeholder="Texte de l'en-tête">
        ${field in fieldsOf(name) ? `<span class="hint">colonne lue : ${escapeHtml(fieldsOf(name)[field])} (${OPTIONAL_HEADERS.includes(field) ? "facultative" : "obligatoire"})</span>` : `<label class="check"><input type="checkbox" data-header-check="${name}:${i}" ${field !== "ignore" ? "checked" : ""}>
               prise en compte pour valider le tableau</label>
             <button class="small" data-header-remove="${name}:${i}" title="Retirer cette colonne">✕</button>`}
      </div>`).join("")}</div>
    <button class="small" data-header-add="${name}">Ajouter une colonne</button>`;
    // La plateforme de niveau système : non définie, ou l'une des plateformes auxquelles les exigences importées sont
    // déléguées.
    $("#cfg-system-platform").innerHTML = `<option value="">— non définie —</option>` + sortedNames(state.config.system_platforms ?? [])
        .map(name => `<option value="${escapeHtml(name)}">${escapeHtml(name)}</option>`).join("");
    for (const field of document.querySelectorAll("[data-var]")) {
        const value = d.vars[field.dataset.var];
        if (field.type === "checkbox") field.checked = !!value; else field.value = value ?? "";
    }
}

// Montre l'état de la configuration à côté de ses boutons.
function setConfigStatus(text, kind = "") {
    const $cfgStatus = $("#cfg-status");
    $cfgStatus.textContent = text;
    $cfgStatus.className = `cfg-status ${kind}`;
}

$("[data-panel=config]").addEventListener("input", e => {
    const target = e.target;
    if (target.dataset.ruleIadt) {
        state.draft.rules[Number(target.dataset.ruleIadt)][0] = target.value;
    } else if (target.dataset.ruleMoc) {
        const [i, moc] = [target.dataset.ruleMoc.slice(0, target.dataset.ruleMoc.indexOf(":")), target.dataset.ruleMoc.slice(target.dataset.ruleMoc.indexOf(":") + 1)];
        const mocs = state.draft.rules[Number(i)][1];
        if (target.checked && !mocs.includes(moc)) mocs.push(moc);
        if (!target.checked) mocs.splice(mocs.indexOf(moc), 1);
    } else if (target.dataset.platformLabel) {
        state.draft.platformLabels[Number(target.dataset.platformLabel)] = target.value;
    } else if (target.dataset.tomeDescription) {
        state.draft.tomeDescriptions[Number(target.dataset.tomeDescription)] = target.value;
    } else if (target.dataset.color) {
        const [kind, i] = target.dataset.color.split(":");
        state.draft.colors[kind][Number(i)] = target.value;
    } else if (target.dataset.edit) {
        const [list, i, k] = target.dataset.edit.split(":");
        state.draft[list][Number(i)][Number(k)] = target.value;
    } else if (target.dataset.var) {
        state.draft.vars[target.dataset.var] = target.type === "checkbox" ? target.checked : target.value;
    } else if (target.dataset.header) {
        const [name, i] = target.dataset.header.split(":");
        state.draft.headers[name][Number(i)][0] = target.value;
    } else if (target.dataset.headerCheck) {
        const [name, i] = target.dataset.headerCheck.split(":");
        state.draft.headers[name][Number(i)][1] = target.checked ? "check" : "ignore";
    } else return;
    setConfigStatus("Modifications non enregistrées.");
});
$("[data-panel=config]").addEventListener("click", e => {
    const {add, remove, headerAdd, headerRemove, ruleRemove} = e.target.dataset;
    if (e.target.matches("[data-rule-add]")) state.draft.rules.push(["", []]); else if (ruleRemove) state.draft.rules.splice(Number(ruleRemove), 1); else if (headerAdd) state.draft.headers[headerAdd].push(["", "check"]);   // colonne vérifiée pour valider le tableau
    else if (headerRemove) {
        const [name, i] = headerRemove.split(":");
        state.draft.headers[name].splice(Number(i), 1);
    } else if (add) {
        state.draft[add].push(add === "platforms" || add === "tomes" ? [""] : ["", ""]);
        if (add === "tomes") state.draft.tomeDescriptions.push("");
        if (add === "platforms") state.draft.platformLabels.push("");
        const list = state.draft.colors[add];
        list.push(firstFreeColor(list.filter(Boolean)));
    } else if (remove) {
        const [list, i] = remove.split(":");
        state.draft[list].splice(Number(i), 1);
        state.draft.colors[list].splice(Number(i), 1);   // la couleur suit sa ligne
        if (list === "tomes") state.draft.tomeDescriptions.splice(Number(i), 1);   // et la description
        if (list === "platforms") state.draft.platformLabels.splice(Number(i), 1);   // et le libellé
    } else return;
    renderConfig();
    setConfigStatus("Modifications non enregistrées.");
});
// Exigence : NXV_CONF_REQ_004.
$("#cfg-save").addEventListener("click", async () => {
    try {
        state.config = await store.saveConfig(fromDraft(state.draft));
        state.draft = toDraft(state.config);
        renderConfig();
        setConfigStatus("Configuration enregistrée.", "ok");
        $("#slogan").textContent = state.config.slogan;
        $("#state-colors").href = `couleurs.css?${Date.now()}`;   // relue : le jeu ou ses couleurs ont pu changer
        renderReleasePicker();   // la release de la base, dans l'en-tête
        await refresh();   // les lignes de plan sont revérifiées par le serveur par rapport à la nouvelle configuration
    } catch (e) {
        setConfigStatus("Non enregistrée : " + (e.message || e), "ko");
    }
});
$("#cfg-cancel").addEventListener("click", () => {
    state.draft = toDraft(state.config);
    renderConfig();
    setConfigStatus("");
});

// Un onglet par sujet de configuration, le dernier ouvert étant mémorisé.
const CONFIG_TAB_KEY = "nexus-v-config-tab";

// Montre un onglet de la page Configuration et le mémorise.
// Exigence : NXV_CONF_REQ_003.
function showConfigTab(name) {
    if (!document.querySelector(`[data-config-pane="${name}"]`)) name = "general";
    for (const tab of document.querySelectorAll("[data-config-tab]")) {
        tab.classList.toggle("active", tab.dataset.configTab === name);
        tab.setAttribute("aria-selected", String(tab.dataset.configTab === name));
    }
    for (const pane of document.querySelectorAll("[data-config-pane]")) pane.hidden = pane.dataset.configPane !== name;
    try {
        localStorage.setItem(CONFIG_TAB_KEY, name);
    } catch { /* stockage indisponible */
    }
}

// Dossier des fichiers : montré partout où il est cité, changé depuis l'onglet « Stockage ».
// La version du programme est montrée en tête de la page Configuration.
// Exigences : NXV_CONF_REQ_013, NXV_CONF_REQ_016, NXV_LIVR_REQ_005.
function renderStorage(info) {
    $("#files-dir").textContent = info.files_dir;
    $("#database-path").textContent = info.database;
    $("#config-path").textContent = info.config;
    $("#program-version").textContent = info.program_version ?? "—";
    const sqlPath = $("#sql-path");   // le chemin de la base, s'il est cité dans la page
    if (sqlPath) sqlPath.textContent = info.sql ?? "nexus-v.db";
    $("#storage-path").value = info.files_dir;
}

// Montre l'état d'un changement de dossier des fichiers.
function setStorageStatus(text, kind = "") {
    const $storageStatus = $("#storage-status");
    $storageStatus.textContent = text;
    $storageStatus.className = `cfg-status ${kind}`;
}

$("#storage-browse").addEventListener("click", async () => {
    setStorageStatus("Choisir le dossier dans la fenêtre Windows qui vient de s'ouvrir…");
    try {
        const {path} = await request("api/storage/choose", {method: "POST"}).then(r => r.json());
        if (path) $("#storage-path").value = path;
        setStorageStatus(path ? "" : "Aucun dossier choisi.");
    } catch (e) {
        setStorageStatus(e.message || String(e), "ko");
    }
});

const $storageCopy = $("#storage-copy");
// Exigence : NXV_CONF_REQ_017.
$("#storage-apply").addEventListener("click", async () => {
    try {
        const info = await request("api/storage", jsonOptions("POST", {
            path: $("#storage-path").value, copy: $storageCopy.checked
        }))
            .then(r => r.json());
        renderStorage(info);
        // Tout vient maintenant du nouveau dossier : les fichiers, leur liste et la configuration.
        state.errors = {};
        state.config = await store.getConfig();
        state.draft = toDraft(state.config);
        renderConfig();
        applyConfigDefaults();
        await refresh();
        $storageCopy.checked = false;
        setStorageStatus("Dossier de stockage changé.", "ok");
    } catch (e) {
        setStorageStatus("Non changé : " + (e.message || e), "ko");
    }
});

for (const tab of document.querySelectorAll("[data-config-tab]")) {
    tab.addEventListener("click", () => showConfigTab(tab.dataset.configTab));
}
showConfigTab((() => {
    try {
        return localStorage.getItem(CONFIG_TAB_KEY);
    } catch {
        return null;
    }
})());

// ==================================================================================================================
// 20. NAVIGATION ENTRE LES PAGES : menu de gauche, recherche, exports
// ==================================================================================================================
for (const item of document.querySelectorAll(".nav-item")) {
    item.addEventListener("click", () => {
        for (const other of document.querySelectorAll(".nav-item")) {
            other.classList.toggle("active", other === item);
            if (other === item) other.setAttribute("aria-current", "page"); else other.removeAttribute("aria-current");
        }
        document.querySelectorAll("[data-panel]").forEach(p => {
            p.hidden = p.dataset.panel !== item.dataset.tab;
        });
        if (item.dataset.tab === "tables") {
            void renderTables();
            void loadBackups();
        }
        if (item.dataset.tab === "journal") void loadJournal();
        if (item.dataset.tab === "evolution") void loadReleves();
    });
}
$("#search").addEventListener("input", () => state.result && showResults());
$("#lost-filter").addEventListener("change", e => {
    state.lostStage = e.target.value;
    if (state.result) showResults();
});
$("#export").addEventListener("click", exportReport);
$("#save-releve").addEventListener("click", saveReleve);
// Le serveur écrit le classeur des exigences, une feuille par plateforme ; le navigateur l'enregistre.
// Export Excel par plateforme : toutes les exigences, ou celles du filtre de la page (envoyées au serveur, le fichier
// reçu est enregistré sous le nom qu'il donne).
$("#req-export").addEventListener("click", async () => {
    if (!reqExport) return location.assign("api/requirements/export");
    const $status = $("#req-status");
    try {
        const response = await request("api/requirements/export", jsonOptions("POST", {requirements: reqExport}));
        const name = /filename="([^"]+)"/.exec(response.headers.get("Content-Disposition") ?? "")?.[1] ?? "NEXUS-V_exigences.xlsx";
        const link = Object.assign(document.createElement("a"), {href: URL.createObjectURL(await response.blob()), download: name});
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 10000);
        $status.textContent = "";
    } catch (e) {
        $status.textContent = (e.message || String(e));
    }
});
const $storeWarning = $("#store-warning");
$("#backup-sql").addEventListener("click", () => location.assign("api/backup"));

// ----------------------------------------------------------------------------------------------------------------
// Sauvegardes de la base ouverte (page Tables) : en créer une, avec ou sans les fichiers importés ; en remettre une, la
// plus récente par défaut, après confirmation, l'état actuel étant d'abord sauvegardé ; au-delà des cinq dernières,
// proposer de supprimer les plus anciennes, case cochée, sans rien supprimer avant la confirmation.
// Exigences : NXV_BASE_REQ_006, NXV_BASE_REQ_007, NXV_INSTALL_REQ_027.
// ----------------------------------------------------------------------------------------------------------------
/** Réponse de api/backups : {folder, backups: [{name, date, version, size, files}], old: [noms], keep}. */
let backupsInfo = null;
// Taille d'une sauvegarde : en Ko sous 1 Mo, sinon en Mo.
const sizeText = n => n < 1048576 ? `${Math.max(1, Math.round(n / 1024))} Ko` : `${(n / 1048576).toLocaleString("fr-FR", {maximumFractionDigits: 1})} Mo`;
const backupLabel = b => `${frDateTime(b.date)} — base ${b.version}, ${b.files ? "avec" : "sans"} les fichiers importés (${sizeText(b.size)})`;

function backupMessage(text, ok = false) {
    const $message = $("#backup-message");
    $message.className = ok ? "base-message" : "base-message msg";
    $message.textContent = text;
}

async function loadBackups() {
    try {
        backupsInfo = await request("api/backups").then(r => r.json());
        renderBackups();
    } catch (e) {
        backupMessage(e.message);
    }
}

function renderBackups() {
    const info = backupsInfo;
    $("#backup-folder").textContent = info.folder;
    $("#backup-summary").textContent = info.backups.length ? `(${plural(info.backups.length, "sauvegarde")}, la plus récente le ${frDateTime(info.backups[0].date)})` : "(aucune)";
    $("#backup-choice").innerHTML = info.backups.map((b, i) => `<option value="${escapeHtml(b.name)}" ${i === 0 ? "selected" : ""}>${escapeHtml(backupLabel(b))}</option>`).join("") || `<option value="">Aucune sauvegarde</option>`;
    $("#backup-restore").disabled = !info.backups.length;
    $("#backup-confirm").hidden = true;
    const $prune = $("#backup-prune");
    $prune.hidden = !info.old.length;
    $prune.innerHTML = info.old.length ? `<label class="check"><input type="checkbox" id="backup-prune-check" checked>
        Supprimer ${info.old.length > 1 ? `les ${info.old.length} sauvegardes plus anciennes` : "la sauvegarde plus ancienne"} que les ${info.keep} dernières :
        ${escapeHtml(info.old.join(", "))}</label> <button class="small" id="backup-prune-confirm">Confirmer</button>` : "";
}

$("#backup-create").addEventListener("click", async event => {
    const button = event.currentTarget;
    button.disabled = true;
    try {
        backupsInfo = await request("api/backups", jsonOptions("POST", {files: $("#backup-files").checked})).then(r => r.json());
        renderBackups();
        backupMessage(`Sauvegarde créée : ${backupsInfo.created}.`, true);
    } catch (e) {
        backupMessage(e.message);
    } finally {
        button.disabled = false;
    }
});

$("#backup-prune").addEventListener("click", async event => {
    if (event.target.id !== "backup-prune-confirm") {
        return;
    }
    if (!$("#backup-prune-check").checked) {   // case décochée : les sauvegardes sont gardées
        $("#backup-prune").hidden = true;
        backupMessage("Les sauvegardes plus anciennes sont gardées.", true);
        return;
    }
    try {
        backupsInfo = await request("api/backups/prune", jsonOptions("POST", {names: backupsInfo.old})).then(r => r.json());
        renderBackups();
        backupMessage(`${plural(backupsInfo.removed.length, "sauvegarde supprimée", "sauvegardes supprimées")}.`, true);
    } catch (e) {
        backupMessage(e.message);
    }
});

$("#backup-restore").addEventListener("click", () => {
    const chosen = backupsInfo?.backups.find(b => b.name === $("#backup-choice").value);
    if (!chosen) {
        return;
    }
    const older = shownBase && chosen.version !== shownBase.program;
    const $confirm = $("#backup-confirm");
    $confirm.innerHTML = `<p><strong>Remettre la sauvegarde du ${escapeHtml(frDateTime(chosen.date))} ?</strong>
        L'état actuel de la base, fichiers importés compris, sera d'abord sauvegardé.
        ${chosen.files ? "Les fichiers importés de la sauvegarde remplaceront les fichiers actuels."
            : "Cette sauvegarde ne contient pas les fichiers importés : les fichiers actuels seront gardés, et peuvent ne pas correspondre à la base remise."}
        ${older ? `Sa base est en version ${escapeHtml(chosen.version)} : elle devra être migrée pour être rouverte.` : ""}</p>
        <div class="toolbar"><button class="small primary" id="backup-restore-confirm">Remettre</button>
        <button class="small" id="backup-restore-cancel">Annuler</button></div>`;
    $confirm.hidden = false;
    $("#backup-restore-cancel").addEventListener("click", () => { $confirm.hidden = true; });
    $("#backup-restore-confirm").addEventListener("click", async event => {
        event.currentTarget.disabled = true;
        try {
            const done = await request("api/backups/restore", jsonOptions("POST", {name: chosen.name})).then(r => r.json());
            baseChannel?.postMessage("changée");   // les autres onglets se rechargent sur la base remise
            $confirm.innerHTML = `<p>Sauvegarde du ${escapeHtml(frDateTime(chosen.date))} remise. L'état d'avant est
                sauvegardé dans <code>${escapeHtml(done.before)}</code>.
                ${done.files ? "Les fichiers importés ont été remis." : "Elle ne contenait pas les fichiers importés : les fichiers actuels ont été gardés."}
                ${done.base.state.action === "migrate" ? "Sa base doit être migrée pour être rouverte." : ""}</p>
                <button class="small primary" id="backup-reload">Recharger la page</button>`;
            $("#backup-reload").addEventListener("click", () => location.reload());
        } catch (e) {
            $confirm.hidden = true;
            backupMessage(e.message);
        }
    });
});

// ==================================================================================================================
// 21. PAGE ÉVOLUTION : relevés, tuiles, courbes, barres des résultats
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
const frDate = d => d.split("-").reverse().join("/");
// Date et heure du journal (AAAA-MM-JJ HH:MM:SS) telles qu'affichées : JJ/MM/AAAA HH:MM.
// Exigence : NXV_GEN_REQ_017.
const frDateTime = d => `${frDate(d.slice(0, 10))} ${d.slice(11, 16)}`;
const pctOf = (n, d) => d ? 100 * n / d : null;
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
async function saveReleve() {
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

async function loadReleves() {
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
// Exigences : NXV_EVOL_REQ_003, NXV_EVOL_REQ_005.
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

    // Les relevés, le plus récent d'abord.
    const cell = v => `<td class="num">${v}</td>`;
    $("#evolution-table").innerHTML = `<thead><tr><th>Date</th><th>Heure</th><th>Release</th><th>Plateforme</th>
      <th class="num">Exigences</th><th class="num">À qualifier</th>${withStdhl ? `<th class="num">Couverture STDHL</th>` : ""}
      ${withRobot ? `<th class="num">Couverture Robot</th>` : ""}<th class="num">PASSED</th>${robotKept ? `<th class="num">Fiches Robot (tests)</th><th class="num">Test cases</th>` : ""}<th></th></tr></thead>
    <tbody>${[...releves].reverse().map(r => {
        const t = releveTotals(r), s = pctOf(t.stdhl, t.expected), b = pctOf(t.robot, t.expected);
        return `<tr><td>${frDate(r.date)}</td><td>${escapeHtml(r.time)}</td><td>${escapeHtml(r.release)}</td><td>${escapeHtml(r.platform)}</td>
        ${cell(t.requirements)}${cell(t.expected)}${withStdhl ? cell(r.stdhl && s != null ? pctText(s) : "—") : ""}
        ${withRobot ? cell(r.robot && b != null ? pctText(b) : "—") : ""}${cell((v => v ? pctText(100 * v.passed / v.total) : "—")(releveResults(r, null)))}${robotKept ? cell(r.tests) + cell(r.test_cases) : ""}
        <td><button class="small danger" data-releve-delete="${r.id}" data-date="${escapeHtml(r.date)}">Supprimer</button></td></tr>`;
    }).join("")}</tbody>`;
}

// Choix d'affichage réglés dans une page (Exigences, Évolution) : enregistrés aussitôt dans config.json. La page
// Configuration ne les montre pas et ne les envoie pas : son enregistrement ne les écrase pas.
// Les choix sont appliqués aussitôt (un second clic rapide part du premier), puis enregistrés l'un après l'autre ;
// seule la réponse du dernier enregistrement remplace la configuration.
// `$status` : l'élément de la page où un échec est signalé.
let pageSaves = Promise.resolve(), pageSeq = 0;

// Exigences : NXV_EXIG_REQ_005, NXV_EVOL_REQ_006.
function savePageSettings(values, $status) {
    state.config = {...state.config, ...values};
    const seq = ++pageSeq;
    pageSaves = pageSaves.then(async () => {
        try {
            const saved = await store.saveConfig(values);
            if (seq !== pageSeq) return;
            state.config = saved;
            $status.textContent = "";
        } catch (e) {
            $status.className = "cfg-status ko";
            $status.textContent = "Choix non enregistré : " + (e.message || e);
        }
    });
    return pageSaves;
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

// Journal des actions : lu sur le serveur à l'ouverture de la page (et par Actualiser), puis filtré ici.
/** @type {JournalEntry[]} */
let journalEntries = [];

// ==================================================================================================================
// 22. PAGE JOURNAL : entrées filtrées
// ==================================================================================================================
async function loadJournal() {
    try {
        /** @type {JournalAnswer} */
        const data = await store.getJournal();
        journalEntries = data.entries;
        $("#journal-path").textContent = data.files.join(" ; ");
        const names = [...new Set(journalEntries.map(x => x.journal))].sort(byName);
        const name = $("#journal-name").value;
        $("#journal-name").innerHTML = `<option value="">Tous les journaux</option>` + names.map(n => `<option ${n === name ? "selected" : ""}>${escapeHtml(n)}</option>`).join("");
        const categories = [...new Set(journalEntries.map(x => x.category))].sort(byName);
        const chosen = $("#journal-category").value;
        $("#journal-category").innerHTML = `<option value="">Toutes les catégories</option>` + categories.map(c => `<option ${c === chosen ? "selected" : ""}>${escapeHtml(c)}</option>`).join("");
        renderJournal(data.truncated);
    } catch (e) {
        $("#journal-table").innerHTML = `<tbody><tr><td class="cfg-status ko">Journal indisponible : ${escapeHtml(e.message || String(e))}</td></tr></tbody>`;
    }
}

// Exigences : NXV_GEN_REQ_017, NXV_JOURNAL_REQ_003.
function renderJournal(truncated = false) {
    const words = fold($("#journal-search").value).split(" ").filter(Boolean);
    const name = $("#journal-name").value, category = $("#journal-category").value, level = $("#journal-level").value;
    const shown = journalEntries.filter(x => (!name || x.journal === name) && (!category || x.category === category) && (!level || x.level === level) && words.every(w => fold(`${x.journal} ${frDateTime(x.date)} ${x.category} ${x.message}`).includes(w)));
    $("#journal-count").textContent = `${plural(shown.length, "entrée")}${shown.length < journalEntries.length ? ` sur ${journalEntries.length}` : ""}${truncated ? " (les plus récentes)" : ""}`;
    $("#journal-table").innerHTML = shown.length ? `<thead><tr><th>Journal</th><th>Date</th><th>Niveau</th><th>Catégorie</th><th>Action</th></tr></thead><tbody>${shown.map(x => `<tr><td class="cat">${escapeHtml(x.journal)}</td><td class="when">${escapeHtml(frDateTime(x.date))}</td><td><span class="lvl ${escapeHtml(x.level)}">${escapeHtml(x.level)}</span></td>
         <td class="cat">${escapeHtml(x.category)}</td><td class="jmsg">${escapeHtml(x.message)}</td></tr>`).join("")}</tbody>` : `<tbody><tr><td class="hint">${journalEntries.length ? "Aucune entrée ne correspond au filtre." : "Le journal est vide."}</td></tr></tbody>`;
}

$("#journal-search").addEventListener("input", () => renderJournal());
$("#journal-name").addEventListener("change", () => renderJournal());
$("#journal-category").addEventListener("change", () => renderJournal());
$("#journal-level").addEventListener("change", () => renderJournal());
$("#journal-refresh").addEventListener("click", loadJournal);

// ==================================================================================================================
// 23. TRAÇABILITÉ D'UNE EXIGENCE : fenêtre et traits entre les colonnes
// ==================================================================================================================
// Traçabilité d'une exigence (calculée par le serveur) : trois colonnes de boîtes, puis les traits entre elles,
// d'après leur position une fois dessinées.
// Exigences : NXV_TRACE_REQ_020, NXV_SCHEMA_REQ_002, NXV_SCHEMA_REQ_003, NXV_SCHEMA_REQ_004, NXV_SCHEMA_REQ_005.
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

// ==================================================================================================================
// 24. SCHÉMA DES TABLES : boîtes et liens
// ==================================================================================================================
// Schéma des tables : les tables dans les colonnes et l'ordre donnés par le serveur, un trait de chaque colonne qui
// cite une table vers la clé de celle-ci.
// Exigence : NXV_BASE_REQ_002.
function drawSchema(schema) {
    const W = 250, GAP_X = 110, GAP_Y = 22, HEAD = 26, ROW = 18, PAD = 16;
    const boxes = {}, tops = {};
    for (const t of schema.tables) {
        const y = tops[t.level] ?? PAD;
        const h = HEAD + t.columns.length * ROW + 6;
        boxes[t.name] = {...t, x: PAD + t.level * (W + GAP_X), y, h};
        tops[t.level] = y + h + GAP_Y;
    }
    const width = PAD * 2 + (Math.max(0, ...schema.tables.map(t => t.level)) + 1) * (W + GAP_X) - GAP_X;
    const height = Math.max(PAD, ...Object.values(tops)) + PAD - GAP_Y;
    const rowY = (b, k) => b.y + HEAD + k * ROW + ROW / 2 + 1;
    const links = [];
    for (const b of Object.values(boxes)) {
        b.columns.forEach((c, k) => {
            const target = c.ref && boxes[c.ref.table];
            if (!target) return;
            const tk = Math.max(0, target.columns.findIndex(x => x.name === c.ref.column));
            // De la colonne (bord gauche de sa table) à la colonne citée (bord droit de la table citée, à gauche) ; une table
            // du même niveau ou plus à droite est rejointe par la droite.
            const x1 = b.x, y1 = rowY(b, k);
            const right = target.x + W <= b.x;
            const x2 = right ? target.x + W : target.x + W, y2 = rowY(target, tk);
            const bend = right ? Math.max(40, (x1 - x2) / 2) : 60;
            const d = right ? `M${x1},${y1} C${x1 - bend},${y1} ${x2 + bend},${y2} ${x2},${y2}` : `M${b.x + W},${y1} C${b.x + W + bend},${y1} ${x2 + bend},${y2} ${x2},${y2}`;
            links.push(`<path class="sch-link ${c.ref.cascade ? "cascade" : "plain"}" data-from="${escapeHtml(b.name)}"
        data-to="${escapeHtml(target.name)}" d="${d}"><title>${escapeHtml(`${b.name}.${c.name} → ${target.name}.${c.ref.column}${c.ref.cascade ? " (cascade)" : ""}`)}</title></path>
        <circle class="sch-link" data-from="${escapeHtml(b.name)}" data-to="${escapeHtml(target.name)}" cx="${x2}" cy="${y2}" r="3"/>`);
        });
    }
    const box = b => `<g class="sch-table" data-table="${escapeHtml(b.name)}">
      <rect class="sch-box" x="${b.x}" y="${b.y}" width="${W}" height="${b.h}" rx="6"/>
      <rect class="sch-head" x="${b.x}" y="${b.y}" width="${W}" height="${HEAD}" rx="6"/>
      <text class="sch-title" data-schema-open="${escapeHtml(b.name)}" x="${b.x + 10}" y="${b.y + 17}">${escapeHtml(b.name)}</text>
      ${b.columns.map((c, k) => `<text x="${b.x + 10}" y="${rowY(b, k) + 4}"><tspan class="${c.key ? "sch-key" : "sch-col"}">${escapeHtml(c.name)}</tspan>
        <tspan class="sch-type" dx="6">${escapeHtml(c.type.toLowerCase())}${c.required && !c.key ? " *" : ""}</tspan>${c.ref ? `<tspan class="sch-note" dx="6">→ ${escapeHtml(c.ref.table)}</tspan>` : ""}</text>`).join("")}
    </g>`;
    return `<svg width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-label="Schéma des tables de la base">
    ${links.join("")}${Object.values(boxes).map(box).join("")}</svg>`;
}

$("#schema-open").addEventListener("click", async () => {
    try {
        $("#schema-body").innerHTML = drawSchema(await store.getSchema());
        $("#schema-dialog").showModal();
    } catch (e) {
        $("#db-status").textContent = "Schéma indisponible : " + (e.message || e);
    }
});
$("#schema-close").addEventListener("click", () => $("#schema-dialog").close());
// Survol d'une table : ses liens (dans les deux sens) et les tables qu'ils relient.
$("#schema-body").addEventListener("mouseover", e => {
    const svg = $("#schema-body svg");
    const name = e.target.closest(".sch-table")?.dataset.table;
    if (!svg) return;
    svg.classList.toggle("focus", !!name);
    svg.querySelectorAll(".on").forEach(x => x.classList.remove("on"));
    if (!name) return;
    const linked = new Set([name]);
    svg.querySelectorAll(".sch-link").forEach(l => {
        if (l.dataset.from === name || l.dataset.to === name) {
            l.classList.add("on");
            linked.add(l.dataset.from);
            linked.add(l.dataset.to);
        }
    });
    svg.querySelectorAll(".sch-table").forEach(g => g.classList.toggle("on", linked.has(g.dataset.table)));
});
$("#schema-body").addEventListener("mouseleave", () => $("#schema-body svg")?.classList.remove("focus"));
// Clic sur le nom d'une table : son contenu, dans la page.
$("#schema-body").addEventListener("click", e => {
    const name = e.target.closest("[data-schema-open]")?.dataset.schemaOpen;
    if (!name) return;
    $("#schema-dialog").close();
    dbTab = name;
    dbEdit = dbConfirm = null;
    void renderTables();
});

// ==================================================================================================================
// 25. DÉMARRAGE : hauteur du bandeau, premier chargement
// ==================================================================================================================
// Hauteur du bandeau NEXUS-V (--brand-h) : le haut des pages à onglets (.page-head) se fixe juste en dessous. Mesurée
// au démarrage et à chaque changement de taille (fenêtre plus étroite : le slogan passe à la ligne).
const brandHeight = () => document.documentElement.style.setProperty("--brand-h", `${$(".brand").offsetHeight}px`);
new ResizeObserver(brandHeight).observe($(".brand"));
brandHeight();

// ----------------------------------------------------------------------------------------------------------------
// Menu des bases, ouvert par la release et le nom de la base dans l'en-tête, ou montré quand aucune base n'est ouverte :
// choisir une base de la liste, en ajouter une existante, en créer une avec sa release, en retirer une de la liste
// (ses fichiers sont gardés). Après un changement de base, la page et les autres onglets se rechargent sur la nouvelle.
// Exigences : NXV_CONF_REQ_024, NXV_CONF_REQ_025.
// ----------------------------------------------------------------------------------------------------------------

/** Les autres onglets de NEXUS-V ouverts dans ce navigateur, prévenus d'un changement de base. */
const baseChannel = "BroadcastChannel" in window ? new BroadcastChannel("nexus-v-base") : null;
/** La base montrée par cette page ({folder, action, name}), pour voir si un autre onglet ou poste en a changé. */
let shownBase = null;

/** Recharge la page sur la nouvelle base, et les autres onglets avec elle. */
function baseChanged() {
    baseChannel?.postMessage("changée");
    location.reload();
}

baseChannel?.addEventListener("message", () => location.reload());
// Un onglet qui revient au premier plan vérifie que sa base est toujours celle du serveur (changée ailleurs).
document.addEventListener("visibilitychange", async () => {
    if (document.visibilityState !== "visible" || shownBase === null) {
        return;
    }
    try {
        const {state: now} = await request("api/base").then(r => r.json());
        if (now.folder !== shownBase.folder || now.action !== shownBase.action) {
            location.reload();
        }
    } catch {
        // Serveur arrêté : la prochaine action le dira.
    }
});

/**
 * Remplit `box` avec le menu des bases, lu sur le serveur.
 * @param {HTMLElement} box
 */
async function renderBaseChooser(box) {
    box.innerHTML = `<p class="hint">Chargement…</p>`;
    let info;
    try {
        info = await request("api/bases").then(r => r.json());
    } catch (e) {
        box.innerHTML = `<p class="msg">${escapeHtml(e.message)}</p>`;
        return;
    }
    const rows = info.bases.map(b => {
        const current = b.folder === info.current;
        const tag = current ? `<span class="base-tag">ouverte</span>` : b.found ? "" : `<span class="base-tag ko">introuvable</span>`;
        return `<li class="${current ? "current" : ""}" data-folder="${escapeHtml(b.folder)}">
            <span class="base-where"><span class="base-label">${escapeHtml(b.name)}</span> ${tag}<code>${escapeHtml(b.folder)}</code></span>
            ${!current && b.found ? `<button type="button" class="small primary" data-action="open">Ouvrir</button>` : ""}
            ${current ? "" : `<button type="button" class="small" data-action="remove" title="Retirer de la liste, sans supprimer ses fichiers">Retirer</button>`}</li>`;
    }).join("");
    box.innerHTML = `${info.error ? `<p class="msg">${escapeHtml(info.error)}.</p>` : ""}
        <h3>Bases connues</h3>
        ${rows ? `<ul class="base-list">${rows}</ul>` : `<p class="hint">Aucune base dans la liste : en ajouter une existante, ou en créer une.</p>`}
        <h3>Ajouter une base existante</h3>
        <div class="base-form">
            <input type="text" class="base-add-folder" placeholder="Dossier de la base (il contient nexus-v.db)" aria-label="Dossier de la base à ajouter" spellcheck="false">
            <button type="button" class="small" data-choose="add">Parcourir…</button>
            <button type="button" class="small primary" data-action="add">Ajouter et ouvrir</button>
        </div>
        <h3>Créer une base</h3>
        <div class="base-form">
            <input type="text" class="base-create-project" placeholder="Projet" aria-label="Projet, pour nommer le dossier de la base" spellcheck="false">
            <input type="text" class="base-create-release" placeholder="Release" aria-label="Release que la base va gérer" spellcheck="false">
        </div>
        <div class="base-form">
            <input type="text" class="base-create-folder" placeholder="Dossier (par défaut : base-projet-release)" title="Dossier vide ou nouveau, hors du dossier de NEXUS-V ; par défaut base-projet-release, à côté de la base ouverte" aria-label="Dossier de la nouvelle base" spellcheck="false">
            <button type="button" class="small" data-choose="create">Parcourir…</button>
            <button type="button" class="small primary" data-action="create">Créer et ouvrir</button>
        </div>
        <p class="base-message" aria-live="polite"></p>`;
    const message = box.querySelector(".base-message");
    const fail = text => {
        message.className = "base-message msg";
        message.textContent = text;
    };
    box.onclick = async event => {
        const button = event.target.closest("button");
        if (!button) {
            return;
        }
        message.textContent = "";
        if (button.dataset.choose) {   // fenêtre de choix de dossier, ouverte par le serveur sur ce PC
            try {
                const {path} = await request(`api/bases/choose?for=${button.dataset.choose}`, {method: "POST"}).then(r => r.json());
                if (path) {
                    box.querySelector(`.base-${button.dataset.choose}-folder`).value = path;
                }
            } catch (e) {
                fail(e.message);
            }
            return;
        }
        const action = button.dataset.action;
        if (!action) {
            return;
        }
        const body = {folder: action === "add" ? box.querySelector(".base-add-folder").value
                : action === "create" ? box.querySelector(".base-create-folder").value : button.closest("li").dataset.folder};
        if (action === "create") {
            body.release = box.querySelector(".base-create-release").value.trim();
            body.project = box.querySelector(".base-create-project").value.trim();
            if (!body.release) {
                fail("Donner la release que la base va gérer.");
                return;
            }
        }
        button.disabled = true;
        try {
            await request(`api/bases/${action}`, jsonOptions("POST", body));
            if (action === "remove") {
                await renderBaseChooser(box);
            } else {
                baseChanged();
            }
        } catch (e) {
            fail(e.message);
            button.disabled = false;
        }
    };
}

// Le menu des bases de l'en-tête : ouvert et fermé par le bouton, fermé par Échap ou un clic ailleurs.
const $baseButton = $("#base-button"), $baseMenu = $("#base-menu");

function closeBaseMenu() {
    $baseMenu.hidden = true;
    $baseButton.setAttribute("aria-expanded", "false");
}

$baseButton.addEventListener("click", async () => {
    if (!$baseMenu.hidden) {
        closeBaseMenu();
        return;
    }
    $baseMenu.hidden = false;
    $baseButton.setAttribute("aria-expanded", "true");
    await renderBaseChooser($baseMenu);
});
document.addEventListener("click", event => {
    if (!$baseMenu.hidden && !event.target.closest(".release-picker") && event.target.isConnected) {
        closeBaseMenu();
    }
});
document.addEventListener("keydown", event => {
    if (event.key === "Escape" && !$baseMenu.hidden) {
        closeBaseMenu();
    }
});

// ----------------------------------------------------------------------------------------------------------------
// Base à migrer ou refusée à son ouverture : la page ne montre que son état et la cause d'un refus, ou demande l'accord
// de l'utilisateur pour la migrer, puis montre l'avancement des trois étapes (sauvegarde, essai, migration). Sans
// base ouverte (aucune, introuvable, refusée ou pas migrée), elle propose aussi le menu des bases.
// Exigences : NXV_CONF_REQ_024, NXV_CONF_REQ_025, NXV_CONF_REQ_026, NXV_INSTALL_REQ_025.
// ----------------------------------------------------------------------------------------------------------------

/** La page réduite à un panneau, sans menu ni release : la base n'est pas ouverte. */
function onlyPanel(panel) {
    document.querySelector("main").replaceChildren(document.querySelector(".brand"), panel);
    document.querySelector(".nav-item").parentElement.style.display = "none";
    document.body.style.paddingLeft = "0";
    document.querySelector(".release-picker").style.display = "none";
}

/** Les étapes d'une migration et leur état : faite, en cours, en échec ou à faire. */
function migrationSteps(progress) {
    return progress.steps.map((label, i) => {
        const done = i < progress.step || (progress.finished && !progress.error);
        const failed = progress.error && i === progress.step;
        const mark = failed ? "✗" : done ? "✓" : i === progress.step ? "…" : "·";
        const kind = failed ? "ko" : done ? "ok" : i === progress.step ? "current" : "";
        return `<li class="${kind}"><span class="base-step-mark">${mark}</span> ${escapeHtml(label)}</li>`;
    }).join("");
}

/**
 * Le panneau de la base fermée : la cause du refus, ou la demande d'accord pour la migrer, puis l'avancement.
 * @param {{state: Object, migration: ?Object}} info  réponse de api/base
 */
function renderBaseGate(info) {
    const s = info.state;
    const panel = document.createElement("section");
    panel.className = "base-gate";
    // Le menu des bases, sous l'état de la base : en choisir, en ajouter ou en créer une autre.
    const withChooser = title => {
        const box = document.createElement("div");
        box.className = "base-chooser";
        if (title) {
            panel.insertAdjacentHTML("beforeend", `<h2>${title}</h2>`);
        }
        panel.append(box);
        void renderBaseChooser(box);
        onlyPanel(panel);
    };
    if (s.action === "none") {
        panel.innerHTML = `<h2>Choisir une base</h2><p>Aucune base n'est ouverte. Choisir une base de la liste, en
            ajouter une existante, ou en créer une.</p>`;
        withChooser("");
        return;
    }
    if (s.action === "missing") {
        panel.innerHTML = `<h2>Base introuvable</h2><p>La dernière base ouverte, <code>${escapeHtml(s.folder)}</code>,
            est introuvable : son dossier a été déplacé, renommé ou supprimé, ou son disque n'est pas accessible.</p>`;
        withChooser("Choisir une autre base");
        return;
    }
    const where = `<p>Base : <code>${escapeHtml(s.folder)}</code>${s.version ? `, en version ${escapeHtml(s.version)} ; ce
        programme utilise la version ${escapeHtml(s.program)}` : ""}.</p>`;
    if (s.action === "refuse") {
        panel.innerHTML = `<h2>Base refusée</h2>${where}<p class="msg">${escapeHtml(s.reason)}.</p>
            <p>La base n'a pas été ouverte ; elle reste telle qu'elle était.</p>`;
        withChooser("Choisir une autre base");
        return;
    }
    const steps = s.steps.map(([a, b]) => `${a} → ${b}`).join(", ");
    panel.innerHTML = `<h2>Base à migrer</h2>${where}
        <p>Pour l'ouvrir, NEXUS-V doit la migrer (${escapeHtml(steps)}) :</p>
        <ol class="base-steps"></ol>
        <p>La sauvegarde est écrite dans <code>${escapeHtml(s.backups)}</code>. Si l'essai ou la migration échoue,
            la base reste telle qu'avant, et elle n'est pas ouverte.</p>
        <div class="toolbar">
            <button class="primary" id="base-migrate">Migrer la base</button>
            <button id="base-refuse">Ne pas migrer</button>
        </div>
        <p class="base-result" aria-live="polite"></p>`;
    const list = panel.querySelector(".base-steps");
    const result = panel.querySelector(".base-result");
    const buttons = panel.querySelector(".toolbar");
    const show = progress => {
        list.innerHTML = migrationSteps(progress);
        if (!progress.finished) {
            return false;
        }
        if (progress.error) {
            result.className = "base-result msg";
            result.textContent = `Migration impossible : ${progress.error}. La base n'a pas été ouverte.`;
            buttons.hidden = false;
            panel.querySelector("#base-migrate").textContent = "Recommencer";
        } else {
            const r = progress.result;
            result.className = "base-result";
            result.innerHTML = `Base migrée (${escapeHtml(r.steps.map(([a, b]) => `${a} → ${b}`).join(", "))}),
                ${r.rows} lignes, aucune perdue. Sauvegarde : <code>${escapeHtml(r.backup)}</code>.
                <button class="primary" id="base-open">Ouvrir la base</button>`;
            result.querySelector("#base-open").addEventListener("click", () => location.reload());
        }
        return true;
    };
    list.innerHTML = migrationSteps({steps: ["Sauvegarde de la base et de sa configuration",
        "Essai de la migration sur une copie", "Migration de la base et de sa configuration"], step: -1});
    if (info.migration) {   // une migration lancée avant un rechargement de la page
        buttons.hidden = !info.migration.finished || !info.migration.error;
        if (!show(info.migration)) {
            follow();
        }
    }
    async function follow() {
        let progress;
        do {
            await new Promise(done => setTimeout(done, 300));
            progress = (await request("api/base").then(r => r.json())).migration;
        } while (!show(progress));
    }
    panel.querySelector("#base-migrate").addEventListener("click", async () => {
        buttons.hidden = true;
        result.textContent = "";
        try {
            const started = await request("api/base/migrate", {method: "POST"}).then(r => r.json());
            if (!show(started.migration)) {
                await follow();
            }
        } catch (e) {
            result.className = "base-result msg";
            result.textContent = e.message;
            buttons.hidden = false;
        }
    });
    panel.querySelector("#base-refuse").addEventListener("click", () => {
        buttons.hidden = true;
        result.className = "base-result";
        result.textContent = "La base n'a pas été migrée, ni ouverte. Choisir une autre base ci-dessous, ou " +
            "recharger la page pour la migrer.";
    });
    withChooser("Choisir une autre base");
}

// La page a besoin du serveur : sans lui, elle ne fait que le dire. Sans base ouverte (aucune, introuvable, à migrer
// ou refusée), elle ne montre que son état et le menu des bases.
(async () => {
    try {
        const base = await request("api/base").then(r => r.json());
        shownBase = base.state;
        $("#base-name").textContent = base.state.name;
        if (base.state.action !== "open") {
            renderBaseGate(base);
            return;
        }
        state.config = await serverStore.getConfig();
        // Montre où le serveur range réellement les fichiers.
        const info = await request("api/info").then(r => r.json());
        renderStorage(info);
    } catch {
        // Rien n'est utilisable sans le serveur : seul le message reste.
        $storeWarning.hidden = false;
        onlyPanel($storeWarning);
        return;
    }
    state.draft = toDraft(state.config);
    renderConfig();
    applyConfigDefaults();
    await refresh();
})();
