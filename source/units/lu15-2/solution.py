"""LU15 · Exercise 2: human approval that pauses and resumes."""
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
    answer = interrupt({"draft": state["draft"]})  # pause; resumes with the answer
    if answer.strip().lower() == "yes":
        return {"notes": "APPROVED"}
    return {"notes": "HUMAN: " + answer}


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
app = g.compile(checkpointer=InMemorySaver())  # remembers paused runs

# The person reviewing drafts. On a laptop this would be input("Approve? ").
ANSWERS = ["no, offer to check his attendance records", "yes"]

thread = {"configurable": {"thread_id": "parent-email-1"}}
result = app.invoke({"draft": "", "notes": ""}, thread)
answers = iter(ANSWERS)
while "__interrupt__" in result:  # the graph is waiting for a human
    print("DRAFT FOR APPROVAL:", result["__interrupt__"][0].value["draft"])
    answer = next(answers)
    print("HUMAN:", answer)
    result = app.invoke(Command(resume=answer), thread)  # carry on from the pause
print("Sent:", SENT)
