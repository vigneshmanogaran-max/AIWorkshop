"""LU2 · Exercise 2: the agent loop in miniature — Specify, Generate, Verify, Refine.

A real coding agent (Claude Code, Gemini CLI) runs this loop for you across
many files. Here you run it by hand for one function, so you see every step.
"""
import re

from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()

# ---------------- 1. SPECIFY ----------------
# TODO 1: finish the spec. It needs four labelled parts:
#   INPUT:     what the function receives
#   OUTPUT:    what it returns
#   RULES:     the grade bands (90+ A, 75+ B, 60+ C, 40+ D, else F) and that
#              marks below 0 or above 100 raise ValueError
#   DONE WHEN: how we'll know it's finished (the tests below pass)
SPEC = """Write a Python function grade(marks)."""

# ---------------- 3. VERIFY: tests written BEFORE seeing any code ----------------
TESTS = [(95, "A"), (90, "A"), (89, "B"), (75, "B"), (60, "C"), (40, "D"), (39, "F"), (0, "F")]


def verify(source):
    """Run the generated code against TESTS. Return a list of failure messages."""
    ns = {}
    try:
        exec(source, ns)
        grade = ns["grade"]
    except Exception as e:  # noqa: BLE001
        return [f"the code does not run: {type(e).__name__}: {e}"]
    failures = [f"grade({m}) returned {grade(m)!r}, expected {want!r}"
                for m, want in TESTS if grade(m) != want]
    for bad in (-1, 101):
        try:
            grade(bad)
            failures.append(f"grade({bad}) should raise ValueError")
        except ValueError:
            pass
    return failures


def extract_code(text):
    """Pull the code out of a ```python ... ``` block in the reply."""
    m = re.search(r"```(?:python)?\n(.*?)```", text or "", re.S)
    return m.group(1) if m else (text or "")


# ---------------- 2. GENERATE and 4. REFINE ----------------
chat = client.chats.create(model=MODEL)  # keeps the conversation, so refinements build on it
reply = chat.send_message(SPEC + "\nReply with only the code in a ```python block.")
MAX_ROUNDS = 3
for round_no in range(1, MAX_ROUNDS + 1):
    source = extract_code(reply.text)
    failures = verify(source)
    if not failures:
        print(f"Round {round_no}: all tests pass.\n\n{source}")
        break
    print(f"Round {round_no}: {len(failures)} failure(s)")
    # TODO 2: REFINE. Send the exact failures back with chat.send_message(...),
    #         asking for a corrected version in a ```python block.
    #         On the last round, print "Giving up" instead of asking again.
    break
