BUGGY = "```python\ndef grade(marks):\n    if marks > 90: return 'A'\n    if marks >= 75: return 'B'\n    if marks >= 60: return 'C'\n    if marks >= 40: return 'D'\n    return 'F'\n```"
GOOD = ("```python\ndef grade(marks):\n    if not 0 <= marks <= 100: raise ValueError('marks out of range')\n"
        "    for cut, g in ((90, 'A'), (75, 'B'), (60, 'C'), (40, 'D')):\n        if marks >= cut: return g\n    return 'F'\n```")
simulate([{"text": BUGGY}, {"text": GOOD}])
ns = load(code)
spec = ns.get("SPEC", "")
for part in ("INPUT", "OUTPUT", "RULES", "DONE WHEN"):
    C.ok(f"The spec includes {part}", part in spec.upper(), f"Add a line starting with {part}:")
C.ok("The spec states the out-of-range rule", "valueerror" in spec.lower(),
     "Say what happens for marks below 0 or above 100.")
reqs = TRACE["requests"]
C.ok("After failing tests, it asks the model again (Refine)", len(reqs) == 2,
     f"It sent {len(reqs)} request(s). Send the failures back with chat.send_message.")
if len(reqs) >= 2:
    second = json.dumps(reqs[1]["body"]["contents"])
    C.ok("The refinement quotes the exact test failure", "grade(90)" in second,
         "Include the failure messages from verify() in your message.")
    C.ok("It keeps the conversation (the model sees its own first attempt)", "marks > 90" in second,
         "Use the same chat object so history is resent.")
C.ok("It stops as soon as the tests pass", "all tests pass" in ns["__printed__"] and len(reqs) == 2,
     "Break out of the loop when verify() returns no failures.")
simulate([{"text": BUGGY}] * 5)
ns2 = load(code)
C.ok("When the model never gets it right, it gives up after MAX_ROUNDS",
     len(TRACE["requests"]) - 2 == 3 and "giving up" in ns2["__printed__"].lower(),
     f"It made {len(TRACE['requests']) - 2} request(s). Stop at MAX_ROUNDS and print 'Giving up'.")
