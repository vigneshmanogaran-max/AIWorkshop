simulate([{"text": "teaching,positive"}, {"text": "facilities,negative"}, {"text": "food,neutral"}])
ns = load(code)
C.ok("The whole pipeline runs on the sample feedback", "teaching" in ns["__printed__"], "Run it and read the output.")
ci = ns["clean_input"]
reset_trace()
C.ok("Blank feedback is skipped", ci("   ") is None, f"clean_input('   ') returned {ci('   ')!r}.")
C.ok("Feedback over 1000 characters is skipped", ci("x" * 1001) is None, "Reject anything longer than 1000 characters.")
C.ok("Feedback with a 10-digit phone number is skipped",
     ci("Call me on 9876543210 about the hostel.") is None,
     "Use re.search(r\"\\d{10}\", text) and return None when it matches.")
C.ok("Normal feedback is trimmed and kept", ci("  Mess food is fine.  ") == "Mess food is fine.",
     f"clean_input returned {ci('  Mess food is fine.  ')!r}.")
C.ok("clean_input never calls the model", TRACE["attempts"] == 0, "Cleaning is plain code.")
ck = ns["check_label"]
cases = [("facilities,negative", ["facilities", "negative"], "a clean label is accepted"),
         ("  Teaching , POSITIVE ", ["teaching", "positive"], "case and spaces are tidied"),
         ("Facilities - negative", ["needs_review", "needs_review"], "a wrong format goes to review"),
         ("WiFi,bad", ["needs_review", "needs_review"], "words off the allowed lists go to review"),
         ("food,neutral,urgent", ["needs_review", "needs_review"], "extra parts go to review"),
         ("", ["needs_review", "needs_review"], "an empty reply goes to review")]
for raw, want, label in cases:
    try:
        got = list(ck(raw))
    except Exception as e:  # noqa: BLE001
        got = f"error {type(e).__name__}"
    C.ok(f"check_label: {label}", got == want, f"check_label({raw!r}) returned {got!r}; expected {want!r}.")
reset_trace()
simulate([{"text": "food,neutral"}])
quiet(ns["label"], "   ")
C.ok("Skipped feedback costs nothing (no API call)", TRACE["attempts"] == 0, "label() must stop before ask_model.")
