"""LU10 · Exercise 2: a risky tool waits for a human.

Reading data is safe. Sending a message, paying or deleting is not.
Your code, not the model, decides when to stop and ask.
"""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

STUDENTS = {"KAL102": {"attendance": 68, "phone_on_file": True}}
SENT = []  # reminders actually sent
RISKY = {"send_reminder"}


def send_reminder(student_id, message):
    SENT.append((student_id, message))
    return {"status": "sent"}


TOOLS = {"get_attendance": lambda student_id: {"attendance_percent": STUDENTS[student_id]["attendance"]},
         "send_reminder": send_reminder}


def approve(tool, args):
    """The human in the loop. In a terminal: input("Approve? y/n ") == "y".
    In this lab, change the return value to try both answers."""
    print(f"APPROVAL NEEDED: {tool}({args})")
    return False


def run_tool(call):
    args = dict(call.args or {})
    # TODO: if call.name is in RISKY, ask approve(call.name, args) first.
    #       If the human says no, DON'T run it; return
    #       {"error": "a human declined this action"} so the model knows.
    #       Safe tools never ask.
    return TOOLS[call.name](**args)


ID = {"type": "object", "properties": {"student_id": {"type": "string"}}, "required": ["student_id"]}
CONFIG = types.GenerateContentConfig(tools=[types.Tool(function_declarations=[
    types.FunctionDeclaration(name="get_attendance", description="Attendance percent for a student.",
                              parameters_json_schema=ID),
    types.FunctionDeclaration(name="send_reminder", description="Send an SMS reminder to a student.",
                              parameters_json_schema={"type": "object", "required": ["student_id", "message"],
                                                      "properties": {"student_id": {"type": "string"},
                                                                     "message": {"type": "string"}}})])])


def run_agent(goal, max_steps=5):
    messages = [types.Content(role="user", parts=[types.Part(text=goal)])]
    for _ in range(max_steps):
        reply = client.models.generate_content(model=MODEL, contents=messages, config=CONFIG)
        if not reply.function_calls:
            return reply.text
        messages.append(reply.candidates[0].content)
        messages.append(types.Content(role="user", parts=[
            types.Part.from_function_response(name=c.name, response=run_tool(c))
            for c in reply.function_calls]))
    return "Stopped at the step limit."


print(run_agent("If KAL102's attendance is below 75%, send them a polite reminder."))
print("Reminders sent:", SENT)
