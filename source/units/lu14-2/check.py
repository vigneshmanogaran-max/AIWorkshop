ns = load(code)
srv = find_server(ns)


def call(name, campus):
    r = rpc(srv, "tools/call", {"name": name, "arguments": {"campus": campus}})["result"]
    return r.get("isError"), "".join(c.get("text", "") for c in r.get("content", []))


err, text = call("open_vacancies", "lpu")
C.ok("Normal input still works: 'lpu' → 5", not err and text == "5", f"Got {text!r}.")
err, text = call("open_vacancies", " LPU ")
C.ok("Messy input is cleaned: ' LPU ' → 5", not err and text == "5",
     f"Got {text!r}. Trim spaces and lower-case before the lookup.")
err, text = call("open_vacancies", "vellore")
C.ok("An unknown campus returns an error the model can act on (lists the valid codes)",
     err and "lpu" in text and "kare" in text and "Error executing" not in text,
     f"The model sees {text!r}. Raise ToolError listing the valid codes.")
err, text = call("mentors_joining_this_week", "lpu'; drop table")
C.ok("A badly shaped input is refused with a clear message",
     err and "Error executing" not in text and len(text) > 10,
     f"The model sees {text!r}. Check the shape with re.fullmatch and raise ToolError.")
C.ok("No unexpected Python errors were raised inside the server", not srv.server_log,
     f"The server logged: {srv.server_log[:2]}")
tools = rpc(srv, "tools/list")["result"]["tools"]
ro = {t["name"]: t.get("annotations", {}).get("readOnlyHint") for t in tools}
C.ok("Both tools are labelled read-only for the host",
     len(ro) >= 2 and all(v is True for v in ro.values()),
     f"readOnlyHint per tool: {ro}. Use @mcp.tool(annotations=READ_ONLY).")
