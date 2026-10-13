"""LU12 · Exercise 2: swap the model in one line, and see every step.

A framework saves code but hides what happens. stream_mode="updates" gives
you one chunk per step, so nothing stays hidden.
"""
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.tools import tool

STUDENTS = {"S101": {"attendance": 68, "fees_due": 12000}, "S104": {"attendance": 59, "fees_due": 4500},
            "S102": {"attendance": 82, "fees_due": 0}}


@tool
def list_students_below(threshold: int) -> dict:
    """IDs of students whose attendance % is below the threshold."""
    return {"student_ids": [i for i, s in STUDENTS.items() if s["attendance"] < threshold]}


@tool
def get_fees_due(student_id: str) -> dict:
    """Fees due in rupees for one student."""
    return {"due": STUDENTS.get(student_id, {}).get("fees_due", "unknown id")}


# THE one line: "provider:model". On a laptop, "openai:gpt-5.5" works the same
# after pip install langchain-openai and setting OPENAI_API_KEY.
# TODO 1: model = init_chat_model("google_genai:gemini-3.8-flash")
model = None

agent = create_agent(model, tools=[list_students_below, get_fees_due])
goal = "Which students under 75% attendance have fees due?"

# TODO 2: instead of invoke, loop over
#   agent.stream({"messages": [...]}, {"recursion_limit": 12}, stream_mode="updates")
# Each chunk is {node: {"messages": [...]}} where node is "model" or "tools".
# Print one line per message: "[step] model: wants <name><args>" for tool
# calls, otherwise "[step] <node>: <first 70 characters of msg.text>".

# TODO 3: in your own words: what did LangChain do for you, and what did it hide?
NOTE = """"""
