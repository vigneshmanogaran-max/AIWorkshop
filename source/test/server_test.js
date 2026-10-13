// Tests Code.gs against the in-memory Apps Script mock.  Usage: node test/server_test.js  (after python3 build.py)
const fs = require("fs");
const { makeAppsScript, loadServer } = require("./apps_mock");
const AS = __dirname + "/../dist/apps-script/";
const src = ["Code.gs", "Catalog.gs", "Solutions.gs"].map((f) => fs.readFileSync(AS + f, "utf8"));
const g = makeAppsScript({ owner: "vignesh.manogaran@kalvium.com" });
const S = loadServer(src, g);
let bad = 0, n = 0;
const ok = (cond, what) => { n++; if (!cond) { bad++; console.log("FAIL", what); } else console.log("ok  ", what); };
const throws = (f, re, what) => { try { f(); ok(false, what + " (did not throw)"); } catch (e) { ok(re.test(e.message), what + " → " + e.message); } };
const as = (email) => { g.state.active = email; };
const tab = (n) => g.ss.getSheetByName(n);
let uid = 0; const U = () => "u" + (++uid);

// setup
as("student1@kalvium.com");
throws(() => S.setup(), /owner/, "a student cannot run setup");
as("vignesh.manogaran@kalvium.com");
S.setup(); S.setup();
ok(["Progress", "Students", "Mentors", "Campuses"].every((t) => tab(t)), "setup creates the four tabs");
ok(tab("Mentors").data.length === 3, "setup seeds two mentors once, even when run twice");
ok(!tab("Sheet1"), "setup removes the empty default tab");
tab("Campuses").appendRow(["SRM AP"]); tab("Campuses").appendRow(["LPU"]); tab("Campuses").appendRow(["KARE"]);

// no sign-in
as("");
ok(/Sign in/.test(S.doGet({ parameter: {} }).title), "no email → sign-in page");
throws(() => S.getBootstrap(), /Not signed in/, "no email → server calls refuse");

// student bootstrap and campus
as("Student1@kalvium.com");
let b = S.getBootstrap();
ok(b.email === "student1@kalvium.com" && !b.isMentor && b.campus === "" && b.campuses.length === 3 && !b.dashboardUrl && !b.sheetUrl, "student bootstrap: lower-cased email, not a mentor, no campus, no links");
throws(() => S.setCampus("Hogwarts"), /Pick a campus/, "campus must come from the list");
S.setCampus("LPU");
ok(S.getBootstrap().campus === "LPU", "campus saved");
ok(S.doGet({ parameter: {} }).file === "Index", "student gets the lab page");
ok(/Mentors only/.test(S.doGet({ parameter: { page: "dashboard" } }).title), "student is refused the dashboard page");
throws(() => S.getDashboard(), /mentors only/, "student cannot fetch dashboard data");
throws(() => S.getSolution("lu04-1"), /mentors only/, "student cannot fetch a solution");

// saving
const r1 = U();
S.saveRecords([{ uid: r1, ex: "lu04-1", check: { passed: false, total: 3, failing: ["Uses the client", "=HYPERLINK(\"x\")"] } }]);
let rows = tab("Progress").data;
ok(rows.length === 2 && rows[1][2] === "student1@kalvium.com" && rows[1][3] === "LPU" && rows[1][4] === "LU4" && rows[1][8] === "Not passed" && rows[1][10] === 1, "first check → one row with email, campus, unit, status, attempts");
ok(rows[1][13].includes("=HYPERLINK"), "text starting with = is stored as text, not a formula");
S.saveRecords([{ uid: r1, ex: "lu04-1", check: { passed: false, total: 3, failing: ["Uses the client"] } }]);
ok(tab("Progress").data[1][10] === 1, "the same uid sent twice is saved once");
S.saveRecords([{ uid: U(), ex: "lu04-1", check: { passed: false, total: 3, failing: ["Uses the client"] } }, { uid: U(), ex: "lu04-1", check: { passed: true, total: 3, failing: [] } }, { uid: U(), ex: "lu04-1", live: true }]);
rows = tab("Progress").data;
ok(rows.length === 2 && rows[1][8] === "Passed" && rows[1][9] instanceof Date && rows[1][10] === 3 && rows[1][11] === 3 && rows[1][14] === true, "a batch updates the same row: passed, first-passed date, 3 attempts, live run");
ok(JSON.parse(rows[1][17])["Uses the client"] === 2 && rows[1][13] === "", "fail counts accumulate; failing-now clears on a pass");
S.saveRecords([{ uid: U(), ex: "lu04-1", check: { passed: false, total: 3, failing: ["Uses the client"] } }]);
ok(tab("Progress").data[1][8] === "Passed", "a later failed check doesn't undo a pass");
S.saveRecords([{ uid: U(), ex: "lu01-1", quiz: { passed: false, right: 3, total: 4, wrong: ["Question 2: Where does the vector DB sit?"], answers: { 0: 1, 1: 0, 2: 2, 3: 1 } } }]);
S.saveRecords([{ uid: U(), ex: "lu04-viva", viva: { answers: { 0: "It is kept in the history list", 1: "-1 no retry" }, feedback: {} } }, { uid: U(), ex: "lu04-viva", viva: { answers: {}, feedback: { 0: { verdict: "Partly there", feedback: "Cost?" } } } }]);
rows = tab("Progress").data;
const viva = rows.find((r) => r[5] === "lu04-viva");
ok(viva && viva[8] === "Answered 2 of 4" && JSON.parse(viva[15])[1] === "-1 no retry" && JSON.parse(viva[16])[0].verdict === "Partly there", "viva answers and feedback saved to one row per unit");
throws(() => S.saveRecords(Array.from({ length: 51 }, () => ({ uid: U(), ex: "lu04-1", live: true }))), /Too many/, "oversized batches are refused");
S.saveRecords([{ uid: U(), ex: "not-an-exercise", live: true }]);
ok(!tab("Progress").data.some((r) => r[5] === "not-an-exercise"), "unknown exercise ids are ignored");

// bootstrap returns saved rows, from cache and from the Sheet
b = S.getBootstrap();
ok(b.rows["lu04-1"].passed && b.rows["lu04-1"].live && b.rows["lu01-1"].answers[1] === 0 && b.rows["lu04-viva"].answers[0].startsWith("It is"), "bootstrap returns the student's rows (cached)");
g.state.cache.clear();
b = S.getBootstrap();
ok(b.rows["lu04-1"].passed && b.rows["lu04-1"].passedAt > 0 && b.rows["lu04-viva"].feedback[0].verdict === "Partly there" && Object.keys(b.rows).length === 3, "bootstrap returns the student's rows (cold, from the Sheet)");

// a second student at another campus
as("student2@kalvium.com"); S.getBootstrap(); S.setCampus("SRM AP");
for (const ex of ["lu04-1", "lu04-2", "lu04-3"]) S.saveRecords([{ uid: U(), ex, check: { passed: false, total: 2, failing: ["Uses the client"] } }, { uid: U(), ex, check: { passed: true, total: 2, failing: [] } }]);
ok(!S.getBootstrap().rows["lu01-1"], "students only see their own rows");

// mentors
as("dharini@kalvium.com");
b = S.getBootstrap();
ok(b.isMentor && b.dashboardUrl.endsWith("?page=dashboard") && b.sheetUrl, "seeded mentor sees the mentor links");
ok(S.getSolution("lu04-1").length > 20, "a mentor gets a reference solution");
throws(() => S.getSolution("lu99-9"), /No reference/, "unknown solution id is refused");
as("newmentor@kalvium.com");
throws(() => S.getSolution("lu04-1"), /mentors only/, "not a mentor before the row is added");
tab("Mentors").appendRow(["NewMentor@kalvium.com ", "added by hand"]);
ok(S.getSolution("lu04-1").length > 20 && S.doGet({ parameter: { page: "dashboard" } }).file === "Dashboard", "adding a row to Mentors works at once (case and spaces ignored)");

// dashboard numbers
const d = S.getDashboard();
ok(d.totals.students === 2, `students counted: ${d.totals.students} (mentors are left out)`);
ok(d.grid["SRM AP"].lu04.completed === 1 && d.grid["LPU"].lu04.completed === 0 && d.grid["LPU"].lu04.started === 1 && d.grid["All campuses"].lu04.completed === 1, "completion grid: SRM AP finished LU4, LPU started it");
const top = d.fails[0];
ok(top.label === "Uses the client" && top.ex === "lu04-1" && top.students === 2 && top.failures === 4 && top.stillFailing === 0 && top.byCampus["LPU"] === 1 && top.byCampus["SRM AP"] === 1, "most-failed check: students, total failures, by campus");
ok(d.fails.some((f) => f.label.startsWith("Question 2") && f.stillFailing === 1), "quiz wrong answers appear as failed checks, still failing");
ok(d.campuses.includes("KARE") && !d.studentsPerCampus["(campus not set)"], "campus list includes campuses with no students yet; mentors aren't counted");

// removed mentors stay removed when setup runs again
as("vignesh.manogaran@kalvium.com");
const mt = tab("Mentors"); mt.data = mt.data.filter((r) => r[0] !== "dharini@kalvium.com");
g.state.cache.clear(); S.setup();
ok(!tab("Mentors").data.some((r) => r[0] === "dharini@kalvium.com"), "a mentor you removed is not re-added by setup");

// a project made by golive.sh: no setup run, Config.gs names the Sheet and the campuses
{
  const g2 = makeAppsScript({ owner: "vignesh.manogaran@kalvium.com" });
  g2.SpreadsheetApp.getActiveSpreadsheet = () => null; // a web app may not see an "active" Sheet
  const S2 = loadServer(src.concat(['var SHEET_ID_DEFAULT = "SHEET123"; var CAMPUSES_SEED = ["SRM AP", "LPU", "=bad"];']), g2);
  g2.state.active = "student9@kalvium.com";
  const b2 = S2.getBootstrap();
  ok(b2.campuses.join() === "SRM AP,LPU,=bad" && ["Progress", "Students", "Mentors", "Campuses"].every((t) => g2.ss.getSheetByName(t)) && !g2.ss.getSheetByName("Sheet1"), "first visit creates the tabs and campuses by itself (no setup run)");
  S2.setCampus("LPU"); S2.saveRecords([{ uid: "x1", ex: "lu04-1", live: true }]);
  ok(g2.ss.getSheetByName("Progress").data.length === 2 && g2.ss.getSheetByName("Mentors").data.length === 3, "saving works on the self-created tabs; two first mentors");
}

console.log(`\n${n - bad}/${n} passed`);
process.exit(bad ? 1 : 0);
