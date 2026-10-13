import re
simulate([{"text": '{"name": "Arjun K", "skills": ["Python"], "score": 8, "comment": "ok"}'}])
ns = load(code)
reqs = TRACE["requests"]
C.ok("Your program sends one request", len(reqs) == 1, f"It sent {len(reqs)}.")
body = reqs[0]["body"] if reqs else {}
sys_text = json.dumps(body.get("systemInstruction", "")).lower()
msg_text = json.dumps(body.get("contents", "")).lower()
C.ok("The stable parts go in a system instruction", "systeminstruction" in json.dumps(body).lower(),
     "Pass config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, ...).")
C.ok("Role: it says who the model is (\"You are … mentor\")",
     "you are" in sys_text and re.search(r"mentor|recruit|placement|career", sys_text),
     "Start with a role, for example: You are a placement mentor at …")
C.ok("Task: it asks for a score from 1 to 10",
     "score" in sys_text and "1" in sys_text and "10" in sys_text,
     "Say what to do and the scale: score from 1 to 10.")
C.ok("Constraint: it forbids inventing skills", "invent" in sys_text,
     "Add a rule such as: never invent skills the student did not list.")
C.ok("Constraint: it limits the comment's length", re.search(r"\d+\s*words", sys_text),
     "Add a length limit, for example: comment under 100 words.")
C.ok("Example: it shows one model answer in JSON", "{" in sys_text and "score" in sys_text,
     "Include one example résumé and the JSON answer you'd want.")
C.ok("The example uses a different résumé from the one being scored", "arjun" not in sys_text,
     "Don't put Arjun's résumé in the system instruction; it is the context for this call.")
C.ok("The résumé (context) travels in the message", "arjun" in msg_text,
     "Keep contents=message.")
temp = body.get("generationConfig", {}).get("temperature")
C.ok("Temperature is low (0.3 or less) for consistent scoring",
     temp is not None and temp <= 0.3, f"Temperature is {temp}. Set temperature=0.2.")
