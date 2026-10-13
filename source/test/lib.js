const fs = require('fs'); const path = require('path');
const PYO = '/home/claude/pyo/pyodide';
const CM = path.join(__dirname, 'node_modules/codemirror');
const geminiCalls = [];
let BUSY = 0;
const crypto = require("crypto");
const STOP = new Set("a an and are as at be by can do does for from has have how i if in is it its my of on or so that the their there this to was what when where which who why will with you your me we our".split(" "));
function fakeEmbed(text, dim = 256) {
  const syn = { tuition: "fees", fee: "fees", deadline: "due", fine: "fees", payment: "fees", pay: "fees", paying: "fees", dues: "fees", mess: "food", menu: "food", canteen: "food", meal: "food", timings: "time", hours: "time", open: "time", hostel: "hostel", late: "due", mentor: "mentor", mentors: "mentor" };
  const v = new Array(dim).fill(0);
  for (const w of (text.toLowerCase().match(/[a-z]+/g) || [])) {
    if (STOP.has(w)) continue;
    for (const t of new Set([w, syn[w] || w])) {
      const h = BigInt("0x" + crypto.createHash("md5").update(t).digest("hex"));
      v[Number(h % BigInt(dim))] += (h >> 8n) % 2n ? 1 : -1;
    }
  }
  const n = Math.sqrt(v.reduce((a, b) => a + b * b, 0)) || 1;
  return v.map((x) => x / n);
}
function setBusy(n){ BUSY = n; }
function mockGemini(route) {
  if (BUSY > 0 && /gemini-3\.8-flash:generateContent/.test(route.request().url()) && route.request().method()==="POST") { BUSY--; return route.fulfill({ status: 503, contentType: "application/json", headers: { "access-control-allow-origin": "*" }, body: JSON.stringify({ error: { code: 503, status: "UNAVAILABLE", message: "This model is currently experiencing high demand." } }) }); }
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
  const H = { "access-control-allow-origin": "*" };
  if (url.includes(":batchEmbedContents")) return route.fulfill({ contentType: "application/json", headers: H, body: JSON.stringify({ embeddings: body.requests.map((r) => ({ values: fakeEmbed(r.content.parts[0].text) })) }) });
  if (url.includes(":countTokens")) return route.fulfill({ contentType: "application/json", headers: H, body: JSON.stringify({ totalTokens: Math.max(1, Math.round(JSON.stringify(body.contents).length / 4)) }) });
  geminiCalls.push(body);
  let part;
  const last = body.contents[body.contents.length - 1];
  const lastText = JSON.stringify(last);
  if (body.tools) {
    if (last.parts[0].functionResponse) {
      const r = last.parts[0].functionResponse.response;
      const nm = last.parts[0].functionResponse.name;
      part = { text: nm !== "open_vacancies" ? `Done: ${JSON.stringify(r).slice(0, 80)} (mock)` : r.error ? `I don't have data for that campus. The server says: ${r.error}` : `LPU has ${r.result} open mentor vacancies.` };
    } else {
      const decls = body.tools.flatMap((t) => t.functionDeclarations || []);
      const d = decls.find((x) => x.name === "open_vacancies") || decls[0];
      if (d && d.name === "open_vacancies") {
        const campus = /vellore/i.test(lastText) ? "vellore" : "lpu";
        part = { functionCall: { name: "open_vacancies", args: { campus } }, thoughtSignature: "sig123" };
      } else if (d) {
        const sch = d.parametersJsonSchema || d.parameters || { properties: {} };
        const args = {};
        for (const [k, v] of Object.entries(sch.properties || {})) args[k] = v.type === "integer" || v.type === "number" ? 2 : v.type === "boolean" ? true : v.type === "array" ? [] : "lpu";
        part = { functionCall: { name: d.name, args }, thoughtSignature: "sig123" };
      } else part = { text: "No tools. (mock)" };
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


async function setup(chromium) {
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

  return { browser, ctx };
}
module.exports = { setup, setBusy, geminiCalls };
