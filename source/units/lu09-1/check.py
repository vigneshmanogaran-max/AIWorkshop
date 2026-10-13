simulate([{"call": {"name": "get_fees_due", "args": {"student_id": "KAL101"}}},
          {"text": "Student KAL101 still owes Rs 12,500."}])
ns = load(code)
reqs = TRACE["requests"]
decls = (reqs[0]["body"].get("tools") or [{}])[0].get("functionDeclarations", []) if reqs else []
d = decls[0] if decls else {}
C.ok("The tool menu goes out with the question", d.get("name") == "get_fees_due", f"Declarations sent: {decls}.")
C.ok("The tool has a description the model can act on", len(d.get("description", "")) >= 20,
     "Describe what the tool does in one line, with units (INR).")
sch = d.get("parametersJsonSchema", {})
C.ok("Its inputs are described: a required string student_id",
     sch.get("properties", {}).get("student_id", {}).get("type") == "string" and "student_id" in sch.get("required", []),
     f"Schema sent: {sch}.")
C.ok("After the model's request, your code calls the model a second time", len(reqs) == 2, f"{len(reqs)} request(s).")
if len(reqs) == 2:
    c2 = reqs[1]["body"]["contents"]
    roles = [c["role"] for c in c2]
    C.ok("The second call includes the model's own request (role model, functionCall)",
         any(c["role"] == "model" and any("functionCall" in p for p in c["parts"]) for c in c2),
         f"Roles sent: {roles}. Append first.candidates[0].content to history.")
    fr = [p["functionResponse"] for c in c2 for p in c["parts"] if "functionResponse" in p]
    C.ok("…and your result: the real amount, 12500", fr and "12500" in json.dumps(fr[0].get("response")),
         f"Function responses sent: {fr}. Run get_fees_due and send what it returns.")
C.ok("The final answer is printed", "12,500" in ns["__printed__"], "print(final.text).")
