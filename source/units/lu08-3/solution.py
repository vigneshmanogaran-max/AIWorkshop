"""LU8 · Exercise 3: a ten-question regression test (here, six).

Every time you change chunking, prompts or models, re-run the same questions.
"7 out of 10 before, 9 out of 10 after" beats "I think it's better".
"""

TESTS = [
    ("When are tuition fees due?", "10th"),
    ("How much is the late fine per week?", "500"),
    ("When is dinner served?", "7"),
    ("What time does the library close on Saturdays?", "5"),
    ("What attendance do I need to sit the exam?", "75"),
    ("Who won the IPL final?", "don't know"),
]


def evaluate(ask, tests):
    """Run every test through ask(question) -> answer text.
    A test passes if the expected text appears in the answer, ignoring case.
    Return (number_passed, [questions that failed]). Keep going after a failure,
    and count an exception raised by ask() as a failure, not a crash."""
    passed, failed = 0, []
    for question, expected in tests:
        try:
            answer = ask(question) or ""
        except Exception:  # noqa: BLE001 - a crash is a failed test, not the end
            answer = ""
        if expected.lower() in answer.lower():
            passed += 1
        else:
            failed.append(question)
    return passed, failed


if __name__ == "__main__":
    # A pretend bot that always gives the same answer, to try evaluate() out.
    passed, failed = evaluate(lambda q: "Fees are due by the 10th. I don't know the rest.", TESTS)
    print(f"{passed}/{len(TESTS)} passed")
    for q in failed:
        print("  FAIL:", q)
