const { chromium } = require("playwright"); const { setup } = require("./lib");
const [,, unit, step, file, dark] = process.argv;
(async () => { const { browser, ctx } = await setup(chromium); const page = await ctx.newPage();
  await page.goto("http://localhost:8765/workshop.html");
  await page.evaluate(() => { localStorage.clear(); localStorage.setItem("aiwl.settings", JSON.stringify({ key: "AIzaX", remember: true, model: "gemini-3.8-flash", backup: "gemini-3.5-flash" })); });
  if (dark) await page.emulateMedia({ colorScheme: "dark" });
  await page.reload(); await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"), null, { timeout: 60000 });
  await page.click(`[data-unit="${unit}"]`); await page.click(`[data-step="${step}"]`);
  if (await page.$("#quiz")) { await page.check('#quiz input[name=q0][value="1"]'); await page.check('#quiz input[name=q1][value="1"]'); await page.click("#quiz button[type=submit]"); }
  await page.screenshot({ path: "shots/" + file }); await browser.close(); })();
