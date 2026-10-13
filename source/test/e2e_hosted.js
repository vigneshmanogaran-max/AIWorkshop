// End-to-end test of the hosted lab, without Google.
// The top page plays Apps Script: it runs the real Code.gs (with test/apps_mock.js)
// and serves google.script.run calls from the lab, which runs in a sandboxed,
// cross-origin iframe like the real HtmlService frame. Python is replaced by a
// fake worker (checks pass when the code contains "# PASS"), so this tests the
// sign-in, saving, mentor gating and dashboard, not the exercises themselves
// (test/e2e_units.js does those).
// Usage: python3 build.py && node test/e2e_hosted.js
const { chromium } = require("playwright");
const fs = require("fs"), http = require("http"), path = require("path");
const AS = path.join(__dirname, "../dist/apps-script/");
const CM = path.join(__dirname, "node_modules/codemirror");

const BRIDGE = `<script>(function(){
  let seq = 0; const waiting = new Map();
  addEventListener("message", (e) => { const m = e.data; if (!m || !m.__gsr) return; const w = waiting.get(m.id); if (!w) return; waiting.delete(m.id); m.ok ? w.ok(m.value) : w.fail(new Error(m.error)); });
  function runner(ok, fail) { return new Proxy({}, { get(_, k) {
    if (k === "withSuccessHandler") return (f) => runner(f, fail);
    if (k === "withFailureHandler") return (f) => runner(ok, f);
    return (...args) => { const id = ++seq; waiting.set(id, { ok: ok || (() => {}), fail: fail || (() => {}) }); parent.postMessage({ __gsr: 1, id, fn: k, args: JSON.parse(JSON.stringify(args)) }, "*"); };
  } }); }
  window.google = { script: { run: runner() } };
  // Stand-in for the Python worker.
  window.Worker = class { constructor() { setTimeout(() => this.onmessage && this.onmessage({ data: { type: "ready" } }), 50); }
    postMessage(m) { setTimeout(() => {
      let result;
      if (m.cmd === "run") result = { ok: true, live: /generate_content/.test(m.code) ? 1 : 0, servers: [] };
      else if (m.cmd === "check") result = /# PASS/.test(m.code) ? [{ label: "Prints the reply", pass: true }, { label: "Uses the client", pass: true }] : [{ label: "Prints the reply", pass: true }, { label: "Uses the client", pass: false, why: "Create genai.Client()" }];
      this.onmessage({ data: { type: "done", id: m.id, result } });
    }, 30); }
    terminate() {} };
})();</script>`;

const OUTER = `<!doctype html><html><body style="margin:0">
<script src="/apps_mock.js"></script>
<script>
  window.SRC = ${JSON.stringify(["Code.gs", "Catalog.gs", "Solutions.gs"].map((f) => fs.readFileSync(AS + f, "utf8")))};
  window.G = makeAppsScript({ owner: "vignesh.manogaran@kalvium.com" });
  window.SV = loadServer(SRC, G);
  SV.setup(); ["SRM AP", "LPU", "KARE"].forEach((c) => G.ss.getSheetByName("Campuses").appendRow([c]));
  window.FAIL_NEXT = 0; window.CALLS = [];
  const hasDate = (v) => v instanceof Date || (v && typeof v === "object" && Object.values(v).some(hasDate));
  addEventListener("message", (e) => {
    const m = e.data; if (!m || !m.__gsr) return;
    CALLS.push(m.fn);
    setTimeout(() => {
      let reply;
      if (FAIL_NEXT > 0) { FAIL_NEXT--; reply = { ok: false, error: "NetworkError: Connection failure due to HTTP 0" }; }
      else try { const v = SV[m.fn](...m.args); if (hasDate(v)) throw new Error("returned a Date: google.script.run would turn this into null"); reply = { ok: true, value: JSON.parse(JSON.stringify(v ?? null)) }; }
      catch (err) { reply = { ok: false, error: err.message }; }
      e.source.postMessage(Object.assign({ __gsr: 1, id: m.id }, reply), "*");
    }, 120);
  });
  window.openAs = (email, page) => { G.state.active = email; const f = document.getElementById("f"); f.src = "http://127.0.0.1:8766/" + (page || "inner.html") + "?t=" + Date.now(); };
</script>
<iframe id="f" style="width:100%;height:880px;border:0"
  sandbox="allow-downloads allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-same-origin allow-scripts allow-top-navigation-by-user-activation"></iframe>
</body></html>`;

function serve(port, files) {
  return new Promise((res) => {
    const s = http.createServer((req, rsp) => {
      const p = req.url.split("?")[0].slice(1);
      if (!(p in files)) { rsp.writeHead(404); return rsp.end(); }
      rsp.writeHead(200, { "content-type": p.endsWith(".js") ? "text/javascript" : "text/html" }); rsp.end(files[p]);
    }).listen(port, () => res(s));
  });
}

(async () => {
  const index = fs.readFileSync(AS + "Index.html", "utf8");
  const dash = fs.readFileSync(AS + "Dashboard.html", "utf8");
  const s1 = await serve(8765, { "outer.html": OUTER, "apps_mock.js": fs.readFileSync(path.join(__dirname, "apps_mock.js"), "utf8") });
  const s2 = await serve(8766, { "inner.html": index.replace("<head>", "<head>" + BRIDGE), "dash.html": dash.replace("<head>", "<head>" + BRIDGE) });
  const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium-1194/chrome-linux/chrome" }).catch(() => chromium.launch());
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.route(/cdnjs\.cloudflare\.com\/ajax\/libs\/codemirror\/5\.65\.16\/(.*)/, (r) => {
    const p = new URL(r.request().url()).pathname.split("/5.65.16/")[1].replace(".min", "");
    const f = p.startsWith("codemirror.") ? path.join(CM, "lib", p) : path.join(CM, p);
    r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith(".css") ? "text/css" : "text/javascript" });
  });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.route(/generativelanguage\.googleapis\.com/, (r) => r.fulfill({ contentType: "application/json", headers: { "access-control-allow-origin": "*" },
    body: JSON.stringify({ candidates: [{ content: { parts: [{ text: JSON.stringify({ verdict: "Partly there", feedback: "Say what it costs." }) }] } }] }) }));
  const page = await ctx.newPage();
  const errs = []; page.on("pageerror", (e) => errs.push(e.message));
  page.on("console", (m) => { if (m.type() === "error" && !/fonts|ERR_FAILED/.test(m.text())) errs.push(m.text()); });
  let bad = 0, n = 0;
  const ok = (c, what) => { n++; if (!c) bad++; console.log(c ? "ok  " : "FAIL", what); };
  const F = () => page.frame({ url: /127\.0\.0\.1:8766/ });
  const ready = async () => { await page.waitForTimeout(400); await F().waitForFunction(() => document.querySelector("#pyStatus") && document.querySelector("#pyStatus").textContent.includes("Python ready") && typeof cm !== "undefined" && cm, null, { timeout: 20000 }).catch(() => {}); await page.waitForTimeout(300); };
  const sheet = (tab) => page.evaluate((t) => G.ss.getSheetByName(t).data, tab);
  const saved = async () => { await page.waitForTimeout(150); return F().waitForFunction(() => /· Saved/.test(document.querySelector("#userChip").textContent) && !sync.queue.length, null, { timeout: 15000 }).then(() => true, () => false); };

  await page.goto("http://localhost:8765/outer.html");
  // ---- student, first visit
  await page.evaluate(() => openAs("student1@kalvium.com"));
  await ready();
  let f = F();
  ok(await f.isVisible("#settings[open]"), "first visit opens Settings to pick a campus");
  ok(await f.isHidden("#mentorField") && await f.isHidden("#clearProgress"), "a student sees no mentor option and no 'clear progress'");
  ok((await f.textContent("#accountHelp")).includes("student1@kalvium.com"), "Settings shows who is signed in");
  ok(await f.isHidden("#dashLink"), "a student sees no dashboard link");
  await f.selectOption("#setCampus", "LPU");
  await f.fill("#setKey", "AIzaTEST");
  await f.click("#saveSettings");
  await page.waitForTimeout(500);
  ok((await sheet("Students"))[1][1] === "LPU", "campus saved to the Students tab");
  ok(/student1 · LPU · Saved/.test(await f.textContent("#userChip")), "header shows name, campus and 'Saved'");
  if (process.env.SHOT) await page.screenshot({ path: "/tmp/student.png" });
  ok(!(JSON.stringify(await sheet("Students")) + JSON.stringify(await sheet("Progress"))).includes("AIzaTEST"), "the Gemini key never reaches the Sheet");
  const page_code = await f.evaluate(() => JSON.stringify(CODE));
  ok(!/"solution"/.test(page_code) && Object.keys(JSON.parse(page_code)).length === 42, "the student page carries starters and checks for 42 exercises, no solutions");

  // ---- check fails, then passes; live run
  await f.click('[data-unit="lu04"]'); await f.click('[data-step="lu04-1"]');
  ok(await f.isHidden("#solBtn"), "no solution button for a student");
  await f.click("#checkBtn"); await saved();
  let prog = await sheet("Progress");
  let row = prog.find((r) => r[5] === "lu04-1");
  ok(row && row[8] === "Not passed" && row[13].startsWith("Uses the client") && row[3] === "LPU", "failed check saved with the failing check and campus");
  await f.evaluate(() => cm.setValue("from google import genai\n# PASS\nclient.models.generate_content()\n"));
  await f.click("#runBtn"); await page.waitForTimeout(300);
  await f.click("#checkBtn"); await saved();
  row = (await sheet("Progress")).find((r) => r[5] === "lu04-1");
  ok(row[8] === "Passed" && row[14] === true && row[10] === 2 && JSON.parse(row[17])["Uses the client"] === 1, "pass, live-run flag and attempts saved; fail count kept");

  // ---- quiz
  await f.click('[data-unit="lu01"]'); await f.click('[data-step="lu01-1"]');
  const answers = await f.evaluate(() => UNITS.lu01.exercises[0].quiz.map((q) => q.answer));
  for (let i = 0; i < answers.length; i++) await f.check(`#quiz input[name=q${i}][value="${answers[i]}"]`);
  await f.click("#quiz button[type=submit]"); await saved();
  row = (await sheet("Progress")).find((r) => r[5] === "lu01-1");
  ok(row && row[8] === "Passed" && row[7] === "quiz", "quiz pass saved");

  // ---- viva: typing and feedback
  await f.click('[data-unit="lu04"]'); await f.click('[data-step="viva"]');
  await f.fill("#viva-lu04-0", "The history list lives in my code and is resent every call, so tokens grow.");
  await f.click('[data-viva="0"]'); await page.waitForTimeout(400);
  await saved();
  row = (await sheet("Progress")).find((r) => r[5] === "lu04-viva");
  ok(row && JSON.parse(row[15])[0].startsWith("The history") && JSON.parse(row[16])[0].verdict === "Partly there" && row[8] === "Answered 1 of 4", "viva answer and feedback saved");
  const callsBefore = (await page.evaluate(() => CALLS.filter((c) => c === "saveRecords").length));
  await f.fill("#viva-lu04-1", "No"); await f.type("#viva-lu04-1", ": a 403 means the key is wrong, retrying won't fix it.", { delay: 5 });
  await saved();
  const callsAfter = (await page.evaluate(() => CALLS.filter((c) => c === "saveRecords").length));
  ok(callsAfter - callsBefore <= 2, `typing an answer is batched (${callsAfter - callsBefore} save call(s) for ~50 keystrokes)`);

  // ---- connection trouble
  await page.evaluate(() => { FAIL_NEXT = 2; });
  await f.click('[data-step="lu04-2"]'); await f.click("#checkBtn");
  await F().waitForFunction(() => /not saved yet/.test(document.querySelector("#userChip").textContent), null, { timeout: 8000 }).catch(() => {});
  ok(/not saved yet/.test(await f.textContent("#userChip")), "a failed save shows 'not saved yet'");
  ok(await saved(), "…and the lab retries until it is saved");
  ok((await sheet("Progress")).filter((r) => r[5] === "lu04-2").length === 1, "the retried change is saved once");

  // ---- a new computer: local storage empty, progress comes back from the Sheet
  await f.evaluate(() => localStorage.clear());
  await page.evaluate(() => openAs("student1@kalvium.com")); await ready(); f = F();
  ok(/1\/3/.test(await f.textContent('[data-unit="lu04"] .prog')) && /1\/3/.test(await f.textContent('[data-unit="lu01"] .prog')), "on a fresh browser, ticks come back from the Sheet");
  ok(await f.isHidden("#settings[open]"), "campus already set: Settings doesn't pop up again");
  await f.click('[data-unit="lu04"]'); await f.click('[data-step="viva"]');
  ok((await f.inputValue("#viva-lu04-0")).startsWith("The history") && /Partly there/.test(await f.textContent("#verdict-0")), "viva answers and feedback come back too");

  // ---- tampering: a student calling the server directly
  const tamper = await f.evaluate(() => new Promise((res) => google.script.run.withSuccessHandler(() => res("GOT IT")).withFailureHandler((e) => res(e.message)).getSolution("lu04-1")));
  ok(/mentors only/.test(tamper), "a student calling getSolution from the console is refused: " + tamper);
  await f.evaluate(() => { S.me.isMentor = true; S.settings.mentor = true; renderStep(); });
  await f.click('[data-step="lu04-1"]').catch(() => {});
  if (await f.isVisible("#solBtn")) { await f.click("#solBtn"); await page.waitForTimeout(400); }
  ok(!/# PASS/.test("x") && /mentors only/.test(await f.textContent("#hint")), "even with the page tampered to show the button, the server refuses");

  // ---- mentor
  await page.evaluate(() => openAs("dharini@kalvium.com")); await ready(); f = F();
  if (await f.isVisible("#settings[open]")) { await f.selectOption("#setCampus", "SRM AP"); await f.click("#saveSettings"); }
  ok(await f.isVisible("#dashLink") && (await f.getAttribute("#dashLink", "href")).endsWith("?page=dashboard"), "a mentor sees the Dashboard link");
  await f.click("#settingsBtn");
  ok(await f.isVisible("#mentorField"), "a mentor sees the mentor-mode option");
  await f.check("#setMentor"); await f.click("#saveSettings");
  await f.click('[data-unit="lu04"]'); await f.click('[data-step="lu04-1"]');
  await f.click("#solBtn"); await page.waitForTimeout(500);
  const sol = await f.evaluate(() => cm.getValue());
  ok(sol.length > 50 && !/# PASS/.test(sol), "mentor loads the reference solution from the server");

  // ---- dashboard page
  await page.evaluate(() => openAs("dharini@kalvium.com", "dash.html"));
  await page.waitForTimeout(1500); f = F();
  const dtext = await f.textContent("#main");
  ok(/Completion by unit and campus/.test(dtext) && /LPU/.test(dtext) && /Uses the client/.test(dtext), "dashboard renders the grid and failing checks");
  await page.screenshot({ path: "/tmp/dash.png", fullPage: true });
  await page.evaluate(() => openAs("student1@kalvium.com", "dash.html")); await page.waitForTimeout(800); f = F();
  ok(/mentors only/.test(await f.textContent("#main")), "a student loading the dashboard page gets no data");

  console.log(`\n${n - bad}/${n} passed; page errors: ${errs.length ? errs.join(" | ") : "none"}`);
  await browser.close(); s1.close(); s2.close();
  process.exit(bad || errs.length ? 1 : 0);
})();
