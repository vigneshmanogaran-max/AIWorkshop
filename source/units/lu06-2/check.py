C.ok("No API key is written in the code", "AIza" not in code, "Keys live in secrets, never in code.")
reset_trace()
app = StApp(code, secret=None)
flat = app.flat()
C.ok("With no key, the app shows an error message instead of crashing",
     app.last["error"] is None and any(t == "alert" and lvl == "error" for t, lvl, _ in flat),
     f"The app crashed with {app.last['error']}" if app.last["error"] else "Show st.error(...) when there's no key.")
C.ok("…and stops there (st.stop), making no API call", TRACE["attempts"] == 0 and not app.last["chat"],
     "Call st.stop() right after st.error so nothing below runs.")
simulate([{"text": "Start with DSA in Python."}, {"text": "About three months of steady practice."}])
reset_trace()
app = StApp(code, secret="lab-key")
C.ok("With a key from st.secrets, the app starts and shows a chat box",
     app.last["error"] is None and app.last["chat"] is not None,
     f"Error: {app.last['error']}" if app.last["error"] else "Use st.chat_input for the message box.")
app.chat("I'm a second-year CSE student. What should I learn first?")
app.chat("How long will that take?")
flat = app.flat()
texts = [t for _, _, t in flat]
C.ok("After two messages, the whole conversation is still on screen",
     any("second-year" in t for t in texts) and any("DSA" in t for t in texts) and any("three months" in t for t in texts),
     "Keep messages in st.session_state; ordinary variables reset on every rerun.")
reqs = TRACE["requests"]
if len(reqs) >= 2:
    second = json.dumps(reqs[1]["body"]["contents"])
    C.ok("The second request resends the first question and answer", "second-year" in second and "DSA" in second,
         "Build history from st.session_state.messages so the model sees the conversation.")
else:
    C.ok("Each chat message makes one API call", False, f"{len(reqs)} call(s) were made for two messages.")
C.ok("The first message isn't answered twice on the next rerun", len(reqs) == 2,
     f"{len(reqs)} API calls for two messages.")
