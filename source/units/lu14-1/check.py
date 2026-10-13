ns = load(code)
srv = find_server(ns)
init = rpc(srv, "initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                               "clientInfo": {"name": "check", "version": "1"}})
C.ok("The server answers 'initialize' and calls itself 'campus'",
     init.get("result", {}).get("serverInfo", {}).get("name") == "campus",
     "Keep mcp = MCPServer(\"campus\").")
tools = {t["name"]: t for t in rpc(srv, "tools/list")["result"]["tools"]}
C.ok("tools/list shows both tools",
     {"open_vacancies", "mentors_joining_this_week"} <= set(tools),
     f"The host sees: {sorted(tools)}. Put @mcp.tool() above mentors_joining_this_week.")
m = tools.get("mentors_joining_this_week", {})
C.ok("mentors_joining_this_week has a useful docstring (25+ characters)",
     len(m.get("description", "")) >= 25,
     f"The model reads this to decide when to call the tool. Yours: {m.get('description', '')!r}")
C.ok("Its input schema asks for campus as text",
     m.get("inputSchema", {}).get("properties", {}).get("campus", {}).get("type") == "string",
     "Keep the type hint: campus: str.")


def call(name, args):
    r = rpc(srv, "tools/call", {"name": name, "arguments": args})["result"]
    return r.get("isError"), "".join(c.get("text", "") for c in r.get("content", []))


err, text = call("open_vacancies", {"campus": "lpu"})
C.ok("tools/call open_vacancies('lpu') returns 5", not err and text == "5", f"Got {text!r}.")
err, text = call("mentors_joining_this_week", {"campus": "srm-ap"})
C.ok("tools/call mentors_joining_this_week('srm-ap') returns Asha R and Karthik S",
     not err and "Asha R" in text and "Karthik S" in text, f"Got {text!r}.")
res = rpc(srv, "resources/read", {"uri": "campus://list"})
txt = json.dumps(res.get("result", res.get("error")))
C.ok("Resource campus://list lists srm-ap, lpu and kare",
     "result" in res and all(c in txt for c in ("srm-ap", "lpu", "kare")),
     f"The host got: {txt[:120]}. Add @mcp.resource(\"campus://list\").")
pr = rpc(srv, "prompts/get", {"name": "weekly_hiring_note", "arguments": {"campus": "lpu"}})
C.ok("Prompt weekly_hiring_note('lpu') returns a request that mentions lpu",
     "result" in pr and "lpu" in json.dumps(pr["result"]).lower(),
     f"The host got: {json.dumps(pr.get('error', pr.get('result')))[:120]}. Add @mcp.prompt().")
