ns = load(code)
srv = ns["server"]
for name, method in [("INIT", "initialize"), ("LIST_TOOLS", "tools/list"), ("CALL", "tools/call"), ("READ", "resources/read")]:
    m = ns.get(name) or {}
    ok_shape = m.get("jsonrpc") == "2.0" and isinstance(m.get("id"), int) and m.get("method") == method
    C.ok(f"{name} is a JSON-RPC 2.0 request for {method}", ok_shape,
         f"{name} is {m!r}. It needs \"jsonrpc\": \"2.0\", a numeric \"id\" and \"method\": \"{method}\".")
p = (ns.get("INIT") or {}).get("params", {})
C.ok("The handshake names a protocol version and the client",
     bool(p.get("protocolVersion")) and isinstance(p.get("clientInfo"), dict) and "capabilities" in p,
     f"INIT params: {p}.")
ids = [(ns.get(n) or {}).get("id") for n in ("INIT", "LIST_TOOLS", "CALL", "READ")]
C.ok("Each request has its own id (so replies can be matched)", len(set(ids)) == 4, f"ids: {ids}.")
r = srv.handle(json.loads(json.dumps(ns.get("CALL") or {}))) or {}
text = "".join(c.get("text", "") for c in (r.get("result") or {}).get("content", []))
C.ok("Your tools/call gets 5 back for lpu", text == "5" and not (r.get("result") or {}).get("isError"),
     f"The server answered: {json.dumps(r)[:160]}")
r = srv.handle(json.loads(json.dumps(ns.get("READ") or {}))) or {}
C.ok("Your resources/read returns the campus list", "kare" in json.dumps(r.get("result", {})),
     f"The server answered: {json.dumps(r)[:160]}")
