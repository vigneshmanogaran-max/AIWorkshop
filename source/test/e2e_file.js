const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const PYO = "/home/claude/pyo/pyodide";
const CM = path.join(__dirname, "node_modules/codemirror");
const SHOTS = "/home/claude/lab/test/shots";
fs.mkdirSync(SHOTS, { recursive: true });
const CODE = JSON.parse(fs.readFileSync("/home/claude/lab/dist/workshop.html", "utf8").match(/<script type="application\/json" id="code-data">([\s\S]*?)<\/script>/)[1]);

const geminiCalls = [];
function mockGemini(route) {
  const req = route.request();
  const url = req.url();
  if (url.includes("/models?")) {
    return route.fulfill({ contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: JSON.stringify({ models: [
      { name: "models/gemini-3.8-flash", supportedGenerationMethods: ["generateContent"] },
      { name: "models/gemini-3.5-flash-lite", supportedGenerationMethods: ["generateContent"] },
      { name: "models/gemini-embedding-001", supportedGenerationMethods: ["embedContent"] }] }) });
  }
  if (req.method() === "OPTIONS") return route.fulfill({ status: 204, headers: { "access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "POST, GET" } });
  const body = JSON.parse(req.postData() || "{}");
  geminiCalls.push(body);
  let part;
  const last = body.contents[body.contents.length - 1];
  const lastText = JSON.stringify(last);
  if (body.tools) {
    if (last.parts[0].functionResponse) {
      const r = last.parts[0].functionResponse.response;
      part = { text: r.error ? `I don't have data for that campus. The server says: ${r.error}` : `LPU has ${r.result} open mentor vacancies.` };
    } else {
      const campus = /vellore/i.test(lastText) ? "vellore" : "lpu";
      part = { functionCall: { name: "open_vacancies", args: { campus } }, thoughtSignature: "sig123" };
    }
  } else if (body.generationConfig && body.generationConfig.responseJsonSchema) {
    const props = body.generationConfig.responseJsonSchema.properties || {};
    if (props.verdict) part = { text: JSON.stringify({ verdict: "Partly there", feedback: "You named the history list but not the growing token cost." }) };
    else part = { text: JSON.stringify({ name: "Meena V", skills: ["Statistics", "Python"], score: 6, comment: "ok" }) };
  } else {
    part = { text: "Recursion is a function solving a smaller copy of the same problem. (mock)" };
  }
  return route.fulfill({ contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: JSON.stringify({
    candidates: [{ content: { role: "model", parts: [part] }, finishReason: "STOP" }],
    usageMetadata: { promptTokenCount: 9, candidatesTokenCount: 14, totalTokenCount: 40 } }) });
}

(async () => {
  const browser = await chromium.launch({ executablePath: "/opt/pw-browsers/chromium-1194/chrome-linux/chrome" }).catch(() => chromium.launch());
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  await ctx.route(/cdn\.jsdelivr\.net\/pyodide\/v0\.29\.5\/full\/(.*)/, (r) => {
    const f = path.join(PYO, new URL(r.request().url()).pathname.split("/full/")[1]);
    if (!fs.existsSync(f)) return r.fulfill({ status: 404 });
    const ct = f.endsWith(".js") || f.endsWith(".mjs") ? "text/javascript" : f.endsWith(".wasm") ? "application/wasm" : f.endsWith(".json") ? "application/json" : "application/octet-stream";
    r.fulfill({ body: fs.readFileSync(f), contentType: ct, headers: { "access-control-allow-origin": "*" } });
  });
  await ctx.route(/cdnjs\.cloudflare\.com\/ajax\/libs\/codemirror\/5\.65\.16\/(.*)/, (r) => {
    const p = new URL(r.request().url()).pathname.split("/5.65.16/")[1].replace(".min", "");
    const f = p.startsWith("codemirror.") ? path.join(CM, "lib", p) : path.join(CM, p);
    r.fulfill({ body: fs.readFileSync(f), contentType: f.endsWith(".css") ? "text/css" : "text/javascript" });
  });
  await ctx.route(/fonts\.(googleapis|gstatic)\.com/, (r) => r.abort());
  await ctx.route(/generativelanguage\.googleapis\.com/, mockGemini);

  const page = await ctx.newPage();
  const errors = [];
  page.on("pageerror", (e) => errors.push("pageerror: " + e.message));
  page.on("console", (m) => { if (m.type() === "error") errors.push("console: " + m.text()); });
  await page.goto("file:///home/claude/lab/dist/workshop.html");
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  const t0 = Date.now();
  await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"), null, { timeout: 120000 });
  console.log(`python ready in ${((Date.now() - t0) / 1000).toFixed(1)}s`);
  await page.screenshot({ path: `${SHOTS}/01-lu04-learn-nokey.png` });

  // Run playground without a key -> tip
  await page.click("#runBtn");
  await page.waitForFunction(() => /finished/.test(document.querySelector("#out").textContent));
  console.log("no-key run:", (await page.textContent("#out")).split("\n").filter((l) => /Tip|Error/.test(l)).join(" | "));

  async function gotoStep(unit, step) {
    await page.click(`[data-unit="${unit}"]`);
    await page.click(`[data-step="${step}"]`);
  }
  async function check(ex, which) {
    await page.evaluate(([v]) => cm.setValue(v), [CODE[ex][which]]);
    await page.click("#checkBtn");
    await page.waitForFunction(() => /checks pass/.test(document.querySelector("#checksPanel").textContent), null, { timeout: 60000 });
    const sum = await page.textContent("#checksPanel .summary");
    const fails = await page.$$eval("#checksPanel li.f", (ls) => ls.map((l) => l.textContent.slice(0, 140)));
    return { sum, fails };
  }
  const exercises = { lu04: ["lu04-1", "lu04-2", "lu04-3"], lu05: ["lu05-1", "lu05-2", "lu05-3"], lu14: ["lu14-1", "lu14-2", "lu14-4"] };
  await gotoStep("lu04","lu04-2"); console.log("file:// check:", (await check("lu04-2","solution")).sum); await browser.close(); return;
  console.log("\n== checks without a key");
  for (const [u, exs] of Object.entries(exercises)) for (const ex of exs) {
    await gotoStep(u, ex);
    const s = await check(ex, "starter"); const g = await check(ex, "solution");
    console.log(`${ex}: starter -> ${s.sum} | solution -> ${g.sum}${g.fails.length ? " FAILS: " + g.fails.join(" || ") : ""}`);
  }

  // Add a key via settings dialog
  await page.click("#settingsBtn");
  await page.fill("#setKey", "AIzaTEST-not-real");
  await page.click("#testKeyBtn");
  await page.waitForFunction(() => /Key works|✕/.test(document.querySelector("#keyTest").textContent));
  console.log("\nkey test:", await page.textContent("#keyTest"));
  await page.screenshot({ path: `${SHOTS}/02-settings.png` });
  await page.click("#saveSettings");

  console.log("\n== live runs with mocked Gemini");
  await gotoStep("lu04", "lu04-1");
  await page.evaluate(([v]) => cm.setValue(v), [CODE["lu04-1"].solution]);
  await page.click("#runBtn");
  await page.waitForFunction(() => /finished/.test(document.querySelector("#out").textContent));
  console.log("lu04-1 run output:", JSON.stringify((await page.textContent("#out")).slice(0, 300)));
  console.log("lu04-1 check:", (await check("lu04-1", "solution")).sum);
  await page.click("#hintBtn");
  await page.waitForFunction(() => !document.querySelector("#hint").classList.contains("loading"));
  console.log("hint:", (await page.textContent("#hint")).slice(0, 100));
  await page.screenshot({ path: `${SHOTS}/03-lu04-ex1-pass.png` });

  await gotoStep("lu05", "lu05-3");
  await page.evaluate(([v]) => cm.setValue(v), [CODE["lu05-3"].solution]);
  await page.click("#runBtn");
  await page.waitForFunction(() => /finished/.test(document.querySelector("#out").textContent));
  console.log("lu05-3 run:", JSON.stringify((await page.textContent("#out")).slice(0, 400)));
  console.log("lu05-3 check:", (await check("lu05-3", "solution")).sum);

  // viva
  await page.click('[data-step="viva"]');
  await page.fill("#viva-lu05-0", "The role and the example matter most; I would lower the temperature first because scores vary.");
  await page.click('[data-viva="0"]');
  await page.waitForFunction(() => /\./.test(document.querySelector("#verdict-0").textContent) && !/Reading/.test(document.querySelector("#verdict-0").textContent));
  console.log("viva:", await page.textContent("#verdict-0"));

  // LU14 host + inspector
  await gotoStep("lu14", "lu14-3");
  await page.evaluate(([v]) => cm.setValue(v), [CODE["lu14-3"].solution]);
  await page.click("#runBtn");
  await page.waitForFunction(() => /finished/.test(document.querySelector("#out").textContent));
  await page.click('[data-panel="insp"]');
  await page.waitForSelector("[data-call]");
  await page.fill('input[data-tool="open_vacancies"]', " LPU ");
  await page.click('[data-call="open_vacancies"]');
  await page.waitForFunction(() => document.querySelector("#inspPanel pre:not([hidden])"));
  console.log("inspector call:", (await page.textContent("#inspPanel pre:not([hidden])")).replace(/\s+/g, " "));
  await page.click('[data-panel="ask"]');
  const sugg = await page.$$("#suggest button");
  await sugg[0].click();
  await page.waitForFunction(() => document.querySelectorAll("#chat .bubble.bot").length >= 1, null, { timeout: 30000 });
  await sugg[1].click();
  await page.waitForFunction(() => document.querySelectorAll("#chat .bubble.bot").length >= 2, null, { timeout: 30000 });
  console.log("chat:", (await page.$$eval("#chat .bubble", (bs) => bs.map((b) => `[${b.className.split(" ")[1]}] ${b.textContent}`))).join("\n      "));
  const toolCallTurn = geminiCalls.filter((b) => b.tools).map((b) => b.contents.length > 1 ? JSON.stringify(b.contents[1]) : "").find((s) => s);
  console.log("signature preserved in follow-up:", /sig123/.test(toolCallTurn || ""));
  await page.screenshot({ path: `${SHOTS}/04-lu14-ask.png` });
  await page.click('[data-panel="proto"]');
  console.log("protocol entries:", await page.$$eval("#protoList details", (d) => d.length));
  await page.screenshot({ path: `${SHOTS}/05-lu14-protocol.png` });
  console.log("lu14-3 check:", (await check("lu14-3", "solution")).sum);

  // Stop button on an infinite loop
  await gotoStep("lu04", "learn");
  await page.evaluate(() => cm.setValue("while True:\n    pass\n"));
  await page.click("#runBtn");
  await page.waitForTimeout(800);
  await page.click("#stopBtn");
  await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"), null, { timeout: 60000 });
  console.log("stop + restart ok");

  // dark + mobile screenshots
  await page.emulateMedia({ colorScheme: "dark" });
  await gotoStep("lu14", "learn");
  await page.screenshot({ path: `${SHOTS}/06-lu14-learn-dark.png` });
  await gotoStep("lu05", "lu05-2");
  await page.screenshot({ path: `${SHOTS}/07-lu05-dark.png` });
  await page.setViewportSize({ width: 400, height: 860 });
  await page.emulateMedia({ colorScheme: "light" });
  await gotoStep("lu04", "learn");
  await page.screenshot({ path: `${SHOTS}/08-mobile.png`, fullPage: false });
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  console.log("mobile horizontal overflow px:", overflow);
  console.log("\nerrors:", errors.length ? errors : "none");
  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
