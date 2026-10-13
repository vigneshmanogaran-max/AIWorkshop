simulate([{"text": "Tuesday and Thursday, 3-5 pm."}, {"text": "I don't know."}])
ns = load(code)
reset_trace()
p = ns["build_prompt"]("Where is the placement cell?")
C.ok("build_prompt makes no API call (orchestration is plain code)", TRACE["attempts"] == 0,
     "Only call_model should talk to the API.")
C.ok("The prompt carries the campus note", "Block B" in p and "8 am" in p,
     "Include CAMPUS_NOTE in the prompt.")
C.ok("The prompt carries the question", "placement cell" in p.lower(), "Include the question.")
C.ok("The prompt tells the model to stay inside the note and admit gaps",
     ("only" in p.lower()) and ("know" in p.lower()),
     "Add a rule such as: answer ONLY from the note; if it doesn't cover it, say you don't know.")
simulate([{"text": "Block B, first floor."}])
reset_trace()
a = ns["call_model"]("test prompt")
C.ok("call_model sends the prompt to the model and returns its text",
     TRACE["attempts"] == 1 and a == "Block B, first floor.",
     f"It made {TRACE['attempts']} call(s) and returned {a!r}.")
C.ok("Both questions are shown with answers", "3-5 pm" in ns["__printed__"] and "don't know" in ns["__printed__"],
     "Run the loop at the bottom unchanged.")
