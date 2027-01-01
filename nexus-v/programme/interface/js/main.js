/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Démarrage : hauteur du bandeau, premier chargement ; menu de gauche et navigation entre les pages, recherche,
// exports. Seul module chargé par la page : il importe les autres.
// Exigences : NXV_CONC_REQ_005, NXV_CONC_REQ_008, NXV_CONC_REQ_012, NXV_CONC_REQ_047.
import {$, applyConfigDefaults, escapeHtml, frDateTime, plural, state} from "./etat.js";
import {jsonOptions, request, serverStore} from "./serveur.js";
import {refresh} from "./chargement.js";
import "./tableaux.js";
import {exportReport} from "./fenetres.js";
import "./tracabilite.js";
import "./faits.js";
import {reqExport} from "./exigences.js";
import {showResults} from "./accueil.js";
import "./statistiques.js";
import "./stdhl.js";
import "./robot.js";
import "./resultats.js";
import "./fichiers.js";
import {renderTables} from "./tables.js";
import {renderConfig, renderStorage, toDraft} from "./configuration.js";
import {loadReleves, saveReleve} from "./evolution.js";
import {loadJournal} from "./journal.js";

// ==================================================================================================================
// NAVIGATION ENTRE LES PAGES : menu de gauche, recherche, exports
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
// DÉMARRAGE : hauteur du bandeau, premier chargement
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
