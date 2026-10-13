"""LU15 · Exercise 1: a workflow you can steer.

Draft a reply → check it → if the check fails, loop back with the notes.
Nodes are steps; edges say what comes next; a shared state flows through.
"""
from typing import TypedDict

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, StateGraph

llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash", temperature=0.3)
EMAIL = ("My son Arun (CSE, 2nd year) is shown at 62% attendance but he says he "
         "attended. Why is he being stopped from exams?")
MAX_TRIES = 3


class State(TypedDict):   # the shared notebook every node reads
    draft: str
    notes: str            # reviewer feedback for the next draft
    tries: int


def draft(state: State) -> dict:
    ask = (f"Write a polite reply (under 120 words) from the campus office to this "
           f"parent email:\n{EMAIL}\nReviewer notes to fix (may be empty): {state['notes']}")
    return {"draft": llm.invoke(ask).text, "tries": state["tries"] + 1}


def check(state: State) -> dict:
    ask = ("You review replies to parents. Reply exactly OK if this one is polite, "
           "states the 75% rule, offers a records check and promises nothing. "
           "Otherwise list what to fix.\n\n" + state["draft"])
    return {"notes": llm.invoke(ask).text.strip()}


def route(state: State) -> str:
    """Decide which edge to follow after the check."""
    # TODO 1: return "done" if the notes are exactly "OK" or tries has reached
    #         MAX_TRIES; otherwise return "redo".
    return "done"


g = StateGraph(State)
g.add_node("draft", draft)
g.add_node("check", check)
# TODO 2: wire it: START → draft → check, then a conditional edge from check
#         using route: {"redo": "draft", "done": END}
g.add_edge(START, "draft")
g.add_edge("draft", END)
app = g.compile()

final = app.invoke({"draft": "", "notes": "", "tries": 0})
print(f"Drafts made: {final['tries']}\nReviewer: {final['notes']}\n{'-' * 40}\n{final['draft']}")
