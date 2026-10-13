# Build status: AI Workshop Lab

All 18 units built (42 coding exercises, 6 quizzes). Built in sets of three units; each set was tested in a headless browser (every reference solution passes its checks, every starter fails at least one) and saved to the folder.

| Set | Units | Status |
|---|---|---|
| Prototype | LU4, LU5, LU14 | Done |
| Layout | Resizable panes, hide units/lesson, busy-server retries + backup model | Done |
| 1 | LU1, LU2, LU3 | Done |
| 2 | LU6, LU7, LU8 (Streamlit App tab, embeddings, RAG) | Done |
| 3 | LU9, LU10, LU11 (tool calling, agent loop, memory) | Done |
| 4 | LU12, LU13, LU15 (LangChain + LangGraph workshop editions, MCP concepts) | Done |
| 5 | LU16, LU17, LU18 (CrewAI workshop edition, hardening, capstone) | Done |

## How to resume (for Claude)
Hosting: `server/Code.gs` (Apps Script server), `server/appsscript.json`, `web/dashboard.html`, `tools_catalog.js` (catalog for the server, run by the build). `python3 build.py` writes `dist/workshop.html` (file version, solutions embedded) and `dist/apps-script/` (hosted version: Index.html without solutions, Dashboard.html, Code.gs, Catalog.gs, Solutions.gs, appsscript.json). Tests without Google: `node test/server_test.js` (Code.gs against `test/apps_mock.js`), `node test/e2e_hosted.js` (the lab in a sandboxed cross-origin iframe with the real Code.gs behind a google.script.run bridge; Python faked), `node test/e2e_local_smoke.js` (file version).

Unzip `source.zip` into a working folder. Lessons are `web/units/luNN.js`, exercises `units/luNN-K/{starter,solution,check}.py`, the browser runtime `py/`. Study-notes text per slide is in `notes/slideNN.txt` (LU1 = slide08 … LU18 = slide28). Build with `python3 build.py`; test with `node test/e2e_units.js luNN …` (needs Pyodide 0.29.5 locally and Playwright).

## Hosting on Google Apps Script (7 Oct 2026)

| Step | Status |
|---|---|
| Hosting test kit (`hosting-test/`): sign-in, blob Worker, Pyodide + pydantic from jsDelivr, sync XHR from the worker, Gemini, CodeMirror, 470 KB page | **Passed on the real Apps Script deployment (7 Oct, 08:41).** All 9 items passed: Pyodide with pydantic loaded in 3.0 s and gemini-3.8-flash answered. Still to do: step 11, the identity check from a second kalvium.com account |
| `server/Code.gs`: Progress / Students / Mentors / Campuses tabs, `setup()`, `getBootstrap`, `setCampus`, `saveRecords` (batched, de-duplicated by uid, formula-injection guard, script lock), `getSolution` and `getDashboard` (mentor list read from the Sheet on every call) | Done. `test/server_test.js` 35/35 |
| Student page: sign-in on load, campus picked once, outbox with retries, progress/checks/live runs/quiz/viva saved to the Sheet and restored on any computer, mentor mode only for mentors, solutions fetched from the server | Done. `test/e2e_hosted.js` 27/27 |
| Mentor dashboard: completion by unit × campus (heat grid), most-failed checks with campus filter; mentors left out of the numbers | Done |
| `build.py` emits `dist/apps-script/`; fails the build if a solution leaks into Index.html; keeps `.clasp.json` | Done |
| File version unchanged in behaviour | `test/e2e_local_smoke.js` passes |
| `DEPLOY.md`: Sheet, project, paste or clasp, setup, deploy, mentors, updates | Done |
| One-command go-live: `golive.sh` (Apps Script API, clasp 2.4.2 login, creates the Sheet-bound project, writes `Config.gs` with the Sheet ID and the campuses from `campuses.txt`, pushes, deploys, saves `.deployment-id` and `LAB-LINKS.txt`) and `update.sh` (build, push, redeploy to the same ID). The server now creates its tabs on first use, so running setup by hand is no longer needed. Kept in `golive/` in the sources; copies sit at the top of the folder | Done. Script flow tested with a stand-in for clasp; server 38/38 |

**Decision flagged:** deploy as **Execute as: Me**, not "user accessing". With "user accessing", every student needs edit access to the Sheet and could add themselves to Mentors. Waiting for Vignesh to confirm.

**Not re-run this session:** `test/e2e_units.js` (all 42 exercises against real Python). This sandbox couldn't download Pyodide's pydantic package. The Python runtime, exercises and worker are unchanged since that suite last passed; only `app.js` (storage and sync), `shell.html` and `app.css` changed.

**Clipboard:** the test showed copying is blocked inside Apps Script. The Copy buttons now open a dialog with the text selected, ready for Ctrl/Cmd+C, and no longer claim "Copied" when nothing was copied.

**If the hosting test had failed:** the fallback is to host `Index.html` on GitHub Pages and keep Apps Script only for sign-in and the Sheet. The sync layer is isolated in `remote()` and `sync` in `app.js`, so only the transport would change.

**7 Oct, 12:13: first real go-live run.** clasp 2.4.2 saved `.clasp.json` inside `apps-script/` rather than the top folder, so `golive.sh` stopped after creating the Sheet (`1STM1Je5…BOZo`) and the bound script (`1zq1QMRc…EIP_O`). Fixed: the file was moved to the top folder, and `golive.sh` now moves it there itself and resumes from step 4 when the project already exists.
