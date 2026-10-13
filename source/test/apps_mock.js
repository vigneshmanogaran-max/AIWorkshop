// A small in-memory stand-in for the Apps Script services Code.gs uses.
// Works in Node (require) and in a browser page (window.makeAppsScript).
// It mimics what matters here: sheets as 2-D arrays, a leading apostrophe
// forcing text (and being stripped on read), TextFinder, cache, lock, users.
(function (root) {
  function makeAppsScript(opts) {
    opts = opts || {};
    const state = { active: opts.owner || "owner@kalvium.com", owner: opts.owner || "owner@kalvium.com", cache: new Map(), props: new Map(), calls: {} };
    class Range {
      constructor(sh, r, c, nr, nc) { Object.assign(this, { sh, r, c, nr, nc }); }
      getValues() { const out = []; for (let i = 0; i < this.nr; i++) { const row = this.sh.data[this.r - 1 + i] || []; const o = []; for (let j = 0; j < this.nc; j++) { const v = row[this.c - 1 + j]; o.push(v === undefined ? "" : v); } out.push(o); } return out; }
      getValue() { return this.getValues()[0][0]; }
      setValues(vals) { vals.forEach((row, i) => row.forEach((v, j) => this.sh.put(this.r + i, this.c + j, v))); return this; }
      setValue(v) { return this.setValues([[v]]); }
      setFontWeight() { return this; }
      getRow() { return this.r; }
      createTextFinder(text) {
        const rng = this; let entire = false, cased = false;
        const f = {
          matchEntireCell(b) { entire = b; return f; }, matchCase(b) { cased = b; return f; },
          findAll() {
            const out = [];
            for (let i = 0; i < rng.nr; i++) for (let j = 0; j < rng.nc; j++) {
              let v = String((rng.sh.data[rng.r - 1 + i] || [])[rng.c - 1 + j] ?? ""), t = String(text);
              if (!cased) { v = v.toLowerCase(); t = t.toLowerCase(); }
              if (entire ? v === t : v.includes(t)) out.push(new Range(rng.sh, rng.r + i, rng.c + j, 1, 1));
            }
            return out;
          },
          findNext() { return f.findAll()[0] || null; },
        };
        return f;
      }
    }
    class Sheet {
      constructor(name) { this.name = name; this.data = []; }
      getName() { return this.name; }
      put(r, c, v) {
        if (typeof v === "string" && v.startsWith("'")) v = v.slice(1);
        else if (typeof v === "string" && v.startsWith("=")) throw new Error("Mock: a formula reached the sheet: " + v);
        while (this.data.length < r) this.data.push([]);
        this.data[r - 1][c - 1] = v;
      }
      getLastRow() { return this.data.length; }
      getLastColumn() { return Math.max(0, ...this.data.map((r) => r.length)); }
      getRange(a, b, c, d) {
        if (typeof a === "string") { const m = /^([A-Z])(\d+)$/.exec(a); return new Range(this, +m[2], m[1].charCodeAt(0) - 64, 1, 1); }
        return new Range(this, a, b, c || 1, d || 1);
      }
      getDataRange() { return new Range(this, 1, 1, Math.max(1, this.getLastRow()), Math.max(1, this.getLastColumn())); }
      appendRow(row) { const r = this.data.length + 1; row.forEach((v, j) => this.put(r, j + 1, v)); }
      hideColumns() {} setColumnWidths() {} setFrozenRows() {}
    }
    const ss = {
      sheets: [new Sheet("Sheet1")],
      getSheetByName(n) { return this.sheets.find((s) => s.name === n) || null; },
      insertSheet(n) { const s = new Sheet(n); this.sheets.push(s); return s; },
      getSheets() { return this.sheets; },
      deleteSheet(s) { this.sheets = this.sheets.filter((x) => x !== s); },
      getId() { return "SHEET123"; },
      getUrl() { return "https://docs.google.com/spreadsheets/d/SHEET123/edit"; },
    };
    const g = {
      state, ss,
      SpreadsheetApp: { getActiveSpreadsheet: () => ss, getActive: () => ss, openById: () => ss, flush() {} },
      Session: { getActiveUser: () => ({ getEmail: () => state.active }), getEffectiveUser: () => ({ getEmail: () => state.owner }) },
      LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
      CacheService: { getScriptCache: () => ({ get: (k) => (state.cache.has(k) ? state.cache.get(k) : null), put: (k, v) => state.cache.set(k, String(v)), remove: (k) => state.cache.delete(k) }) },
      PropertiesService: { getScriptProperties: () => ({ getProperty: (k) => state.props.get(k) || null, setProperty: (k, v) => state.props.set(k, v) }) },
      ScriptApp: { getService: () => ({ getUrl: () => "https://script.google.com/a/macros/kalvium.com/s/XYZ/exec" }) },
      HtmlService: {
        createHtmlOutputFromFile: (f) => { const o = { file: f, title: "", setTitle(t) { o.title = t; return o; }, addMetaTag() { return o; } }; return o; },
        createHtmlOutput: (h) => { const o = { html: h, title: "", setTitle(t) { o.title = t; return o; }, addMetaTag() { return o; } }; return o; },
      },
    };
    return g;
  }
  // Loads Code.gs, Catalog.gs and Solutions.gs into one scope with the mocks; returns the server's functions.
  function loadServer(sources, g) {
    const names = ["doGet", "getBootstrap", "setCampus", "saveRecords", "getSolution", "getDashboard", "setup"];
    const fn = new Function("SpreadsheetApp", "Session", "LockService", "CacheService", "PropertiesService", "ScriptApp", "HtmlService",
      sources.join("\n;\n") + "\nreturn {" + names.join(",") + "};");
    return fn(g.SpreadsheetApp, g.Session, g.LockService, g.CacheService, g.PropertiesService, g.ScriptApp, g.HtmlService);
  }
  const api = { makeAppsScript, loadServer };
  if (typeof module !== "undefined") module.exports = api; else Object.assign(root, api);
})(typeof window !== "undefined" ? window : globalThis);
