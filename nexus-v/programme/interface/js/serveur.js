/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Appels au serveur (store) : fichiers, configuration, base ; forme des réponses du serveur (JSDoc).
// Exigence : NXV_CONC_REQ_047.
import {ATTACHED_API, state} from "./etat.js";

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

// ==================================================================================================================
// APPELS AU SERVEUR : le magasin (store) : fichiers, configuration, base
// ==================================================================================================================
// Magasin : fichiers et configuration gardés par serveur.py dans son dossier des fichiers,
// ou en mémoire quand la page est ouverte sans le serveur.
// Enregistrement : { id, slot, name, stored_name, tome }
// Exigences : NXV_GEN_REQ_005, NXV_GEN_REQ_015.
export async function request(url, options) {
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

export const jsonOptions = (method, data) => ({
    method, headers: {"Content-Type": "application/json"}, body: JSON.stringify(data)
});

// Corps d'une requête d'exigences : les choix de l'utilisateur en JSON, puis le fichier.
function withChoices(buffer, choices) {
    // Tout choix (ligne d'un numéro répété, version gardée) vient en premier.
    const text = new TextEncoder().encode(choices && Object.keys(choices).length ? JSON.stringify(choices) : "");
    return {body: new Blob([text, buffer]), size: text.length};
}

export const serverStore = {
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

export const store = serverStore;

// Choix d'affichage réglés dans une page (Exigences, Évolution) : enregistrés aussitôt dans config.json. La page
// Configuration ne les montre pas et ne les envoie pas : son enregistrement ne les écrase pas.
// Les choix sont appliqués aussitôt (un second clic rapide part du premier), puis enregistrés l'un après l'autre ;
// seule la réponse du dernier enregistrement remplace la configuration.
// `$status` : l'élément de la page où un échec est signalé.
let pageSaves = Promise.resolve(), pageSeq = 0;

// Exigences : NXV_EXIG_REQ_005, NXV_EVOL_REQ_006.
export function savePageSettings(values, $status) {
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
