"""LU2 · Exercise 2: Specify, Generate, Verify, Refine."""
import re

from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()

# ---------------- 1. SPECIFY ----------------
SPEC = """Write a Python function grade(marks).
INPUT: marks, an int from 0 to 100.
OUTPUT: a letter grade as a one-character string.
RULES: 90 and above A; 75 and above B; 60 and above C; 40 and above D;
below 40 F. Marks below 0 or above 100 raise ValueError.
Standard library only. No input() or print().
DONE WHEN: grade(90) == "A", grade(89) == "B", grade(39) == "F",
and grade(101) raises ValueError."""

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
    if round_no == MAX_ROUNDS:
        print("Giving up: fix it by hand or improve the spec.")
        break
    reply = chat.send_message(
        "These tests failed:\n" + "\n".join(failures)
        + "\nFix the function. Reply with only the code in a ```python block.")
