"""LU11 · Exercise 2: long-term facts and resumable task state.

Long-term memory: facts saved to a file, loaded into the system instruction.
State: where a task stands, saved by YOUR CODE after every real step, so a
crash never makes it repeat an action. (No model call in this exercise.)
"""
import json
import os

FACTS_FILE = "facts.json"
STATE_FILE = "reminder_state.json"


def load_facts():
    """Return the saved list of facts, or [] if there's no file yet."""
    # TODO 1
    return []


def remember(fact):
    """Add a fact (no duplicates) and save the list to FACTS_FILE."""
    # TODO 2
    pass


def system_instruction(facts):
    lines = "\n".join(f"- {f}" for f in facts) or "- (nothing yet)"
    return f"You are a placement mentor. What you know about this student:\n{lines}"


def send_reminders(students, send):
    """Call send(student) for each student NOT already done, saving
    {"done": [...]} to STATE_FILE after EVERY successful send. If send()
    raises, let it raise: the saved state lets the next run resume."""
    # TODO 3: load the done list from STATE_FILE (empty if missing),
    #         skip students already done, and save after each send.
    for s in students:
        send(s)


if __name__ == "__main__":
    remember("Wants a backend role")
    remember("Prefers explanations in Tamil")
    remember("Wants a backend role")  # a duplicate: should not be stored twice
    print(system_instruction(load_facts()))
