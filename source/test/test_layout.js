const { chromium } = require("playwright");
const { setup, setBusy } = require("./lib");
(async () => {
  const { browser, ctx } = await setup(chromium);
  const page = await ctx.newPage();
  const errs = []; page.on("pageerror", (e) => errs.push(e.message));
  await page.goto("http://localhost:8765/workshop.html");
  await page.evaluate(() => { localStorage.clear(); localStorage.setItem("aiwl.settings", JSON.stringify({ key: "AIzaX", remember: true, model: "gemini-3.8-flash", backup: "gemini-3.5-flash" })); });
  await page.reload();
  await page.waitForFunction(() => document.querySelector("#pyStatus").textContent.includes("Python ready"), null, { timeout: 60000 });
  // 503 x3 on primary -> retries then fallback succeeds
  setBusy(3);
  await page.click("#runBtn");
  await page.waitForFunction(() => /finished/.test(document.querySelector("#out").textContent), null, { timeout: 30000 });
  console.log("busy run:\n" + (await page.textContent("#out")));
  // 503 forever (primary and we make backup also busy? only primary mocked) -> skip
  // drag lesson gutter
  const g = await page.$("#gutterLesson"); const b = await g.boundingBox();
  await page.mouse.move(b.x + 3, b.y + 200); await page.mouse.down(); await page.mouse.move(b.x - 200, b.y + 200, { steps: 5 }); await page.mouse.up();
  const ge = await page.$("#gutterEditor"); const be = await ge.boundingBox();
  await page.mouse.move(be.x + 100, be.y + 3); await page.mouse.down(); await page.mouse.move(be.x + 100, be.y + 150, { steps: 5 }); await page.mouse.up();
  console.log("layout after drag:", await page.evaluate(() => localStorage.getItem("aiwl.layout")));
  await page.screenshot({ path: "shots/09-resized.png" });
  await page.click("#toggleSide"); await page.click("#toggleLesson");
  await page.screenshot({ path: "shots/10-focus.png" });
  await page.reload();
  await page.waitForTimeout(500);
  console.log("persisted:", await page.evaluate(() => [document.body.className, getComputedStyle(document.querySelector(".lesson")).display]));
  await page.click("#toggleSide"); await page.click("#toggleLesson");
  console.log("errors:", errs);
  await browser.close();
})();
