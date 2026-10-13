"""LU11 · Exercise 2: long-term facts and resumable task state."""
import json
import os

FACTS_FILE = "facts.json"
STATE_FILE = "reminder_state.json"


def load_facts():
    """Return the saved list of facts, or [] if there's no file yet."""
    if not os.path.exists(FACTS_FILE):
        return []
    with open(FACTS_FILE, encoding="utf-8") as f:
        return json.load(f)


def remember(fact):
    """Add a fact (no duplicates) and save the list to FACTS_FILE."""
    facts = load_facts()
    if fact not in facts:
        facts.append(fact)
        with open(FACTS_FILE, "w", encoding="utf-8") as f:
            json.dump(facts, f, indent=2)


def system_instruction(facts):
    lines = "\n".join(f"- {f}" for f in facts) or "- (nothing yet)"
    return f"You are a placement mentor. What you know about this student:\n{lines}"


def send_reminders(students, send):
    """Call send(student) for each student NOT already done, saving
    {"done": [...]} to STATE_FILE after EVERY successful send. If send()
    raises, let it raise: the saved state lets the next run resume."""
    done = []
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            done = json.load(f)["done"]
    for s in students:
        if s in done:
            continue  # already sent before the crash: never send twice
        send(s)
        done.append(s)
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump({"done": done}, f)


if __name__ == "__main__":
    remember("Wants a backend role")
    remember("Prefers explanations in Tamil")
    remember("Wants a backend role")  # a duplicate: should not be stored twice
    print(system_instruction(load_facts()))
