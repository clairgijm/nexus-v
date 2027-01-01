/*
 *   /\_/\       /\___/\    -----------------------------------------------
 *  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
 *   > ^ <       >  ^  <    -----------------------------------------------
 *  /     \     /       \
 * (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
 * (__d_b__)   (___d_b___)  All rights reserved.
 */

// Page Tables de la base : onglets, lignes modifiables, schéma des tables.
// Exigence : NXV_CONC_REQ_047.
import {$, emit, escapeHtml, plural, state} from "./etat.js";
import {store} from "./serveur.js";
import {refresh} from "./chargement.js";
import {TableFilters} from "./tableaux.js";

// ==================================================================================================================
// PAGE TABLES DE LA BASE : un onglet par table, lignes modifiables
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

const dbCell = v => v === null || v === undefined ? "" : String(v);

// Filtres de la table en cours : valeurs sous une colonne liée à une autre table ou à une liste fixe (listed), recherche
// sous les autres ; ses colonnes sont données à chaque dessin, ils sont retirés au changement de table.
// Exigences : NXV_GEN_REQ_033, NXV_GEN_REQ_034, NXV_GEN_REQ_035, NXV_GEN_REQ_036.
const dbFilters = new TableFilters({
    table: "#db-table", popup: "db-col-filter", counter: null, columns: [],
    nouns: ["ligne", "lignes"], render: () => drawTable()
});

// Lit la liste des tables et la table en cours, puis les dessine.
// Exigence : NXV_BASE_REQ_001.
export async function renderTables() {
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
    dbFilters.columns = columns.map(c => ({
        key: c.name, label: c.name, filter: c.listed ? "values" : "search", text: r => dbCell(r.values[c.name])
    }));
    const shown = dbFilters.apply(rows, {keep: r => r.rowid === dbEdit, counted: () => true});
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
    const head = columns.map(c => `<th>${escapeHtml(c.name)}<small>${escapeHtml(c.type.toLowerCase())}${c.key ? ", clé" : ""}</small></th>`).join("");
    dbFilters.draw((dbEdit === "new" ? editRow(null) : "") + shown.map(r => r.rowid === dbEdit ? editRow(r) : viewRow(r)).join("")
        + (shown.length || dbEdit === "new" ? "" : `<tr><td colspan="${columns.length + 1}" class="empty">${rows.length ? "Aucune ligne ne correspond aux filtres." : "Table vide."}</td></tr>`),
    {head, actions: true, key: dbTab});
}

// Après une modification : cette table, puis tout ce qui montre les données de la base.
async function afterTableChange() {
    dbEdit = dbConfirm = null;
    $("#db-status").textContent = "";
    await renderTables();
    state.config = await store.getConfig();
    void emit("config:reload");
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
            dbFilters.clear();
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

// ==================================================================================================================
// SCHÉMA DES TABLES : boîtes et liens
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
