simulate([
    {"json": {"name": "Arjun K", "skills": ["Python", "SQL"], "score": 8, "comment": "Good fit."}},
    {"json": {"name": "Meena V", "skills": ["Statistics"], "score": 11, "comment": "Out of range!"}},
    {"json": {"name": "Rahul P", "skills": ["AutoCAD"], "score": 2, "comment": "Weak fit."}},
])
try:
    ns = load(code)
    crashed = None
except Exception as e:  # noqa: BLE001
    ns, crashed = {"__printed__": ""}, e
reqs = TRACE["requests"]
gen = reqs[0]["body"].get("generationConfig", {}) if reqs else {}
schema = gen.get("responseJsonSchema", {})
props = schema.get("properties", {})
C.ok("The API is asked for JSON only (response_mime_type)",
     gen.get("responseMimeType") == "application/json",
     'Add response_mime_type="application/json" to the config.')
C.ok("A schema is sent with the request (response_schema=ResumeScore)", bool(schema),
     "Add response_schema=ResumeScore to the config.")
C.ok("The schema has name, skills, score and comment",
     set(props) >= {"name", "skills", "score", "comment"},
     f"The schema has {sorted(props)}.")
sk = props.get("skills", {})
C.ok("skills is a list of strings",
     sk.get("type") == "array" and sk.get("items", {}).get("type") == "string",
     "Declare skills: list[str].")
sc = props.get("score", {})
C.ok("score is a whole number limited to 1–10",
     sc.get("type") == "integer" and sc.get("minimum") == 1 and sc.get("maximum") == 10,
     "Declare score: int = Field(ge=1, le=10).")
C.ok("All three résumés are scored", len(reqs) == 3, f"{len(reqs)} request(s) were sent.")
C.ok("A reply that breaks the contract (score 11) doesn't crash the program",
     crashed is None and "could not parse" in ns["__printed__"].lower(),
     f"Your program crashed with {type(crashed).__name__}: {crashed}" if crashed
     else 'When reply.parsed is None, print "Could not parse:" and continue.')
C.ok("Valid replies print as table rows", "Arjun K" in ns["__printed__"] and "Rahul P" in ns["__printed__"],
     "Print one row per parsed result.")
