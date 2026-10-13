"""LU15 · Exercise 2: a human approval step that pauses and resumes.

interrupt(value) stops the graph and hands value to whoever runs it. The
checkpointer saves the state; Command(resume=answer) carries on from that
exact point, even hours later, given the same thread_id.
"""
from typing import TypedDict

from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

llm = ChatGoogleGenerativeAI(model="gemini-3.8-flash", temperature=0.3)
SENT = []


class State(TypedDict):
    draft: str
    notes: str


def draft(state: State) -> dict:
    ask = ("Write a two-line reply to a parent asking why their son is stopped from exams "
           f"at 62% attendance. Fix these notes if any: {state['notes']}")
    return {"draft": llm.invoke(ask).text}


def approve(state: State) -> dict:
    # TODO 1: pause with interrupt({"draft": state["draft"]}). The value it
    #         returns is the human's answer. If it's "yes", return
    #         {"notes": "APPROVED"}; otherwise {"notes": "HUMAN: " + answer}.
    return {"notes": "APPROVED"}


def send(state: State) -> dict:
    SENT.append(state["draft"])  # a real app would call an email API here
    return {}


def after_human(state: State) -> str:
    return "send" if state["notes"] == "APPROVED" else "draft"


g = StateGraph(State)
for name, fn in [("draft", draft), ("approve", approve), ("send", send)]:
    g.add_node(name, fn)
g.add_edge(START, "draft")
g.add_edge("draft", "approve")
g.add_conditional_edges("approve", after_human, ["send", "draft"])
g.add_edge("send", END)
# TODO 2: compile with a checkpointer, so paused runs are remembered:
#         app = g.compile(checkpointer=InMemorySaver())
app = g.compile()

# The person reviewing drafts. On a laptop this would be input("Approve? ").
ANSWERS = ["no, offer to check his attendance records", "yes"]

thread = {"configurable": {"thread_id": "parent-email-1"}}
result = app.invoke({"draft": "", "notes": ""}, thread)
# TODO 3: while "__interrupt__" in result: print the draft the graph is
#         waiting on (result["__interrupt__"][0].value["draft"]), take the next
#         answer from ANSWERS, and resume with app.invoke(Command(resume=answer), thread).
print("Sent:", SENT)
