"""Workshop internals: transport, tracing, simulation, checks, MCP host glue.

Students never import this. The google.genai and mcp packages in this
browser are thin re-implementations that keep the real SDKs' spelling, so
code written here runs unchanged on a laptop with the real packages.
"""
import contextlib
import io
import json
import linecache
import os
import re
import sys
import time
import traceback

API_ROOT = "https://generativelanguage.googleapis.com/v1beta/"

# ---------------------------------------------------------------- events
def emit(kind, data):
    """Send a structured event to the page (protocol log, host chat)."""
    try:
        import js  # only exists inside the browser worker
        js.postMessage(js.JSON.parse(json.dumps(
            {"type": "event", "kind": kind, "data": data}, default=str)))
    except Exception:
        pass


# ---------------------------------------------------------------- tracing
TRACE = {"requests": [], "attempts": 0, "ok_live": 0}
HOST_SESSIONS = []  # one entry per question asked in the Ask tab
SIM = {"active": False, "queue": []}


def reset_trace():
    TRACE["requests"] = []
    TRACE["attempts"] = 0
    TRACE["ok_live"] = 0


def simulate(items):
    """Replace the network with scripted model replies (used by checks).

    Each item is one of:
      {"status": 503}                 an HTTP error
      {"text": "..."}                 a text reply
      {"json": {...}}                 a JSON reply (structured output)
      {"call": {"name":..,"args":..}} a function-call reply
      {"network": True}               a dropped connection
    """
    SIM["active"] = True
    SIM["queue"] = list(items)


def stop_simulation():
    SIM["active"] = False
    SIM["queue"] = []


_STATUS = {400: "INVALID_ARGUMENT", 403: "PERMISSION_DENIED", 404: "NOT_FOUND",
           429: "RESOURCE_EXHAUSTED", 500: "INTERNAL", 502: "BAD_GATEWAY",
           503: "UNAVAILABLE", 504: "DEADLINE_EXCEEDED"}


_STOP = set("a an and are as at be by can do does for from has have how i if in is it its my "
             "of on or so that the their there this to was what when where which who why will "
             "with you your me we our".split())


def fake_embed(text, dim=256):
    """Deterministic stand-in for an embedding: texts sharing content words (and
    synonyms from a tiny table) land close together. Used by simulations only."""
    import hashlib
    import math
    syn = {"tuition": "fees", "fee": "fees", "deadline": "due", "fine": "fees",
           "payment": "fees", "pay": "fees", "paying": "fees", "dues": "fees",
           "mess": "food", "menu": "food", "canteen": "food", "meal": "food",
           "timings": "time", "hours": "time", "open": "time", "hostel": "hostel",
           "late": "due", "mentor": "mentor", "mentors": "mentor"}
    vec = [0.0] * dim
    for w in re.findall(r"[a-z]+", text.lower()):
        if w in _STOP:
            continue
        for token in {w, syn.get(w, w)}:
            h = int(hashlib.md5(token.encode()).hexdigest(), 16)
            vec[h % dim] += 1.0 if (h >> 8) % 2 else -1.0
    n = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / n for v in vec]


SIM_MODELS = [
    {"name": "models/gemini-3.8-flash", "supportedGenerationMethods": ["generateContent", "countTokens"], "inputTokenLimit": 1048576},
    {"name": "models/gemini-3.5-flash-lite", "supportedGenerationMethods": ["generateContent"], "inputTokenLimit": 1048576},
    {"name": "models/gemini-embedding-001", "supportedGenerationMethods": ["embedContent"], "inputTokenLimit": 2048},
]


def _sim_reply(item, path="", body=None):
    if item.get("network"):
        raise ConnectionError("Could not reach generativelanguage.googleapis.com "
                              "(simulated network failure)")
    if path.endswith(":batchEmbedContents"):
        reqs = (body or {}).get("requests", [])
        vecs = item.get("embeddings") or [
            fake_embed(r["content"]["parts"][0]["text"]) for r in reqs]
        if "status" not in item:
            return 200, {"embeddings": [{"values": v} for v in vecs]}
    if path.startswith("models?") and "status" not in item:
        return 200, {"models": item.get("models", SIM_MODELS)}
    if path.endswith(":countTokens") and "status" not in item:
        text = json.dumps((body or {}).get("contents", []))
        return 200, {"totalTokens": item.get("tokens", max(1, len(text) // 4))}
    if "status" in item:
        code = item["status"]
        return code, {"error": {"code": code, "status": _STATUS.get(code, "ERROR"),
                                "message": f"Simulated {code} error"}}
    if "call" in item:
        part = {"functionCall": {"name": item["call"]["name"],
                                 "args": item["call"].get("args", {})}}
    elif "json" in item:
        part = {"text": json.dumps(item["json"])}
    else:
        part = {"text": item.get("text", "(simulated reply)")}
    return 200, {
        "candidates": [{"content": {"role": "model", "parts": [part]},
                        "finishReason": "STOP"}],
        "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 20,
                          "totalTokenCount": 32},
        "modelVersion": "simulated",
    }


def _xhr(method, url, body, headers, timeout_ms):
    from js import XMLHttpRequest  # synchronous XHR is allowed in a worker
    x = XMLHttpRequest.new()
    x.open(method, url, False)
    for k, v in headers.items():
        x.setRequestHeader(k, v)
    if timeout_ms:
        x.timeout = int(timeout_ms)
    try:
        x.send(body)
    except Exception:
        raise ConnectionError("Could not reach generativelanguage.googleapis.com "
                              "(network down, blocked, or timed out)") from None
    if x.status == 0:
        raise ConnectionError("Could not reach generativelanguage.googleapis.com "
                              "(network down, blocked, or timed out)")
    return x.status, x.responseText


LAB = {"resilient": True, "fallback_model": ""}
_BUSY = {429, 500, 502, 503, 504}


def lab_note(text):
    """A visible note from the lab (not from the student's code)."""
    sys.stdout.write(f"[lab] {text}\n")


def request(method, path, body=None, api_key=None, timeout_ms=None):
    """One HTTP call to the Gemini API, or a simulated one.

    Live calls only: when Google says it is busy, the lab retries twice and
    then tries the backup model from Settings, printing a [lab] note each
    time. The real SDK on a laptop does not do this; LU4 Exercise 3 teaches
    students to write it themselves. Simulated calls (used by checks) are
    never retried, so checks see exactly what the student's code does.
    """
    TRACE["attempts"] += 1
    TRACE["requests"].append({"method": method, "path": path,
                              "body": json.loads(json.dumps(body)) if body else None})
    if SIM["active"]:
        if path.endswith((":batchEmbedContents", ":countTokens")) or path.startswith("models?"):
            # Embedding/count/list calls only consume a queued item meant for them.
            q = SIM["queue"]
            item = q.pop(0) if q and ("embeddings" in q[0] or "tokens" in q[0]
                                      or "models" in q[0] or "status" in q[0]) else {}
        else:
            item = SIM["queue"].pop(0) if SIM["queue"] else {"text": "(simulated reply)"}
        return _sim_reply(item, path, body)
    headers = {"x-goog-api-key": api_key or ""}
    if body is not None:
        headers["Content-Type"] = "application/json"
    payload = json.dumps(body) if body is not None else None
    status, text = _xhr(method, API_ROOT + path, payload, headers, timeout_ms)
    if LAB["resilient"]:
        for wait in (2, 5):
            if status not in _BUSY:
                break
            lab_note(f"Gemini answered {status} (busy). Trying again in {wait} s. "
                     "The lab does this for you; LU4 Exercise 3 shows how.")
            time.sleep(wait)
            status, text = _xhr(method, API_ROOT + path, payload, headers, timeout_ms)
        m = re.match(r"models/([^:]+):", path)
        fb = LAB["fallback_model"]
        if status in _BUSY and m and fb and fb != m.group(1):
            lab_note(f"{m.group(1)} is still busy. Using the backup model {fb} "
                     "for this call (change it in Settings).")
            status, text = _xhr(method, API_ROOT + path.replace(m.group(1), fb, 1),
                                payload, headers, timeout_ms)
    if status < 400:
        TRACE["ok_live"] += 1
    try:
        data = json.loads(text) if text else {}
    except ValueError:
        data = {"error": {"code": status, "message": text[:300]}}
    return status, data


# ---------------------------------------------------------------- running code
SERVERS = []  # MCP servers that called .run() in the latest program


def _clean_tb(exc):
    """Traceback limited to the student's own file."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if f.filename == "exercise.py"]
    lines = ["Traceback (most recent call last):\n"]
    lines += traceback.format_list(frames)
    lines += traceback.format_exception_only(type(exc), exc)
    return "".join(lines)


def _register_source(code):
    """Let tracebacks show the student's own lines."""
    linecache.cache["exercise.py"] = (len(code), None, code.splitlines(True), "exercise.py")


def configure(fallback_model=""):
    LAB["fallback_model"] = fallback_model or ""


def run_program(code, api_key="", fallback_model=""):
    """The Run button: execute the student's file as __main__."""
    configure(fallback_model)
    reset_trace()
    stop_simulation()
    SERVERS.clear()
    os.environ["GEMINI_API_KEY"] = api_key or ""
    if not api_key:
        os.environ.pop("GEMINI_API_KEY", None)
    _register_source(code)
    ns = {"__name__": "__main__", "__file__": "exercise.py"}
    try:
        exec(compile(code, "exercise.py", "exec"), ns)
    except SystemExit:
        pass
    except BaseException as e:  # noqa: BLE001 - show every error to the student
        sys.stderr.write(_clean_tb(e))
        return {"ok": False, "error": type(e).__name__, "message": str(e)[:500],
                "servers": _server_summary(), "live": TRACE["ok_live"]}
    return {"ok": True, "servers": _server_summary(), "live": TRACE["ok_live"]}


def _server_summary():
    out = []
    for s in SERVERS:
        out.append({"name": s.name,
                    "tools": [t["name"] for t in s._tool_list()],
                    "resources": [r["uri"] for r in s._resource_list()],
                    "prompts": [p["name"] for p in s._prompt_list()]})
    return out


# ---------------------------------------------------------------- checks
class Checker:
    def __init__(self):
        self.results = []

    def ok(self, label, cond, why=""):
        self.results.append({"label": label, "pass": bool(cond),
                             "why": "" if cond else why})
        return bool(cond)

    def info(self, label):
        self.results.append({"label": label, "pass": None, "why": ""})


class _SleepRecorder:
    def __init__(self):
        self.waits = []

    def __call__(self, s):
        self.waits.append(float(s))


def load(code, name="__check__"):
    """Execute the student's file quietly and return its namespace."""
    SERVERS.clear()
    _register_source(code)
    ns = {"__name__": name, "__file__": "exercise.py"}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, "exercise.py", "exec"), ns)
    ns["__printed__"] = buf.getvalue()
    return ns


def quiet(fn, *a, **kw):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        r = fn(*a, **kw)
    return r, buf.getvalue()


def run_check(code, check_src, api_key=""):
    """The Check button: run hidden tests against the student's file."""
    C = Checker()
    reset_trace()
    stop_simulation()
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key
    rec = _SleepRecorder()
    real_sleep = time.sleep
    time.sleep = rec
    env = {"C": C, "code": code, "load": load, "quiet": quiet,
           "simulate": simulate, "stop_simulation": stop_simulation,
           "TRACE": TRACE, "sleeps": rec, "SERVERS": SERVERS, "json": json,
           "reset_trace": reset_trace, "rpc": direct_rpc,
           "HOST_SESSIONS": HOST_SESSIONS, "find_server": find_server,
           "StApp": lambda *a, **k: StApp(*a, **k), "fake_embed": fake_embed}
    try:
        exec(compile(check_src, "check.py", "exec"), env)
    except AssertionError as e:
        C.ok(str(e) or "A required step failed", False, str(e))
    except BaseException as e:  # noqa: BLE001
        C.ok("Your code ran without crashing", False,
             f"{type(e).__name__}: {str(e)[:300]}")
        sys.stderr.write(_clean_tb(e))
    finally:
        time.sleep = real_sleep
        stop_simulation()
    return C.results


# ---------------------------------------------------------------- MCP glue
_rpc_id = [0]


def direct_rpc(server, method, params=None, log=False):
    """Send one JSON-RPC message to a server, as a host would."""
    _rpc_id[0] += 1
    msg = {"jsonrpc": "2.0", "id": _rpc_id[0], "method": method}
    if params is not None:
        msg["params"] = params
    if log:
        emit("rpc", {"dir": "host → server", "msg": msg})
    resp = server.handle(json.loads(json.dumps(msg)))
    resp = json.loads(json.dumps(resp, default=str))
    if log:
        emit("rpc", {"dir": "server → host", "msg": resp})
    return resp


def find_server(ns):
    """The MCPServer object defined in a student's file."""
    for v in ns.values():
        if type(v).__name__ == "MCPServer":
            return v
    raise AssertionError("No MCPServer object found. Keep the line "
                         "mcp = MCPServer(\"campus\") in your file.")


def current_server():
    if not SERVERS:
        raise RuntimeError("No MCP server is running. Press Run first; your file "
                           "must call mcp.run().")
    return SERVERS[-1]


def inspector(method, params_json="null"):
    """The Inspector panel: one manual JSON-RPC call."""
    params = json.loads(params_json) if params_json else None
    return direct_rpc(current_server(), method, params, log=True)


def host_ask(question, model, api_key="", fallback_model=""):
    """The Ask panel: a minimal host app with a model inside."""
    from _host import Host
    configure(fallback_model)
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key
    return Host(current_server()).ask(question, model)


# ---------------------------------------------------------------- Streamlit
ST = {"target": [[]], "event": {}, "widgets": {}, "chat_widget": None, "secret_key": None}


def st_run(code, api_key="", fallback_model="", event_json="{}", quiet_run=False):
    """One Streamlit 'rerun' of the student's app. event: {"reset": true} for a
    fresh start, {"chat": text}, {"click": key}, or {"widget": key, "value": v}."""
    import streamlit as st
    configure(fallback_model)
    event = json.loads(event_json or "{}")
    if event.get("reset"):
        st.session_state.clear()
        ST["widgets"] = {}
    if "widget" in event:
        ST["widgets"][event["widget"]] = event.get("value", "")
    ST["event"] = event
    ST["secret_key"] = api_key or None
    if api_key:
        os.environ["GEMINI_API_KEY"] = api_key
    else:
        os.environ.pop("GEMINI_API_KEY", None)
    main, side = [], []
    ST["target"] = [main]
    ST["chat_widget"] = None
    st.sidebar = st._Container(side)
    _register_source(code)
    ns = {"__name__": "__main__", "__file__": "exercise.py"}
    err = None
    buf = io.StringIO()
    ctx = contextlib.redirect_stdout(buf) if quiet_run else contextlib.nullcontext()
    try:
        with ctx:
            exec(compile(code, "exercise.py", "exec"), ns)
    except st.StopException:
        pass
    except BaseException as e:  # noqa: BLE001
        if not quiet_run:
            sys.stderr.write(_clean_tb(e))
        err = f"{type(e).__name__}: {e}"
        main.append({"type": "alert", "level": "error", "text": err})
    return {"elements": main, "sidebar": side, "chat": ST["chat_widget"], "error": err,
            "live": TRACE["ok_live"], "state_keys": list(st.session_state.keys())}


class StApp:
    """Used by checks: drive a Streamlit app the way a user would."""

    def __init__(self, code, secret="test-key"):
        self.code = code
        self.secret = secret
        self.last = st_run(code, secret, "", json.dumps({"reset": True}), quiet_run=True)

    def chat(self, text):
        self.last = st_run(self.code, self.secret, "", json.dumps({"chat": text}), quiet_run=True)
        return self.last

    def rerun(self):
        self.last = st_run(self.code, self.secret, "", "{}", quiet_run=True)
        return self.last

    def flat(self, els=None):
        """Every element, with chat bubbles flattened: [(type, role, text)]."""
        out = []
        for e in (self.last["elements"] if els is None else els):
            if e["type"] == "chat":
                for c in e["children"]:
                    out.append(("chat", e["role"], c.get("text", "")))
            else:
                out.append((e["type"], e.get("level", ""), e.get("text", "")))
        return out
