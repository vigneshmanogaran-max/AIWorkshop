"use strict";
const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/";
const API = "https://generativelanguage.googleapis.com/v1beta/";
const DEFAULT_MODEL = "gemini-3.8-flash";
const BACKUP_MODEL = "gemini-3.5-flash";
const CODE = JSON.parse(document.getElementById("code-data").textContent);
const PY_FILES = JSON.parse(document.getElementById("py-files").textContent);
const WORKER_SRC = document.getElementById("worker-src").textContent;
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ------------------------------------------------------------------ storage
// Two modes. Opened as a file: everything lives in this browser (localStorage).
// Hosted on Apps Script: progress, check results, live-run flags, quiz and viva
// answers also go to the Kalvium Sheet through google.script.run (see `sync`).
// The Gemini key, code drafts and layout always stay in this browser.
const SERVER = !!(window.google && google.script && google.script.run);
let PREFIX = "aiwl.";
const store = {
  get(k, d) { try { const v = localStorage.getItem(PREFIX + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(PREFIX + k, JSON.stringify(v)); } catch { /* storage blocked */ } },
  del(k) { try { localStorage.removeItem(PREFIX + k); } catch { /* ignore */ } },
};
const S = { step: "learn", lastFails: [], pyReady: false, busy: false, servers: [], me: null };
function loadState() {
  S.settings = Object.assign({ key: "", remember: true, model: DEFAULT_MODEL, backup: BACKUP_MODEL, mentor: false }, store.get("settings", {}));
  S.layout = Object.assign({ side: 236, lesson: 42, editor: 55, hideSide: false, hideLesson: false }, store.get("layout", {}));
  S.progress = store.get("progress", {});
  S.live = store.get("live", {});
  S.unit = store.get("unit", "lu04");
  if (!UNITS[S.unit]) S.unit = "lu04";
  if (SERVER && !(S.me && S.me.isMentor)) S.settings.mentor = false;
}
function saveSettings() {
  const copy = Object.assign({}, S.settings);
  if (!copy.remember) copy.key = "";
  store.set("settings", copy);
}
function markPassed(id) { if (!S.progress[id]) { S.progress[id] = Date.now(); store.set("progress", S.progress); } }
function markLive(id) {
  if (S.live[id]) return;
  S.live[id] = true; store.set("live", S.live);
  sync.add({ ex: id, live: true });
}

// ------------------------------------------------------------------ server (Apps Script)
function remote(fn, ...args) {
  return new Promise((resolve, reject) => {
    google.script.run.withSuccessHandler(resolve).withFailureHandler((e) => reject(e instanceof Error ? e : new Error(String(e && e.message || e))))[fn](...args);
  });
}
// Changes wait in an outbox (kept in localStorage) until the server confirms them,
// so a dropped connection or a closed tab loses nothing. Each change has a uid,
// so sending one twice is harmless.
const sync = {
  queue: [], sending: new Set(), timer: null, failures: 0, lastOk: null, error: "",
  init() { this.queue = store.get("outbox", []); if (this.queue.length) this.soon(300); this.render(); },
  add(rec) {
    if (!SERVER || !S.me) return;
    const open = (r) => !this.sending.has(r.uid) && r.ex === rec.ex;
    const prev = rec.viva && [...this.queue].reverse().find((r) => open(r) && r.viva);
    if (prev) {
      Object.assign(prev.viva.answers, rec.viva.answers || {});
      Object.assign(prev.viva.feedback, rec.viva.feedback || {});
    } else {
      if (rec.viva) rec.viva = { answers: rec.viva.answers || {}, feedback: rec.viva.feedback || {} };
      rec.uid = Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
      this.queue.push(rec);
    }
    store.set("outbox", this.queue);
    this.soon(rec.viva ? 2500 : 600);
    this.render();
  },
  pendingViva(unit) { return this.queue.some((r) => r.ex === unit + "-viva"); },
  soon(ms) { clearTimeout(this.timer); this.timer = setTimeout(() => this.flush(), ms); },
  async flush() {
    if (!SERVER || !S.me || this.sending.size || !this.queue.length) return;
    const batch = this.queue.slice(0, 20);
    batch.forEach((r) => this.sending.add(r.uid));
    this.render();
    try {
      await remote("saveRecords", batch);
      const done = new Set(batch.map((r) => r.uid));
      this.queue = this.queue.filter((r) => !done.has(r.uid));
      this.failures = 0; this.lastOk = new Date(); this.error = "";
    } catch (e) {
      this.failures++; this.error = e.message;
    }
    this.sending.clear();
    store.set("outbox", this.queue);
    this.render();
    if (this.queue.length) this.soon(this.failures ? Math.min(60000, 2000 * 2 ** (this.failures - 1)) : 200);
  },
  render() {
    const c = $("#userChip");
    if (!c || !S.me) return;
    const n = this.queue.length;
    const state = this.failures && n ? "warn" : "ok";
    const what = this.sending.size ? "Saving…" : n ? (this.failures ? `${n} change${n > 1 ? "s" : ""} not saved yet` : "Saving…") : "Saved";
    c.className = "chip " + state;
    c.innerHTML = `<span class="dot"></span><span class="lbl">${esc(S.me.email.split("@")[0])}${S.me.campus ? " · " + esc(S.me.campus) : ""} · ${what}</span>`;
    c.title = `${S.me.email}${S.me.campus ? ", " + S.me.campus : ", campus not set"}. ${n ? `${n} change(s) waiting to be saved${this.error ? ` (last error: ${this.error}). The lab keeps retrying` : ""}.` : "Everything is saved to your Kalvium account."}`;
  },
};
addEventListener("beforeunload", (e) => { if (SERVER && sync.queue.length) { sync.flush(); e.preventDefault(); e.returnValue = ""; } });

// Fills local state from the rows the server holds for this student.
// A pass on either side counts; text with unsent local edits keeps the local copy.
function mergeServerRows(rows) {
  for (const [id, r] of Object.entries(rows || {})) {
    if (r.passed && !S.progress[id]) S.progress[id] = r.passedAt || Date.now();
    if (r.live) S.live[id] = true;
    const m = /^(lu\d\d)-viva$/.exec(id);
    if (m) {
      if (!sync.pendingViva(m[1])) {
        for (const [i, t] of Object.entries(r.answers || {})) store.set(`viva.${m[1]}.${i}`, t);
        store.set(`vivafb.${m[1]}`, r.feedback || {});
      }
    } else if (r.answers && Object.keys(r.answers).length) store.set("quiz." + id, r.answers);
  }
  store.set("progress", S.progress); store.set("live", S.live);
}

// ------------------------------------------------------------------ python worker
let worker = null, jobId = 0;
const pending = new Map();
function startWorker() {
  S.pyReady = false;
  setPyStatus("Loading Python (first time takes a few seconds)…", true);
  const src = `const PYODIDE_URL=${JSON.stringify(PYODIDE_URL)};\nconst PY_FILES=${JSON.stringify(PY_FILES)};\n${WORKER_SRC}`;
  worker = new Worker(URL.createObjectURL(new Blob([src], { type: "text/javascript" })));
  worker.onmessage = (ev) => {
    const m = ev.data;
    if (m.type === "stdout") con(m.text);
    else if (m.type === "stderr") con(m.text, "err");
    else if (m.type === "status") setPyStatus(m.text, true);
    else if (m.type === "ready") { S.pyReady = true; setPyStatus("Python ready", false); updateButtons(); }
    else if (m.type === "fatal") setPyStatus("Python failed to load: " + m.text + ". Check your internet connection and reload.", false, true);
    else if (m.type === "event") onEvent(m.kind, m.data);
    else if (m.type === "done" || m.type === "error") {
      const p = pending.get(m.id); pending.delete(m.id);
      if (!p) return;
      m.type === "done" ? p.resolve(m.result) : p.reject(new Error(m.message));
    }
  };
}
function py(cmd, payload) {
  return new Promise((resolve, reject) => {
    const id = ++jobId;
    pending.set(id, { resolve, reject });
    worker.postMessage(Object.assign({ id, cmd }, payload));
  });
}
function stopPython() {
  worker.terminate();
  for (const p of pending.values()) p.reject(new Error("Stopped"));
  pending.clear();
  S.busy = false; S.servers = [];
  con("\n■ Stopped. Restarting Python…\n", "sys");
  startWorker(); updateButtons(); renderInspector();
}
function setPyStatus(text, spinning, bad) {
  const el = $("#pyStatus");
  el.innerHTML = (spinning ? '<span class="spin" aria-hidden="true"></span>' : "") + `<span${bad ? ' style="color:var(--fail)"' : ""}>${esc(text)}</span>`;
}

// ------------------------------------------------------------------ console
function con(text, cls) {
  const out = $("#out");
  const span = document.createElement("span");
  if (cls) span.className = cls;
  span.textContent = text;
  out.appendChild(span);
  while (out.childNodes.length > 1500) out.removeChild(out.firstChild);
  const box = $("#panels"); if (S.panel === "out") box.scrollTop = box.scrollHeight;
}
function clearConsole() { $("#out").textContent = ""; }

const TIPS = [
  [/Missing key inputs|GEMINI_API_KEY/, "Add your Gemini API key in Settings (top right). It reaches your program as GEMINI_API_KEY."],
  [/API key not valid|API_KEY_INVALID/, "Google rejected the key. Copy it again from Google AI Studio into Settings."],
  [/^404|NOT_FOUND/, "That model name isn't available. Open Settings → Test key to see the models your key can use, and update MODEL."],
  [/^50[0-4]|UNAVAILABLE|high demand/, "Google's servers were busy, even after the lab retried and tried the backup model. Wait a minute and run again. Handling this properly is exactly what LU4 Exercise 3 teaches."],
  [/^429|RESOURCE_EXHAUSTED/, "Free-tier limit reached. Wait a minute (per-minute limit) or until tomorrow (daily limit)."],
  [/Could not reach/, "No answer from Google. Check your internet connection. If you opened the lab as a file, try the hosted link instead."],
  [/mcp\.server\.fastmcp/, "That's the version 1 spelling. In version 2 use: from mcp.server import MCPServer"],
  [/'NoneType' object has no attribute/, "Something is None. If it's reply.parsed, the reply didn't fit your schema: check for None before using it."],
];
function tipFor(err, msg) {
  const s = `${err}: ${msg}`;
  for (const [re, tip] of TIPS) if (re.test(msg) || re.test(s)) return tip;
  if (err === "SyntaxError" || err === "IndentationError") return "Python couldn't read the file. Look at the line number above: a missing bracket, colon or indent is the usual cause.";
  if (err === "NameError") return "A name is used before it's defined, or it's misspelled.";
  return null;
}

// ------------------------------------------------------------------ editor
let cm = null, fileKey = null, saveTimer = null;
function initEditor() {
  cm = CodeMirror($("#editor"), {
    value: "", mode: "python", lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false,
    lineWrapping: false, extraKeys: {
      Tab: (c) => c.somethingSelected() ? c.indentSelection("add") : c.replaceSelection("    "),
      "Ctrl-Enter": () => runCode(), "Cmd-Enter": () => runCode(),
    },
  });
  cm.on("change", () => {
    clearTimeout(saveTimer);
    saveTimer = setTimeout(() => fileKey && store.set("code." + fileKey, cm.getValue()), 400);
  });
}
function loadFile(key, starter, lang, name) {
  fileKey = key;
  cm.setOption("mode", lang === "json" ? { name: "javascript", json: true } : (!lang || lang === "python") ? "python" : null);
  cm.setValue(store.get("code." + key, starter));
  cm.clearHistory();
  $("#fileName").textContent = name;
}

// ------------------------------------------------------------------ sidebar
function renderSide() {
  $("#side").innerHTML = STAGES.map((st) => `
    <section class="stage"><h2>${esc(st.label)}<small>${esc(st.name)}</small></h2>
      ${st.units.map(([id, t]) => {
        const u = UNITS[id];
        if (!u) return `<button class="unit-link" disabled title="Coming after the prototype"><span class="num">${id.toUpperCase().replace("LU0", "LU")}</span><span class="t">${esc(t)}</span><span class="prog"></span></button>`;
        const n = u.exercises.length, d = u.exercises.filter((e) => S.progress[e.id]).length;
        return `<button class="unit-link${S.unit === id ? " active" : ""}" data-unit="${id}" type="button"><span class="num">${u.code}</span><span class="t">${esc(t)}</span><span class="prog${d === n ? " done" : ""}">${d}/${n}</span></button>`;
      }).join("")}
    </section>`).join("") + `<p class="side-foot">${SERVER ? "All 18 units. Your progress saves to your Kalvium account, so it follows you to any computer." : "All 18 units. Progress is saved in this browser only. The hosted lab saves it to your Kalvium account."}</p>`;
  $$("#side [data-unit]").forEach((b) => b.onclick = () => { S.unit = b.dataset.unit; store.set("unit", S.unit); S.step = "learn"; renderUnit(); });
}

// ------------------------------------------------------------------ lesson column
function stepList(u) {
  return [{ id: "learn", label: "Learn" }]
    .concat(u.exercises.map((e, i) => ({ id: e.id, label: `Exercise ${i + 1}`, done: !!S.progress[e.id] })))
    .concat([{ id: "viva", label: "Viva prep" }, { id: "laptop", label: "On your laptop" }]);
}
function renderUnit() {
  renderSide();
  const u = UNITS[S.unit];
  $("#bench").classList.toggle("is-mcp", !!u.mcp);
  renderPanelTabs();
  renderStep();
}
function renderStep() {
  const u = UNITS[S.unit];
  const steps = stepList(u);
  const tabs = `<ul class="steps" role="tablist">${steps.map((s) => `<li><button role="tab" type="button" data-step="${s.id}" aria-selected="${S.step === s.id}">${s.done !== undefined ? `<span class="mark${s.done ? " done" : ""}">${s.done ? "✓" : ""}</span>` : ""}${esc(s.label)}</button></li>`).join("")}</ul>`;
  let body = "";
  const ex = u.exercises.find((e) => e.id === S.step);
  if (S.step === "learn") {
    body = `<div class="prose">${u.learn}</div>`;
    loadFile(S.unit + "-play", u.playground, "python", "playground.py");
  } else if (ex && ex.quiz) {
    const idx = u.exercises.indexOf(ex) + 1;
    const passed = !!S.progress[ex.id];
    const saved = store.get("quiz." + ex.id, {});
    body = `<div class="prose">
      <div class="ex-head"><h2>${idx}. ${esc(ex.title)}</h2><span class="tag">≈ ${ex.minutes} min</span><span class="tag">quiz</span></div>
      ${ex.brief || ""}
      <form id="quiz" class="quiz">${ex.quiz.map((q, i) => `<fieldset class="qq" data-q="${i}"><legend>${i + 1}. ${q.q}</legend>
        ${q.options.map((o, j) => `<label class="opt"><input type="radio" name="q${i}" value="${j}"${saved[i] === j ? " checked" : ""}> <span>${o}</span></label>`).join("")}
        <p class="why" hidden></p></fieldset>`).join("")}
        <button class="btn primary" type="submit">Check answers</button>
      </form>
      <div class="status-card${passed ? " pass" : ""}" id="exStatus">${passed ? "<b>✓ Passed.</b>" : "<b>Not checked yet.</b> Answer every question, then press <b>Check answers</b>."}</div>
    </div>`;
    loadFile(S.unit + "-play", u.playground, "python", "playground.py");
  } else if (ex) {
    const idx = u.exercises.indexOf(ex) + 1;
    const passed = !!S.progress[ex.id];
    body = `<div class="prose">
      <div class="ex-head"><h2>${idx}. ${esc(ex.title)}</h2><span class="tag">≈ ${ex.minutes} min</span>${ex.live ? '<span class="tag live">needs your key</span>' : ""}</div>
      ${ex.brief}
      <div class="status-card${passed ? " pass" : ""}" id="exStatus">${passed ? "<b>✓ Passed.</b> You can still change the code and check again." : "<b>Not checked yet.</b> Press <b>Check</b> when you're ready. You can check as often as you like."}</div>
      <div class="row" style="display:flex;gap:8px;flex-wrap:wrap">
        <button class="btn" id="hintBtn" type="button">Stuck? Get a hint</button>
        ${S.settings.mentor ? '<button class="btn ghost" id="solBtn" type="button">Mentor: load reference solution</button>' : ""}
      </div>
      <div id="hint"></div>
    </div>`;
    loadFile(ex.id, CODE[ex.id].starter, ex.lang, ex.file || "exercise.py");
  } else if (S.step === "viva") {
    body = `<div class="prose"><h2>Viva prep</h2>
      <p>Every stage ends in a 10-minute viva. Using AI is allowed; not understanding the result isn't. Answer in your own words, then ask for feedback.</p>
      ${u.viva.map((q, i) => `<div class="viva-q"><p>${i + 1}. ${esc(q)}</p>
        <textarea id="viva-${S.unit}-${i}" aria-label="Your answer">${esc(store.get(`viva.${S.unit}.${i}`, ""))}</textarea>
        <div class="row"><button class="btn" type="button" data-viva="${i}">Get feedback</button><span class="verdict" id="verdict-${i}">${verdictHtml(store.get(`vivafb.${S.unit}`, {})[i])}</span></div></div>`).join("")}
    </div>`;
  } else if (S.step === "laptop") {
    body = `<div class="prose"><h2>On your laptop</h2>${u.laptop}</div>`;
  }
  $("#lesson").innerHTML = `<div class="eyebrow">${u.code} · ${esc(u.stage)} · ≈ ${u.minutes} min</div>
    <h1>${esc(u.title)}</h1><p class="goal">${esc(u.goal)}</p>${tabs}${body}`;
  $$("#lesson [data-step]").forEach((b) => b.onclick = () => { S.step = b.dataset.step; renderStep(); $("#lesson").scrollTop = 0; });
  const qf = $("#quiz"); if (qf) qf.onsubmit = (e) => { e.preventDefault(); checkQuiz(ex); };
  const hb = $("#hintBtn"); if (hb) hb.onclick = getHint;
  const sb = $("#solBtn"); if (sb) sb.onclick = () => loadSolution(ex, sb);
  $$("#lesson [data-viva]").forEach((b) => b.onclick = () => vivaFeedback(+b.dataset.viva));
  $$("#lesson textarea[id^=viva-]").forEach((t) => t.oninput = () => {
    const i = t.id.split("-").pop();
    store.set(`viva.${S.unit}.${i}`, t.value);
    sync.add({ ex: S.unit + "-viva", viva: { answers: { [i]: t.value } } });
  });
  $$("#lesson pre").forEach(addCopy);
  $$("#lesson [data-copy-ex]").forEach((b) => b.onclick = () => copyText(store.get("code." + b.dataset.copyEx, CODE[b.dataset.copyEx].starter), b));
  updateButtons();
}
function addCopy(pre) {
  if (pre.querySelector(".copy")) return;
  pre.style.position = "relative";
  const b = document.createElement("button");
  b.className = "btn ghost copy"; b.type = "button"; b.textContent = "Copy";
  b.style.cssText = "position:absolute;top:4px;right:4px;padding:2px 8px;font-size:11.5px";
  b.onclick = () => copyText(pre.querySelector("code").textContent, b);
  pre.appendChild(b);
}
function copyText(text, btn) {
  const done = () => { const o = btn.textContent; btn.textContent = "Copied"; setTimeout(() => btn.textContent = o, 1200); };
  if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => fallbackCopy(text, done));
  else fallbackCopy(text, done);
}
function fallbackCopy(text, done) {
  const t = document.createElement("textarea"); t.value = text; document.body.appendChild(t); t.select();
  let ok = false;
  try { ok = document.execCommand("copy"); } catch { /* ignore */ }
  t.remove();
  if (ok) return done();
  // Inside Apps Script the browser blocks copying from code: show the text selected, ready for Ctrl/Cmd+C.
  const d = $("#copyDlg"), box = $("#copyText");
  box.value = text; d.showModal(); box.focus(); box.select();
  box.onkeyup = (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "c") { $("#copyHint").textContent = "Copied."; setTimeout(() => d.close(), 500); } };
}

// ------------------------------------------------------------------ bottom panels
function renderPanelTabs() {
  const u = UNITS[S.unit];
  const tabs = [["out", "Output"], ["checks", "Checks"]];
  if (u.mcp) tabs.push(["insp", "Inspector"], ["ask", "Ask"], ["proto", "Protocol"]);
  if (u.streamlit) tabs.splice(0, 0, ["app", "App"]);
  if (S.appUnit !== S.unit) { S.appUnit = S.unit; const ap = $("#appPanel"); if (ap) ap.innerHTML = '<p class="empty">Press <b>Run</b> to start your app. It reruns top to bottom every time you interact with it, just like Streamlit.</p>'; }
  if (!tabs.find((t) => t[0] === S.panel)) S.panel = "out";
  $("#panelTabs").innerHTML = tabs.map(([id, l]) => `<button role="tab" type="button" data-panel="${id}" aria-selected="${S.panel === id}">${l}${id === "proto" ? '<span class="count" id="protoCount"></span>' : ""}</button>`).join("");
  $$("#panelTabs [data-panel]").forEach((b) => b.onclick = () => showPanel(b.dataset.panel));
  showPanel(S.panel);
}
function showPanel(id) {
  S.panel = id;
  $$("#panelTabs [data-panel]").forEach((b) => b.setAttribute("aria-selected", b.dataset.panel === id));
  $$("#panels > .panel").forEach((p) => p.hidden = p.dataset.panel !== id);
  if (id === "insp") renderInspector();
}

// ------------------------------------------------------------------ run / check
function updateButtons() {
  if (!S.unit || !cm) return;
  const ex = currentExercise();
  const can = S.pyReady && !S.busy;
  $("#runBtn").disabled = !can;
  $("#checkBtn").disabled = !can || !ex;
  $("#checkBtn").hidden = !ex;
  $("#runBtn").hidden = !!(ex && ex.lang && ex.lang !== "python");
  $("#stopBtn").disabled = !S.busy;
  $("#askBtn") && ($("#askBtn").disabled = !can || !S.servers.length);
}
function currentExercise() { const e = UNITS[S.unit].exercises.find((x) => x.id === S.step); return e && !e.quiz ? e : undefined; }
function checkQuiz(ex) {
  const answers = {}; let right = 0;
  ex.quiz.forEach((q, i) => {
    const pick = $(`#quiz input[name=q${i}]:checked`);
    const fs = $(`#quiz [data-q="${i}"]`); const why = fs.querySelector(".why");
    const val = pick ? +pick.value : null; answers[i] = val;
    const ok = val === q.answer; if (ok) right++;
    fs.classList.toggle("right", ok); fs.classList.toggle("wrong", val !== null && !ok);
    why.hidden = val === null;
    why.innerHTML = val === null ? "" : (ok ? "<b>Right.</b> " : "<b>Not quite.</b> ") + (q.why || "");
  });
  store.set("quiz." + ex.id, answers);
  const passed = right === ex.quiz.length;
  if (passed) { markPassed(ex.id); renderSide(); }
  const wrong = ex.quiz.map((q, i) => answers[i] === q.answer ? null : `Question ${i + 1}: ${strip(q.q).slice(0, 90)}`).filter(Boolean);
  sync.add({ ex: ex.id, quiz: { passed, right, total: ex.quiz.length, wrong, answers } });
  const card = $("#exStatus");
  card.className = "status-card" + (passed ? " pass" : "");
  card.innerHTML = passed ? `<b>✓ All ${right} right.</b>` : `<b>${right} of ${ex.quiz.length} right.</b> Read the notes under each answer, then try again.`;
}

async function runCode() {
  if (!S.pyReady || S.busy) return;
  const ex = currentExercise();
  if (ex && ex.lang && ex.lang !== "python") return checkCode();
  if (UNITS[S.unit].streamlit) return runApp({ reset: true });
  S.busy = true; updateButtons(); showPanel("out"); clearConsole();
  con(`▶ Running ${$("#fileName").textContent}\n`, "sys");
  const t0 = performance.now();
  try {
    const r = await py("run", { code: cm.getValue(), key: S.settings.key, fallback: S.settings.backup });
    S.servers = r.servers || [];
    if (ex && r.live > 0) markLive(ex.id);
    if (!r.ok) {
      const tip = tipFor(r.error, r.message);
      if (tip) con(`\nTip: ${tip}\n`, "tip");
    }
    con(`\n— finished in ${((performance.now() - t0) / 1000).toFixed(1)} s${r.live ? `, ${r.live} live call${r.live > 1 ? "s" : ""} to Gemini` : ""}\n`, "sys");
  } catch (e) { if (e.message !== "Stopped") con(`\n${e.message}\n`, "err"); }
  S.busy = false; updateButtons();
  if (UNITS[S.unit].mcp) renderInspector();
}

async function checkCode() {
  const ex = currentExercise();
  if (!ex || !S.pyReady || S.busy) return;
  S.busy = true; updateButtons(); showPanel("checks");
  $("#checksPanel").innerHTML = '<p class="empty">Checking…</p>';
  let res;
  try { res = await py("check", { code: cm.getValue(), check: CODE[ex.id].check, key: S.settings.key }); }
  catch (e) { res = [{ label: "The check could not run", pass: false, why: e.message }]; }
  if (ex.live && ex.id !== "lu14-3") res.push({ label: "You ran it live with your own key at least once", pass: !!S.live[ex.id],
    why: S.live[ex.id] ? "" : S.settings.key ? "Press Run once so the program talks to the real model." : "Add your Gemini key in Settings, then press Run." });
  S.busy = false; updateButtons();
  const fails = res.filter((r) => r.pass === false);
  S.lastFails = fails;
  const passed = res.length > 0 && fails.length === 0;
  if (passed) markPassed(ex.id);
  sync.add({ ex: ex.id, check: { passed, total: res.length, failing: fails.map((f) => f.label) } });
  $("#checksPanel").innerHTML = `<p class="summary ${passed ? "pass" : "fail"}">${passed ? `All ${res.length} checks pass.` : `${res.length - fails.length} of ${res.length} checks pass.`}</p>
    <ul class="checks">${res.map((r) => `<li class="${r.pass ? "p" : "f"}"><span class="icon">${r.pass ? "✓" : "✕"}</span><span>${esc(r.label)}${r.why ? `<span class="why">${esc(r.why)}</span>` : ""}</span></li>`).join("")}</ul>`;
  const card = $("#exStatus");
  if (card) {
    card.className = "status-card" + (passed ? " pass" : "");
    card.innerHTML = passed ? "<b>✓ Passed.</b> Move on to the next step, or try the viva questions." : `<b>${fails.length} check${fails.length > 1 ? "s" : ""} to fix.</b> Each one in the Checks tab says what to change.`;
  }
  if (passed) { renderSide(); $$("#lesson [data-step]").forEach((b) => { if (b.dataset.step === ex.id && !b.querySelector(".mark.done")) { const m = b.querySelector(".mark"); m.classList.add("done"); m.textContent = "✓"; } }); }
}

// ------------------------------------------------------------------ Streamlit: the App tab
function mdLite(t) {
  let h = esc(t);
  h = h.replace(/\[([^\]]+)\]\((https?:[^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noopener">$1</a>');
  h = h.replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>").replace(/`([^`]+)`/g, "<code>$1</code>");
  h = h.replace(/^### (.*)$/gm, "<h4>$1</h4>").replace(/^## (.*)$/gm, "<h3>$1</h3>").replace(/^# (.*)$/gm, "<h2>$1</h2>");
  h = h.replace(/^- (.*)$/gm, "• $1");
  return h.replace(/\n/g, "<br>");
}
function stEl(e) {
  switch (e.type) {
    case "title": return `<h1 class="st-title">${esc(e.text)}</h1>`;
    case "header": return `<h2 class="st-h">${esc(e.text)}</h2>`;
    case "subheader": return `<h3 class="st-h">${esc(e.text)}</h3>`;
    case "markdown": return `<div class="st-md">${mdLite(e.text)}</div>`;
    case "text": return `<pre class="st-text">${esc(e.text)}</pre>`;
    case "caption": return `<div class="st-caption">${mdLite(e.text)}</div>`;
    case "code": return `<pre class="st-code">${esc(e.text)}</pre>`;
    case "divider": return "<hr>";
    case "alert": return `<div class="st-alert ${esc(e.level)}">${mdLite(e.text)}</div>`;
    case "chat": return `<div class="st-chat ${e.role === "user" ? "user" : "bot"}"><span class="av" aria-hidden="true">${e.role === "user" ? "You" : "AI"}</span><div>${e.children.map(stEl).join("")}</div></div>`;
    case "text_input": return `<label class="st-field">${esc(e.label)}<input data-widget="${esc(e.key)}" type="${e.password ? "password" : "text"}" value="${esc(e.value)}" placeholder="${esc(e.placeholder)}"></label>`;
    case "text_area": return `<label class="st-field">${esc(e.label)}<textarea data-widget="${esc(e.key)}">${esc(e.value)}</textarea></label>`;
    case "button": return `<button class="btn" type="button" data-click="${esc(e.key)}">${esc(e.label)}</button>`;
    default: return "";
  }
}
async function runApp(event) {
  if (!S.pyReady || S.busy) return;
  const ex = UNITS[S.unit].exercises.find((x) => x.id === S.step);
  S.busy = true; updateButtons(); showPanel("app");
  if (event.reset) { clearConsole(); con(`▶ streamlit run ${$("#fileName").textContent}\n`, "sys"); }
  const box = $("#appPanel");
  box.classList.add("running");
  try {
    const r = await py("st", { code: cm.getValue(), key: S.settings.key, fallback: S.settings.backup, event });
    if (ex && r.live > 0) markLive(ex.id);
    box.innerHTML = `<div class="st-frame"><div class="st-bar"><span>localhost:8501</span><button class="btn ghost" type="button" id="stRerun">Rerun</button><button class="btn ghost" type="button" id="stReset">Restart app</button></div>
      <div class="st-body">${r.sidebar.length ? `<aside class="st-side">${r.sidebar.map(stEl).join("")}</aside>` : ""}<div class="st-main">${r.elements.map(stEl).join("") || '<p class="empty">Your app drew nothing yet.</p>'}</div></div>
      ${r.chat ? `<form class="st-chatin" id="stChatForm"><input id="stChat" placeholder="${esc(r.chat.placeholder)}" aria-label="Chat input" autocomplete="off"><button class="btn primary" type="submit">Send</button></form>` : ""}</div>`;
    if (r.error) { const tip = tipFor(r.error.split(":")[0], r.error); if (tip) con(`\nTip: ${tip}\n`, "tip"); }
    con(`— finished a rerun${event.chat ? " (chat message)" : event.reset ? " (fresh start)" : ""}${r.live ? `, ${r.live} live call${r.live > 1 ? "s" : ""} to Gemini` : ""}\n`, "sys");
    $("#stRerun").onclick = () => runApp({});
    $("#stReset").onclick = () => runApp({ reset: true });
    const f = $("#stChatForm");
    if (f) { f.onsubmit = (e) => { e.preventDefault(); const v = $("#stChat").value.trim(); if (v) runApp({ chat: v }); }; if (!event.reset) $("#stChat").focus(); }
    $$("#appPanel [data-click]").forEach((b) => b.onclick = () => runApp({ click: b.dataset.click }));
    $$("#appPanel [data-widget]").forEach((i) => { i.onchange = () => runApp({ widget: i.dataset.widget, value: i.value }); });
    const body = $("#appPanel .st-main"); if (body) body.scrollTop = body.scrollHeight;
  } catch (e) { con(`\n${e.message}\n`, "err"); }
  box.classList.remove("running");
  S.busy = false; updateButtons();
}

// ------------------------------------------------------------------ MCP: inspector, ask, protocol
let protoCount = 0;
function onEvent(kind, data) {
  if (kind === "rpc") addRpc(data);
  else if (kind === "host") addBubble("sys", data.text);
  else if (kind === "answer") addBubble("bot", data.text);
}
function addRpc({ dir, msg }) {
  const box = $("#protoList");
  if (!box) return;
  const method = msg.method || (msg.error ? "error" : "result");
  const isErr = !!(msg.error || (msg.result && msg.result.isError));
  let gist = "";
  if (msg.params && msg.params.name) gist = msg.params.name + (msg.params.arguments ? " " + JSON.stringify(msg.params.arguments) : "");
  else if (msg.params && msg.params.uri) gist = msg.params.uri;
  else if (msg.result && msg.result.tools) gist = msg.result.tools.map((t) => t.name).join(", ");
  else if (msg.result && msg.result.content) gist = msg.result.content.map((c) => c.text).join(" ").slice(0, 90);
  const d = document.createElement("details");
  d.className = "rpc";
  d.innerHTML = `<summary><span class="dir">${esc(dir)}</span><span class="m${isErr ? " iserr" : ""}">${esc(method)}${msg.id ? " #" + msg.id : ""}</span><span>${esc(gist)}</span></summary><pre>${esc(JSON.stringify(msg, null, 2))}</pre>`;
  box.appendChild(d);
  $("#protoEmpty") && ($("#protoEmpty").hidden = true);
  protoCount++; const c = $("#protoCount"); if (c) c.textContent = protoCount;
  if (S.panel === "proto") { const p = $("#panels"); p.scrollTop = p.scrollHeight; }
}
async function renderInspector() {
  const p = $("#inspPanel");
  if (!p || S.panel !== "insp") return;
  if (!S.servers.length) { p.innerHTML = '<p class="empty">No server running. Press <b>Run</b> on a file that calls <code>mcp.run()</code>.</p>'; return; }
  p.innerHTML = '<p class="empty">Connecting…</p>';
  try {
    await py("inspect", { method: "initialize", params: { protocolVersion: "2025-11-25", capabilities: {}, clientInfo: { name: "inspector", version: "1" } } });
    const tools = (await py("inspect", { method: "tools/list" })).result?.tools || [];
    const res = (await py("inspect", { method: "resources/list" })).result?.resources || [];
    const tpl = (await py("inspect", { method: "resources/templates/list" })).result?.resourceTemplates || [];
    const prompts = (await py("inspect", { method: "prompts/list" })).result?.prompts || [];
    const argInputs = (kind, name, props) => Object.keys(props).map((k) => `<input data-${kind}="${esc(name)}" data-arg="${esc(k)}" placeholder="${esc(k)}${props[k].type ? " (" + props[k].type + ")" : ""}" aria-label="${esc(k)}">`).join("");
    p.innerHTML = `<p class="small">Server <b>${esc(S.servers[S.servers.length - 1].name)}</b>. You are the host here: call things by hand and read exactly what comes back.</p>
      <div class="insp-sec"><h4>Tools · ${tools.length}</h4>${tools.map((t) => `<div class="icard"><div class="name">${esc(t.name)}${t.annotations?.readOnlyHint ? '<span class="badge">read-only</span>' : ""}</div><div class="desc">${esc(t.description || "(no description: the model has nothing to go on)")}</div>
        <div class="row">${argInputs("tool", t.name, t.inputSchema?.properties || {})}<button class="btn" type="button" data-call="${esc(t.name)}">Call</button></div><pre hidden></pre></div>`).join("") || '<p class="empty">None.</p>'}</div>
      <div class="insp-sec"><h4>Resources · ${res.length + tpl.length}</h4>${res.map((r) => `<div class="icard"><div class="name">${esc(r.uri)}</div><div class="desc">${esc(r.description)}</div><div class="row"><button class="btn" type="button" data-read="${esc(r.uri)}">Read</button></div><pre hidden></pre></div>`).join("")}${tpl.map((r) => `<div class="icard"><div class="name">${esc(r.uriTemplate)}</div><div class="desc">${esc(r.description)}</div><div class="row"><input data-tpl="${esc(r.uriTemplate)}" value="${esc(r.uriTemplate)}" aria-label="URI"><button class="btn" type="button" data-readtpl>Read</button></div><pre hidden></pre></div>`).join("") || (res.length ? "" : '<p class="empty">None.</p>')}</div>
      <div class="insp-sec"><h4>Prompts · ${prompts.length}</h4>${prompts.map((pr) => `<div class="icard"><div class="name">${esc(pr.name)}</div><div class="desc">${esc(pr.description)}</div><div class="row">${argInputs("prompt", pr.name, Object.fromEntries((pr.arguments || []).map((a) => [a.name, {}])))}<button class="btn" type="button" data-get="${esc(pr.name)}">Get</button></div><pre hidden></pre></div>`).join("") || '<p class="empty">None.</p>'}</div>`;
    const show = (btn, obj) => { const pre = btn.closest(".icard").querySelector("pre"); pre.hidden = false; pre.textContent = JSON.stringify(obj, null, 2); };
    const args = (kind, name, card) => Object.fromEntries($$(`input[data-${kind}]`, card).map((i) => [i.dataset.arg, coerce(i.value)]));
    $$("[data-call]", p).forEach((b) => b.onclick = async () => show(b, (await py("inspect", { method: "tools/call", params: { name: b.dataset.call, arguments: args("tool", b.dataset.call, b.closest(".icard")) } })).result));
    $$("[data-read]", p).forEach((b) => b.onclick = async () => { const r = await py("inspect", { method: "resources/read", params: { uri: b.dataset.read } }); show(b, r.result || r.error); });
    $$("[data-readtpl]", p).forEach((b) => b.onclick = async () => { const uri = b.closest(".icard").querySelector("input").value; const r = await py("inspect", { method: "resources/read", params: { uri } }); show(b, r.result || r.error); });
    $$("[data-get]", p).forEach((b) => b.onclick = async () => { const r = await py("inspect", { method: "prompts/get", params: { name: b.dataset.get, arguments: args("prompt", b.dataset.get, b.closest(".icard")) } }); show(b, r.result || r.error); });
  } catch (e) { p.innerHTML = `<p class="empty">${esc(e.message)}</p>`; }
}
function coerce(v) { if (/^-?\d+(\.\d+)?$/.test(v.trim())) return Number(v); return v; }
function addBubble(kind, text) {
  const chat = $("#chat"); if (!chat) return;
  const b = document.createElement("div"); b.className = "bubble " + kind; b.textContent = text; chat.appendChild(b);
  const box = $("#panels"); box.scrollTop = box.scrollHeight;
}
async function askHost(q) {
  q = (q || $("#askInput").value).trim();
  if (!q || S.busy) return;
  if (!S.settings.key) { addBubble("sys", "Add your Gemini key in Settings first: the host's model needs it."); return; }
  if (!S.servers.length) { addBubble("sys", "Press Run first so your server is running."); return; }
  $("#askInput").value = "";
  addBubble("user", q);
  S.busy = true; updateButtons();
  try { await py("ask", { q, model: S.settings.model || DEFAULT_MODEL, key: S.settings.key, fallback: S.settings.backup }); }
  catch (e) { addBubble("sys", "The host stopped: " + e.message); const tip = tipFor("", e.message); if (tip) addBubble("sys", "Tip: " + tip); }
  S.busy = false; updateButtons();
}

// ------------------------------------------------------------------ AI helper (hints, viva)
async function gemini(body) {
  const key = S.settings.key;
  if (!key) throw new Error("Add your Gemini key in Settings to use the helper.");
  const models = [S.settings.model || DEFAULT_MODEL, S.settings.model || DEFAULT_MODEL, S.settings.backup].filter(Boolean);
  let r, data;
  for (let i = 0; i < models.length; i++) {
    r = await fetch(`${API}models/${encodeURIComponent(models[i])}:generateContent`, {
      method: "POST", headers: { "Content-Type": "application/json", "x-goog-api-key": key }, body: JSON.stringify(body) });
    data = await r.json().catch(() => ({}));
    if (![429, 500, 502, 503, 504].includes(r.status)) break;
    await new Promise((res) => setTimeout(res, 1500 * (i + 1)));
  }
  if (!r.ok) throw new Error(r.status === 503 ? "Gemini is busy right now. Try again in a minute." : (data.error && data.error.message) || `HTTP ${r.status}`);
  return (data.candidates?.[0]?.content?.parts || []).filter((p) => p.text && !p.thought).map((p) => p.text).join("");
}
function verdictHtml(fb) {
  if (!fb || !fb.verdict) return "";
  const cls = fb.verdict === "Strong" ? "strong" : fb.verdict === "Partly there" ? "partly" : "missing";
  return `<b class="${cls}">${esc(fb.verdict)}.</b> ${esc(fb.feedback)}`;
}
async function loadSolution(ex, btn) {
  if (!SERVER) { cm.setValue(CODE[ex.id].solution); return; }
  const label = btn.textContent; btn.disabled = true; btn.textContent = "Loading the reference solution…";
  try { cm.setValue(await remote("getSolution", ex.id)); }
  catch (e) { $("#hint").className = "hintbox"; $("#hint").textContent = e.message; }
  btn.disabled = false; btn.textContent = label;
}
function strip(html) { const d = document.createElement("div"); d.innerHTML = html; return d.textContent.replace(/\s+/g, " ").trim(); }
async function getHint() {
  const ex = currentExercise(); const box = $("#hint");
  box.className = "hintbox loading"; box.textContent = "Thinking about your code…";
  const fails = S.lastFails.map((f) => `- ${f.label}: ${f.why}`).join("\n") || "(not checked yet)";
  const out = $("#out").textContent.slice(-1500);
  try {
    const text = await gemini({
      systemInstruction: { parts: [{ text: "You are a patient programming tutor in a self-paced AI workshop for undergraduate computer science students in India. Give ONE hint of at most 60 words that points the student to their next step. Never write the corrected code or the full solution; you may quote at most one short line of the student's own code. Plain text, no markdown headings." }] },
      contents: [{ role: "user", parts: [{ text: `EXERCISE: ${UNITS[S.unit].code} · ${ex.title}\n${strip(ex.brief)}\n\nSTUDENT CODE:\n${cm.getValue()}\n\nLAST OUTPUT:\n${out}\n\nFAILING CHECKS:\n${fails}` }] }],
      generationConfig: { temperature: 0.3, maxOutputTokens: 400 } });
    box.className = "hintbox"; box.textContent = text || "No hint came back. Try again.";
  } catch (e) { box.className = "hintbox"; box.textContent = e.message; }
}
async function vivaFeedback(i) {
  const u = UNITS[S.unit]; const q = u.viva[i]; const a = $(`#viva-${S.unit}-${i}`).value.trim(); const v = $(`#verdict-${i}`);
  if (a.length < 20) { v.textContent = "Write a few sentences first."; return; }
  v.textContent = "Reading your answer…";
  try {
    const text = await gemini({
      systemInstruction: { parts: [{ text: `You are the examiner in a 10-minute viva for the unit "${u.title}" of an undergraduate AI-skills workshop. Judge whether the student's answer shows real understanding. Do not give a full model answer; name what is missing or wrong in at most two sentences.` }] },
      contents: [{ role: "user", parts: [{ text: `QUESTION: ${q}\n\nSTUDENT ANSWER: ${a}` }] }],
      generationConfig: { temperature: 0.2, responseMimeType: "application/json", responseJsonSchema: { type: "object", properties: { verdict: { type: "string", enum: ["Strong", "Partly there", "Missing the point"] }, feedback: { type: "string" } }, required: ["verdict", "feedback"] } } });
    const j = JSON.parse(text);
    const fb = { verdict: j.verdict, feedback: j.feedback };
    v.innerHTML = verdictHtml(fb);
    const all = store.get(`vivafb.${S.unit}`, {}); all[i] = fb; store.set(`vivafb.${S.unit}`, all);
    sync.add({ ex: S.unit + "-viva", viva: { answers: { [i]: a }, feedback: { [i]: fb } } });
  } catch (e) { v.textContent = e.message; }
}

// ------------------------------------------------------------------ settings
function renderKeyChip() {
  const c = $("#keyChip");
  c.className = "chip " + (S.settings.key ? "ok" : "warn");
  c.innerHTML = `<span class="dot"></span><span class="lbl">${S.settings.key ? "Gemini key set" : "No Gemini key"}</span>`;
}
function openSettings(msg) {
  $("#setKey").value = S.settings.key; $("#setRemember").checked = S.settings.remember;
  $("#setMentor").checked = S.settings.mentor;
  const signedIn = SERVER && !!S.me;
  $("#accountField").hidden = !signedIn;
  $("#mentorField").hidden = signedIn && !S.me.isMentor;
  $("#clearProgress").hidden = SERVER;
  if (signedIn) {
    const sel = $("#setCampus");
    sel.innerHTML = '<option value="">Pick your campus</option>' + S.me.campuses.map((c) => `<option>${esc(c)}</option>`).join("");
    if (S.me.campus && !S.me.campuses.includes(S.me.campus)) sel.add(new Option(S.me.campus, S.me.campus));
    sel.value = S.me.campus || "";
    $("#accountHelp").textContent = `Signed in as ${S.me.email}. Your progress saves to your Kalvium account; your Gemini key stays in this browser.` +
      (S.me.campuses.length ? "" : " (The campus list is empty: ask your mentor to add campuses to the lab's Sheet.)");
    $("#campusMsg").textContent = typeof msg === "string" ? msg : "";
    $("#mentorHelp").textContent = "Only mentors see this option. Reference solutions come from the server and are never part of the student page.";
  }
  const sel = $("#setModel");
  if (![...sel.options].some((o) => o.value === S.settings.model)) sel.add(new Option(S.settings.model, S.settings.model));
  sel.value = S.settings.model;
  const bk = $("#setBackup");
  if (![...bk.options].some((o) => o.value === S.settings.backup)) bk.add(new Option(S.settings.backup, S.settings.backup));
  bk.value = S.settings.backup;
  $("#keyTest").textContent = "";
  $("#settings").showModal();
}
async function testKey() {
  const key = $("#setKey").value.trim(); const out = $("#keyTest");
  if (!key) { out.textContent = "Paste a key first."; return; }
  out.textContent = "Asking Google which models this key can use…";
  try {
    const r = await fetch(`${API}models?pageSize=200`, { headers: { "x-goog-api-key": key } });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error?.message || `HTTP ${r.status}`);
    const names = (d.models || []).filter((m) => (m.supportedGenerationMethods || []).includes("generateContent")).map((m) => m.name.replace("models/", ""))
      .filter((n) => /^gemini/.test(n)).sort((a, b) => (/flash/.test(b) - /flash/.test(a)) || b.localeCompare(a));
    const sel = $("#setModel"); const cur = sel.value; sel.innerHTML = "";
    names.forEach((n) => sel.add(new Option(n, n)));
    sel.value = names.includes(cur) ? cur : (names.includes(DEFAULT_MODEL) ? DEFAULT_MODEL : names[0]);
    const bk = $("#setBackup"); const curB = bk.value; bk.innerHTML = "";
    names.forEach((n) => bk.add(new Option(n, n)));
    bk.value = names.includes(curB) ? curB : (names.find((n) => n !== sel.value && /flash/.test(n)) || names[0]);
    out.innerHTML = `<span style="color:var(--pass)">✓ Key works.</span> ${names.length} models available${names.includes(DEFAULT_MODEL) ? `, including ${DEFAULT_MODEL}, which the exercises use` : `. <b>${DEFAULT_MODEL} is not among them</b>: change MODEL in the exercises to one listed here`}.`;
  } catch (e) { out.innerHTML = `<span style="color:var(--fail)">✕ ${esc(e.message)}</span>`; }
}
async function saveSettingsFromDialog() {
  if (SERVER && S.me) {
    const campus = $("#setCampus").value;
    if (campus && campus !== S.me.campus) {
      $("#campusMsg").textContent = "Saving your campus…";
      try { await remote("setCampus", campus); S.me.campus = campus; sync.render(); }
      catch (e) { $("#campusMsg").textContent = "Couldn't save your campus: " + e.message; return false; }
    }
  }
  S.settings.key = $("#setKey").value.trim();
  S.settings.remember = $("#setRemember").checked;
  S.settings.model = $("#setModel").value || DEFAULT_MODEL;
  S.settings.backup = $("#setBackup").value || BACKUP_MODEL;
  const mentorChanged = S.settings.mentor !== $("#setMentor").checked;
  S.settings.mentor = $("#setMentor").checked;
  saveSettings(); renderKeyChip();
  if (mentorChanged) renderStep();
  return true;
}

// ------------------------------------------------------------------ layout: resizable, hideable panes
function applyLayout() {
  const L = S.layout, root = document.documentElement.style;
  root.setProperty("--side-w", L.hideSide ? "0px" : L.side + "px");
  root.setProperty("--lesson-w", L.hideLesson ? "0%" : L.lesson + "%");
  root.setProperty("--editor-h", L.editor + "%");
  document.body.classList.toggle("hide-side", L.hideSide);
  document.body.classList.toggle("hide-lesson", L.hideLesson);
  $("#toggleSide").setAttribute("aria-pressed", String(!L.hideSide));
  $("#toggleLesson").setAttribute("aria-pressed", String(!L.hideLesson));
  $("#toggleLesson").textContent = L.hideLesson ? "Show lesson" : "Hide lesson";
  if (cm) setTimeout(() => cm.refresh(), 0);
  store.set("layout", L);
}
function makeGutter(el, opts) {
  const set = (clientPos) => {
    const box = opts.box().getBoundingClientRect();
    let v = opts.vertical ? (clientPos - box.top) / box.height * 100 : opts.px ? clientPos - box.left : (clientPos - box.left) / box.width * 100;
    v = Math.max(opts.min, Math.min(opts.max, v));
    S.layout[opts.key] = Math.round(v * 10) / 10;
    applyLayout();
  };
  el.addEventListener("pointerdown", (e) => {
    e.preventDefault(); el.setPointerCapture(e.pointerId); document.body.classList.add("dragging");
    const move = (ev) => set(opts.vertical ? ev.clientY : ev.clientX);
    const up = () => { el.removeEventListener("pointermove", move); el.removeEventListener("pointerup", up); document.body.classList.remove("dragging"); };
    el.addEventListener("pointermove", move); el.addEventListener("pointerup", up);
  });
  el.addEventListener("keydown", (e) => {
    const step = opts.px ? 16 : 2;
    const dec = opts.vertical ? "ArrowUp" : "ArrowLeft", inc = opts.vertical ? "ArrowDown" : "ArrowRight";
    if (e.key !== dec && e.key !== inc) return;
    e.preventDefault();
    S.layout[opts.key] = Math.max(opts.min, Math.min(opts.max, S.layout[opts.key] + (e.key === inc ? step : -step)));
    applyLayout();
  });
  el.addEventListener("dblclick", () => { S.layout[opts.key] = opts.reset; applyLayout(); });
}
function initLayout() {
  makeGutter($("#gutterSide"), { key: "side", px: true, min: 160, max: 380, reset: 236, box: () => $(".main") });
  makeGutter($("#gutterLesson"), { key: "lesson", min: 22, max: 70, reset: 42, box: () => $(".unit") });
  makeGutter($("#gutterEditor"), { key: "editor", vertical: true, min: 20, max: 85, reset: 55, box: () => $(".bench-body") });
  $("#toggleSide").onclick = () => { S.layout.hideSide = !S.layout.hideSide; applyLayout(); };
  $("#toggleLesson").onclick = () => { S.layout.hideLesson = !S.layout.hideLesson; applyLayout(); };
  applyLayout();
}

// ------------------------------------------------------------------ boot
let resetArmed = null;
async function signIn() {
  $("#lesson").innerHTML = '<p class="empty">Signing you in…</p>';
  for (;;) {
    try { return await remote("getBootstrap"); }
    catch (e) {
      $("#lesson").innerHTML = `<div class="prose"><h2>Couldn't reach the lab's server</h2><p>${esc(e.message)}</p><p>Check your internet connection, then try again. If it keeps failing, tell your mentor.</p><button class="btn primary" id="retrySignIn" type="button">Try again</button></div>`;
      await new Promise((res) => { $("#retrySignIn").onclick = res; });
      $("#lesson").innerHTML = '<p class="empty">Signing you in…</p>';
    }
  }
}
async function boot() {
  let boot = null;
  if (SERVER) {
    startWorker(); // Python downloads while we sign in
    boot = await signIn();
    S.me = { email: boot.email, isMentor: !!boot.isMentor, campus: boot.campus || "", campuses: boot.campuses || [], dashboardUrl: boot.dashboardUrl || "", sheetUrl: boot.sheetUrl || "" };
    PREFIX = "aiwl." + S.me.email + ".";
    $("#userChip").hidden = false;
    $("#userChip").onclick = openSettings;
    if (S.me.dashboardUrl) { const d = $("#dashLink"); d.href = S.me.dashboardUrl; d.hidden = false; }
  }
  loadState();
  sync.init();
  if (boot) mergeServerRows(boot.rows);
  initEditor();
  initLayout();
  renderKeyChip();
  $("#runBtn").onclick = runCode;
  $("#checkBtn").onclick = checkCode;
  $("#stopBtn").onclick = stopPython;
  $("#resetBtn").onclick = (e) => {
    const b = e.currentTarget;
    if (resetArmed) { clearTimeout(resetArmed); resetArmed = null; b.textContent = "Reset code";
      const ex = currentExercise(); const u = UNITS[S.unit];
      cm.setValue(ex ? CODE[ex.id].starter : u.playground); return; }
    b.textContent = "Click again to reset"; resetArmed = setTimeout(() => { b.textContent = "Reset code"; resetArmed = null; }, 3000);
  };
  $("#settingsBtn").onclick = openSettings;
  $("#keyChip").onclick = openSettings;
  $("#testKeyBtn").onclick = testKey;
  $("#saveSettings").onclick = async () => { if (await saveSettingsFromDialog()) $("#settings").close(); };
  $("#cancelSettings").onclick = () => $("#settings").close();
  $("#clearProgress").onclick = (e) => {
    const b = e.currentTarget;
    if (b.dataset.armed) { S.progress = {}; S.live = {}; store.set("progress", {}); store.set("live", {}); b.textContent = "Progress cleared"; delete b.dataset.armed; renderUnit(); return; }
    b.dataset.armed = "1"; b.textContent = "Click again to clear";
  };
  $("#askBtn").onclick = () => askHost();
  $("#askInput").onkeydown = (e) => { if (e.key === "Enter") askHost(); };
  $$("#suggest button").forEach((b) => b.onclick = () => askHost(b.textContent));
  $("#clearProto").onclick = () => { $("#protoList").textContent = ""; protoCount = 0; const c = $("#protoCount"); if (c) c.textContent = ""; $("#protoEmpty").hidden = false; };
  renderUnit();
  if (!worker) startWorker();
  if (SERVER && !S.me.campus) openSettings("Pick your campus once. Mentors use it to see how each campus is doing.");
}
document.addEventListener("DOMContentLoaded", boot);
