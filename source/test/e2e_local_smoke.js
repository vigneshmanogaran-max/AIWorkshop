// Smoke test of the file version (no Google): progress in localStorage, mentor mode with embedded solutions.
// Python is faked as in e2e_hosted.js. Usage: python3 build.py && node test/e2e_local_smoke.js
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path"), http = require("http");
const CM = path.join(__dirname, "node_modules/codemirror");
const FAKE = `<script>window.Worker = class { constructor() { setTimeout(() => this.onmessage({ data: { type: "ready" } }), 30); }
  postMessage(m) { setTimeout(() => this.onmessage({ data: { type: "done", id: m.id, result: m.cmd === "check" ? (/# PASS/.test(m.code) ? [{ label: "a", pass: true }] : [{ label: "a", pass: false }]) : { ok: true, live: 0, servers: [] } } }), 20); } terminate() {} };</script>`;
(async () => {
  const html = fs.readFileSync(path.join(__dirname, "../dist/workshop.html"), "utf8").replace("<head>", "<head>" + FAKE);
  const srv = http.createServer((q, r) => { r.writeHead(200, { "content-type": "text/html" }); r.end(html); }).listen(8767);
  const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium-1194/chrome-linux/chrome" });
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.route(/cdnjs\.cloudflare\.com\/ajax\/libs\/codemirror\/5\.65\.16\/(.*)/, (r) => {
    const p = new URL(r.request().url()).pathname.split("/5.65.16/")[1].replace(".min", "");
    const f = p.startsWith("codemirror.") ? path.join(CM, "lib", p) : path.join(CM, p);
    r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith(".css") ? "text/css" : "text/javascript" });
  });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  const page = await ctx.newPage(); const errs = []; page.on("pageerror", (e) => errs.push(e.message));
  let bad = 0; const ok = (c, w) => { if (!c) bad++; console.log(c ? "ok  " : "FAIL", w); };
  await page.goto("http://localhost:8767/");
  await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"));
  ok(await page.isHidden("#userChip") && await page.isHidden("#dashLink") && await page.isHidden("#settings[open]"), "file mode: no account chip, no dashboard link, no campus prompt");
  await page.click("#settingsBtn");
  ok(await page.isHidden("#accountField") && await page.isVisible("#mentorField") && await page.isVisible("#clearProgress"), "file mode Settings: mentor mode and clear-progress as before");
  await page.check("#setMentor"); await page.click("#saveSettings");
  await page.click('[data-unit="lu04"]'); await page.click('[data-step="lu04-1"]');
  await page.click("#solBtn"); const sol = await page.evaluate(() => cm.getValue());
  ok(sol === (await page.evaluate(() => CODE["lu04-1"].solution)), "mentor mode loads the embedded solution");
  await page.click('[data-unit="lu14"]'); await page.click('[data-step="lu14-1"]'); await page.evaluate(() => cm.setValue("# PASS")); await page.click("#checkBtn"); await page.waitForTimeout(200);
  await page.reload(); await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"));
  ok(/1\/4/.test(await page.textContent('[data-unit="lu14"] .prog')), "progress survives a reload in localStorage");
  console.log(errs.length ? "page errors: " + errs.join(" | ") : "page errors: none");
  await browser.close(); srv.close(); process.exit(bad || errs.length ? 1 : 0);
})();
