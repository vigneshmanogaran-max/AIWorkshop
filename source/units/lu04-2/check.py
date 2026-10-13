simulate([{"text": "Start with Python, then data structures."},
          {"text": "About three months for a second-year student."}])
ns = load(code)
reqs = TRACE["requests"]
C.ok("Two questions make two requests", len(reqs) == 2, f"Your program sent {len(reqs)}.")
if len(reqs) == 2:
    second = reqs[1]["body"]["contents"]
    roles = [c.get("role") for c in second]
    C.ok("The second request resends the first question",
         "second-year" in json.dumps(second),
         "The model only knows what you send. Pass contents=history, not just the new question.")
    C.ok("It also resends the model's first answer (roles: user, model, user)",
         roles == ["user", "model", "user"],
         f"The second request's roles were {roles}. Append the model's reply with role 'model'.")
hist = ns.get("history", [])
C.ok("history holds all 4 messages afterwards", len(hist) == 4,
     f"history has {len(hist)} entries.")
C.ok("ask() returns the reply text", "three months" in ns["__printed__"],
     "Return reply.text from ask().")
