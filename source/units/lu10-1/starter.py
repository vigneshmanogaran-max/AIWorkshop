"""LU10 · Exercise 1: an agent is just a loop.

    messages = [goal]
    while True:
        reply = llm(messages, tools)
        if reply asks for tools: run them, add the request and results to messages
        else: return reply.text

Three safety habits: a step limit, a log of every step, and (Exercise 2)
a human's OK before anything risky.
"""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

STUDENTS = {"KAL101": {"attendance": 91, "fees_due": 0},
            "KAL102": {"attendance": 68, "fees_due": 12500},
            "KAL103": {"attendance": 72, "fees_due": 0}}
TOOLS = {
    "list_students": lambda: {"students": list(STUDENTS)},
    "get_attendance": lambda student_id: {"attendance_percent": STUDENTS[student_id]["attendance"]},
    "get_fees_due": lambda student_id: {"fees_due_inr": STUDENTS[student_id]["fees_due"]},
}
ID = {"type": "object", "properties": {"student_id": {"type": "string"}}, "required": ["student_id"]}
CONFIG = types.GenerateContentConfig(
    system_instruction="You are a campus operations assistant. Use the tools; don't guess.",
    tools=[types.Tool(function_declarations=[
        types.FunctionDeclaration(name="list_students", description="All student ids.",
                                  parameters_json_schema={"type": "object", "properties": {}}),
        types.FunctionDeclaration(name="get_attendance", description="Attendance percent for one student.",
                                  parameters_json_schema=ID),
        types.FunctionDeclaration(name="get_fees_due", description="Fees still owed by one student, in INR.",
                                  parameters_json_schema=ID)])])
LOG = []


def run_tool(call):
    try:
        return TOOLS[call.name](**(call.args or {}))
    except Exception as e:  # noqa: BLE001 - errors go back to the model as data
        return {"error": f"{type(e).__name__}: {e}"}


def run_agent(goal, max_steps=6):
    """Loop until the model answers in text, or the step limit is reached."""
    messages = [types.Content(role="user", parts=[types.Part(text=goal)])]
    # TODO 1: loop at most max_steps times (not while True):
    #   - call the model with messages and CONFIG
    #   - if reply.function_calls is empty, return reply.text
    #   - otherwise append the model's turn (reply.candidates[0].content),
    #     run each call with run_tool, LOG.append({"step", "tool", "args", "result"}),
    #     and append one user Content with all the function responses.
    # TODO 2: after the loop, return a message saying the step limit was reached.
    reply = client.models.generate_content(model=MODEL, contents=messages, config=CONFIG)
    return reply.text


print(run_agent("Which students have attendance below 75% AND fees due?"))
for entry in LOG:
    print("STEP", entry)
