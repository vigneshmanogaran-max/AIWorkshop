simulate([{"json": {"name": n, "skills": sk, "score": 5, "comment": "c"}} for n, sk in [
    ("Arjun K", ["Python", "SQL"]), ("Meena V", ["Statistics", "Python"]),
    ("Rahul P", ["AutoCAD"]), ("Divya S", ["Excel"]), ("Karthik R", ["Arduino"])]])
ns = load(code)
f = ns["invented_skills"]
cases = [
    ((["Python", "SQL"], "Knows Python and sql."), [], "case doesn't matter"),
    ((["Python", "Docker"], "Python only."), ["Docker"], "finds one invented skill"),
    ((["Power BI"], "Built power bi dashboards."), [], "multi-word skills"),
    (([" Excel "], "Excel, Tally."), [], "spaces around a skill"),
    ((["Kubernetes", "Python", "AWS"], "Python, C."), ["Kubernetes", "AWS"], "keeps the original order"),
    (([], "Anything."), [], "an empty list"),
]
for (args, want, label) in cases:
    try:
        got = f(*args)
    except Exception as e:  # noqa: BLE001
        got = f"error: {type(e).__name__}"
    C.ok(f"invented_skills: {label}", got == want,
         f"invented_skills{args} returned {got!r}; expected {want!r}.")
C.ok("The batch flags Meena's invented 'Python'", "INVENTED: Python" in ns["__printed__"],
     "Run the batch: Meena's résumé has no Python, so it should be flagged.")
