// Prints the course catalog (units, exercises, viva counts) as JSON. Used by build.py.
const fs = require("fs"), path = require("path"), vm = require("vm");
const root = __dirname;
const ctx = {}; vm.createContext(ctx);
const files = [path.join(root, "web/content.js")].concat(
  fs.readdirSync(path.join(root, "web/units")).filter((f) => /^lu\d\d\.js$/.test(f)).sort().map((f) => path.join(root, "web/units", f)));
vm.runInContext(files.map((f) => fs.readFileSync(f, "utf8")).join("\n") + "\nthis.STAGES = STAGES; this.UNITS = UNITS;", ctx);
const out = { units: [], exercises: {} };
for (const st of ctx.STAGES) for (const [id, title] of st.units) {
  const u = ctx.UNITS[id]; if (!u) continue;
  const ids = u.exercises.map((e) => e.id);
  out.units.push({ id, code: u.code, title: u.title, stage: st.label, exercises: ids });
  u.exercises.forEach((e) => { out.exercises[e.id] = { unit: id, unitCode: u.code, title: e.title, kind: e.quiz ? "quiz" : "code", live: !!e.live }; });
  out.exercises[id + "-viva"] = { unit: id, unitCode: u.code, title: "Viva prep", kind: "viva", questions: (u.viva || []).length };
}
process.stdout.write(JSON.stringify(out));
