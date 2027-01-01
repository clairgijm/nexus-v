/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Configuration : brouillon, onglets, enregistrement.
// Exigence : NXV_CONC_REQ_047.
import {$, applyConfigDefaults, escapeHtml, fold, on, sortedNames, state} from "./etat.js";
import {jsonOptions, request, store} from "./serveur.js";
import {applyMoc, lockRelease, refresh, renderReleasePicker, stepIcon} from "./chargement.js";
/** @typedef {import("./serveur.js").ConfigDraft} ConfigDraft */

// ==================================================================================================================
// PAGE CONFIGURATION : brouillon, onglets, enregistrement, dossier des fichiers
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
export function toDraft(config) {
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
export function renderConfig() {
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
export function renderStorage(info) {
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

// Inscription de la page et abonnements (NXV_CONC_REQ_047).
on("config:process", () => {
    if (state.draft) renderProcess();
});
on("config:draw", renderConfig);
on("config:reload", () => {
    state.draft = toDraft(state.config);
    renderConfig();
});
