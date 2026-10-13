import langchain.agents as la
la.LAST["config"] = None
simulate([{"call": {"name": "list_students_below", "args": {"threshold": 75}}},
          {"call": {"name": "get_fees_due", "args": {"student_id": "S101"}}},
          {"call": {"name": "get_fees_due", "args": {"student_id": "S104"}}},
          {"text": "S101 owes Rs 12,000 and S104 owes Rs 4,500."}])
ns = load(code)
reqs = TRACE["requests"]
decls = {d["name"]: d for t in ((reqs[0]["body"].get("tools") if reqs else None) or []) for d in t.get("functionDeclarations", [])}
C.ok("All three functions reach the model as tools", set(decls) >= {"get_fees_due", "get_attendance", "list_students_below"},
     f"Tools the model saw: {sorted(decls)}. Mark each with @tool and pass them to create_agent.")
C.ok("Each tool's description comes from its docstring",
     all(len(decls.get(n, {}).get("description", "")) >= 15 for n in decls) and decls,
     "Write a docstring for every tool: the model reads it to choose.")
th = decls.get("list_students_below", {}).get("parametersJsonSchema", {}).get("properties", {}).get("threshold", {})
C.ok("Type hints become the input schema (threshold is an integer)", th.get("type") == "integer",
     f"threshold's schema: {th}. Add the hint threshold: int.")
C.ok("The framework ran the loop: 4 model calls for 3 tool steps", len(reqs) == 4, f"{len(reqs)} model calls.")
cfg = la.LAST["config"] or {}
C.ok("A step limit is set with recursion_limit", 0 < (cfg.get("recursion_limit") or 0) <= 30,
     f"Config passed to invoke: {cfg}. Pass {{\"recursion_limit\": 12}}.")
C.ok("The final answer is printed", "4,500" in ns["__printed__"], "print(result[\"messages\"][-1].text)")
