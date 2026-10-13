C.ok("No API key is written in your code", "AIza" not in code,
     "Delete the key from the file. The workshop passes it in as GEMINI_API_KEY.")
simulate([{"text": "Recursion is when a function calls itself on a smaller problem."}])
ns = load(code)
out = ns["__printed__"]
reqs = TRACE["requests"]
C.ok("Your program sends one request to the model", len(reqs) == 1,
     f"It sent {len(reqs)}. Call generate_content exactly once.")
if reqs:
    body = json.dumps(reqs[0]["body"]).lower()
    C.ok("The request asks about recursion", "recursion" in body,
         "Pass the recursion question as contents=...")
    C.ok("It uses the model named in MODEL", ns.get("MODEL", "") in reqs[0]["path"],
         "Use model=MODEL rather than typing the name twice.")
C.ok("You print the reply's text", "calls itself" in out,
     "print(reply.text) so the answer appears.")
C.ok("You print the token counts (in, out, total)",
     "12" in out and "20" in out and "32" in out,
     "Print prompt_token_count, candidates_token_count and total_token_count.")
