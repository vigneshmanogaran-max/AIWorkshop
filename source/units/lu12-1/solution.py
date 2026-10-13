"""LU12 · Exercise 1: the LU10 agent, ported to LangChain."""
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI

STUDENTS = {
    "S101": {"name": "Asha", "attendance": 68, "fees_due": 12000},
    "S102": {"name": "Ravi", "attendance": 82, "fees_due": 0},
    "S103": {"name": "Meena", "attendance": 71, "fees_due": 0},
    "S104": {"name": "Karthik", "attendance": 59, "fees_due": 4500},
}


@tool
def get_fees_due(student_id: str) -> dict:
    """Fees due in rupees for one student."""
    s = STUDENTS.get(student_id)
    return {"error": "unknown id"} if s is None else {"due": s["fees_due"]}


@tool
def get_attendance(student_id: str) -> dict:
    """Attendance percent for one student."""
    s = STUDENTS.get(student_id)
    return {"error": "unknown id"} if s is None else {"pct": s["attendance"]}


@tool
def list_students_below(threshold: int) -> dict:
    """IDs of students whose attendance % is below the threshold."""
    return {"student_ids": [i for i, s in STUDENTS.items() if s["attendance"] < threshold]}


model = ChatGoogleGenerativeAI(model="gemini-3.8-flash")  # reads GEMINI_API_KEY

agent = create_agent(model, tools=[get_fees_due, get_attendance, list_students_below])

GOAL = "Which students have attendance under 75% and also have fees due? Give IDs and amounts."
result = agent.invoke({"messages": [{"role": "user", "content": GOAL}]},
                      {"recursion_limit": 12})  # the step limit
print(result["messages"][-1].text)
