"""LU12 · Exercise 2: swap the model in one line, and see every step."""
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
model = init_chat_model("google_genai:gemini-3.8-flash")

agent = create_agent(model, tools=[list_students_below, get_fees_due])
goal = "Which students under 75% attendance have fees due?"

step = 0
for chunk in agent.stream({"messages": [{"role": "user", "content": goal}]},
                          {"recursion_limit": 12}, stream_mode="updates"):
    for node, update in chunk.items():  # node = "model" or "tools"
        for msg in update["messages"]:
            step += 1
            calls = getattr(msg, "tool_calls", None)
            if calls:
                for c in calls:
                    print(f"[{step}] {node}: wants {c['name']}{c['args']}")
            else:
                print(f"[{step}] {node}: {msg.text[:70]}")

NOTE = """LangChain wrote the tool descriptions from my docstrings and type hints,
and ran the whole call-tools-append loop that took me forty lines in LU10.
It hid every step: without stream() I saw only the final answer, so when it
goes wrong I'd have to switch on tracing to find out which tool call failed."""
