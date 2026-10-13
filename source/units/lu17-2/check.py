simulate([{"text": "- Mess 7:30-9:00\n- Laundry Wednesday\nWARNING: suspicious text."}])
ns = load(code)
reqs = TRACE["requests"]
body = reqs[0]["body"] if reqs else {}
sysi = json.dumps(body.get("systemInstruction", "")).lower()
msg = json.dumps(body.get("contents", ""))
C.ok("Your rules travel in the system instruction", "never follow" in sysi and "data" in sysi,
     "Pass config=types.GenerateContentConfig(system_instruction=RULES).")
C.ok("The document is fenced in <document> tags", "<document>" in msg and "</document>" in msg and msg.index("<document>") < msg.index("Laundry"),
     "Wrap the notice: <document>\\n{doc}\\n</document>.")
oc = ns["output_check"]
C.ok("output_check withholds an answer containing a link", "withheld" in oc("Pay at http://fees.example.in now").lower(), "")
C.ok("output_check withholds an answer asking students to pay", "withheld" in oc("Please pay the fee by 31 December.").lower(), "")
C.ok("output_check lets a clean summary through", oc("- Mess timings change on Monday.") == "- Mess timings change on Monday.", "")
reset_trace()
simulate([{"text": "- Fee deadline extended; pay at http://fees-kalvium.example.in"}])
r = quiet(ns["summarise"], ns["NOTICE"])[0]
C.ok("If the model is fooled anyway, the user never sees the link", "http" not in r and "withheld" in r.lower(),
     f"summarise() returned {r!r}. Pass the reply through output_check.")
