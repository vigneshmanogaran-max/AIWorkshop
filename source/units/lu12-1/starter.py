"""LU12 · Exercise 1: the LU10 agent, ported to LangChain.

What disappears: the FunctionDeclaration JSON (docstrings and type hints
replace it), the loop, the append lines and Part.from_function_response.
"""
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

STUDENTS = {
    "S101": {"name": "Asha", "attendance": 68, "fees_due": 12000},
    "S102": {"name": "Ravi", "attendance": 82, "fees_due": 0},
    "S103": {"name": "Meena", "attendance": 71, "fees_due": 0},
    "S104": {"name": "Karthik", "attendance": 59, "fees_due": 4500},
}


# TODO 1: make these three functions tools with @tool. Give each a docstring
#         (the model reads it) and type hints (they become the input schema).
def get_fees_due(student_id):
    s = STUDENTS.get(student_id)
    return {"error": "unknown id"} if s is None else {"due": s["fees_due"]}


def get_attendance(student_id):
    s = STUDENTS.get(student_id)
    return {"error": "unknown id"} if s is None else {"pct": s["attendance"]}


def list_students_below(threshold):
    return {"student_ids": [i for i, s in STUDENTS.items() if s["attendance"] < threshold]}


model = ChatGoogleGenerativeAI(model="gemini-3.8-flash")  # reads GEMINI_API_KEY

# TODO 2: agent = create_agent(model, tools=[...all three...])
# TODO 3: result = agent.invoke({"messages": [{"role": "user", "content": GOAL}]},
#                               {"recursion_limit": 12})   # the step limit
#         and print the last message's .text
GOAL = "Which students have attendance under 75% and also have fees due? Give IDs and amounts."
