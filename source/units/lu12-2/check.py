simulate([{"call": {"name": "list_students_below", "args": {"threshold": 75}}},
          {"call": {"name": "get_fees_due", "args": {"student_id": "S101"}}},
          {"text": "S101 owes Rs 12,000."}])
try:
    ns = load(code)
    err = None
except Exception as e:  # noqa: BLE001
    ns, err = {"__printed__": "", "NOTE": ""}, e
C.ok("The model comes from init_chat_model(\"provider:model\")", "init_chat_model(" in code and err is None,
     f"Your file stopped with {type(err).__name__}: {err}" if err else "Use init_chat_model(\"google_genai:gemini-3.8-flash\").")
out = ns["__printed__"]
C.ok("Every step is printed, including the tool requests", "wants list_students_below" in out and "wants get_fees_due" in out,
     "Loop over agent.stream(..., stream_mode=\"updates\") and print tool calls.")
C.ok("Tool results are printed too (the tools node)", "tools:" in out, "Print messages from the tools node as well.")
C.ok("The final answer appears as the last model step", out.strip().splitlines()[-1:] and "12,000" in out.strip().splitlines()[-1],
     "The last line should be the model's answer.")
note = (ns.get("NOTE") or "").strip()
C.ok("Your note says what LangChain did for you and what it hid", len(note.split()) >= 25 and "hid" in note.lower(),
     "Write at least two sentences: what it saved you, and what it hid (use the word 'hid' or 'hidden').")
