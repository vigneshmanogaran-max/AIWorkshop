// Runs Python (Pyodide) off the main thread. Injected: PYODIDE_URL, PY_FILES.
let py = null;
let lab = null;

function post(m) { self.postMessage(m); }

async function init() {
  post({ type: "status", text: "Loading Python…" });
  importScripts(PYODIDE_URL + "pyodide.js");
  py = await loadPyodide({ indexURL: PYODIDE_URL });
  py.setStdout({ batched: (s) => post({ type: "stdout", text: s + "\n" }) });
  py.setStderr({ batched: (s) => post({ type: "stderr", text: s + "\n" }) });
  post({ type: "status", text: "Loading libraries…" });
  await py.loadPackage(["pydantic"], { messageCallback: () => {} });
  for (const [path, src] of Object.entries(PY_FILES)) {
    const dir = path.split("/").slice(0, -1).join("/");
    if (dir) py.FS.mkdirTree(dir);
    py.FS.writeFile(path, src);
  }
  py.runPython("import sys, importlib; importlib.invalidate_caches(); import _lab, _host");
  lab = py.pyimport("_lab");
  post({ type: "ready" });
}

function toJs(v) {
  if (v && typeof v.toJs === "function") {
    const out = v.toJs({ dict_converter: Object.fromEntries, create_pyproxies: false });
    v.destroy();
    return out;
  }
  return v;
}

const ready = init().catch((e) => post({ type: "fatal", text: String(e && e.message || e) }));

self.onmessage = async (ev) => {
  await ready;
  const m = ev.data;
  try {
    let result;
    if (m.cmd === "run") result = toJs(lab.run_program(m.code, m.key || "", m.fallback || ""));
    else if (m.cmd === "check") result = toJs(lab.run_check(m.code, m.check, m.key || ""));
    else if (m.cmd === "inspect") result = toJs(lab.inspector(m.method, JSON.stringify(m.params ?? null)));
    else if (m.cmd === "st") result = toJs(lab.st_run(m.code, m.key || "", m.fallback || "", JSON.stringify(m.event || {})));
    else if (m.cmd === "ask") result = lab.host_ask(m.q, m.model, m.key || "", m.fallback || "");
    post({ type: "done", id: m.id, result });
  } catch (e) {
    const msg = String(e && e.message || e);
    // Show only the last line of a Python traceback from internals.
    const lines = msg.trim().split("\n");
    post({ type: "error", id: m.id, message: lines[lines.length - 1] });
  }
};
