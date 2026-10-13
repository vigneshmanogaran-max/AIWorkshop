const { chromium } = require("playwright"); const { setup } = require("./lib");
(async () => { const { browser, ctx } = await setup(chromium); const page = await ctx.newPage();
  const errs = []; page.on("pageerror", (e) => errs.push(e.message)); page.on("console", m => errs.push("console:"+m.text()));
  await page.goto("http://localhost:8765/workshop.html");
  await page.evaluate(() => { localStorage.clear(); localStorage.setItem("aiwl.settings", JSON.stringify({ key: "AIzaX", remember: true, model: "gemini-3.8-flash", backup: "gemini-3.5-flash" })); });
  await page.reload(); await page.waitForTimeout(8000);
  console.log("status:", await page.textContent("#pyStatus"));
  await page.click('[data-unit="lu04"]'); await page.click('[data-step="learn"]'); await page.click("#runBtn"); await page.waitForTimeout(6000);
  console.log("out:", await page.textContent("#out")); console.log(errs.slice(0,10)); await browser.close(); })();
