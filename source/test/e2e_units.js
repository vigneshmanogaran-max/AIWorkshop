// Usage: node e2e_units.js lu07 lu08 ...   (no args = every unit in the build)
// For each unit: run the Learn playground, then for each exercise check that the
// reference solution passes every check and the starter does not.
const { chromium } = require("playwright");
const fs = require("fs");
const { setup } = require("./lib");
const HTML = fs.readFileSync("/home/claude/lab/dist/" + (process.env.PAGE || "workshop.html"), "utf8");
const CODE = JSON.parse(HTML.match(/<script type="application\/json" id="code-data">([\s\S]*?)<\/script>/)[1].replace(/<\\\//g, "</"));
(async () => {
  const { browser, ctx } = await setup(chromium);
  const page = await ctx.newPage();
  const errs = []; page.on("pageerror", (e) => errs.push(e.message));
  await page.goto("http://localhost:8765/" + (process.env.PAGE || "workshop.html"));
  await page.evaluate(() => { localStorage.clear(); localStorage.setItem("aiwl.settings", JSON.stringify({ key: "AIzaX", remember: true, model: "gemini-3.8-flash", backup: "gemini-3.5-flash" })); });
  await page.reload();
  await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"), null, { timeout: 90000 });
  const units = process.argv.slice(2).length ? process.argv.slice(2) : await page.evaluate(() => Object.keys(UNITS).sort());
  let bad = 0;
  const waitRun = () => page.waitForFunction(() => /— finished|Stopped/.test(document.querySelector("#out").textContent), null, { timeout: 90000 });
  for (const u of units) {
    await page.click(`[data-unit="${u}"]`);
    await page.click('[data-step="learn"]');
    await page.click("#runBtn"); await waitRun();
    const pout = await page.textContent("#out");
    const pTrace = /Traceback/.test(pout);
    console.log(`${u} playground: ${pTrace ? "TRACEBACK\n" + pout.slice(-600) : "ok"}`);
    if (pTrace) bad++;
    const quizzes = await page.evaluate((u) => UNITS[u].exercises.filter((e) => e.quiz).map((e) => ({ id: e.id, answers: e.quiz.map((q) => q.answer) })), u);
    for (const qz of quizzes) {
      await page.click(`[data-step="${qz.id}"]`);
      await page.click("#quiz button[type=submit]");
      const empty = await page.textContent("#exStatus");
      for (let i = 0; i < qz.answers.length; i++) await page.check(`#quiz input[name=q${i}][value="${qz.answers[i]}"]`);
      await page.click("#quiz button[type=submit]");
      const st = await page.textContent("#exStatus");
      const ok = /All \d+ right/.test(st) && !/All/.test(empty);
      if (!ok) bad++;
      console.log(`  ${ok ? "OK  " : "FAIL"} ${qz.id} (quiz): blank -> ${empty.trim()} | correct -> ${st.trim()}`);
    }
    const exs = await page.evaluate((u) => UNITS[u].exercises.filter((e) => !e.quiz && !e.interactive).map((e) => ({ id: e.id, live: !!e.live, lang: e.lang || "python" })), u);
    for (const ex of exs) {
      await page.click(`[data-step="${ex.id}"]`);
      const res = {};
      for (const which of ["starter", "solution"]) {
        await page.evaluate(([v]) => cm.setValue(v), [CODE[ex.id][which]]);
        if (which === "solution" && ex.live && ex.lang === "python") {
          await page.click("#runBtn"); await waitRun();
          if (await page.isVisible("#stChat")) {
            await page.evaluate(() => { document.querySelector("#out").textContent = ""; });
            await page.fill("#stChat", "What should I learn first?"); await page.click("#stChatForm button"); await waitRun();
          }
        }
        if (ex.lang === "python") { await page.click("#checkBtn"); } else { await page.click("#checkBtn"); }
        await page.waitForFunction(() => /checks pass/.test(document.querySelector("#checksPanel").textContent), null, { timeout: 90000 });
        res[which] = { sum: await page.textContent("#checksPanel .summary"), fails: await page.$$eval("#checksPanel li.f", (ls) => ls.map((l) => l.textContent.slice(0, 200))) };
        await page.evaluate(() => { document.querySelector("#checksPanel").innerHTML = ""; });
      }
      const ok = res.solution.fails.length === 0 && res.starter.fails.length > 0;
      if (!ok) bad++;
      console.log(`  ${ok ? "OK  " : "FAIL"} ${ex.id}: starter ${res.starter.sum} | solution ${res.solution.sum}${res.solution.fails.length ? "\n       solution fails: " + res.solution.fails.join("\n       ") : ""}${res.starter.fails.length ? "" : "\n       starter passes everything (it should fail at least one check)"}`);
    }
  }
  console.log(`\n${bad ? bad + " problem(s)" : "all good"}; page errors: ${errs.length ? errs.join(" | ") : "none"}`);
  await browser.close();
  process.exit(bad ? 1 : 0);
})();
