"""LU9 · Exercise 2: two tools, a gatekeeper and a log."""
import re
from datetime import datetime

from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

FEES_DB = {"KAL101": 12500, "KAL102": 0}
ATTENDANCE_DB = {"KAL101": 91, "KAL102": 68}
TOOLS = {
    "get_fees_due": lambda sid: {"fees_due_inr": FEES_DB[sid]},
    "get_attendance": lambda sid: {"attendance_percent": ATTENDANCE_DB[sid]},
}
LOG = []  # one entry per request: {"time", "tool", "args", "allowed", "result"}


def handle_call(call):
    """The gatekeeper: decide, run, log. Always return a dict for the model."""
    sid = str(call.args.get("student_id", ""))
    if call.name not in TOOLS:
        result = {"error": "unknown tool"}
    elif not re.fullmatch(r"KAL\d{3}", sid) or sid not in FEES_DB:
        result = {"error": "invalid student id"}
    else:
        result = TOOLS[call.name](sid)
    LOG.append({"time": datetime.now().isoformat(timespec="seconds"), "tool": call.name,
                "args": dict(call.args), "allowed": "error" not in result, "result": result})
    return result


def declare(name, description):
    return types.FunctionDeclaration(
        name=name, description=description,
        parameters_json_schema={"type": "object", "required": ["student_id"],
                                "properties": {"student_id": {"type": "string", "description": "e.g. KAL101"}}})


config = types.GenerateContentConfig(tools=[types.Tool(function_declarations=[
    declare("get_fees_due", "Tuition fees a student still owes, in INR."),
    declare("get_attendance", "A student's attendance this semester, in percent.")])])

question = "Is KAL102 at risk? Check both fees and attendance."
history = [types.Content(role="user", parts=[types.Part(text=question)])]
reply = client.models.generate_content(model=MODEL, contents=history, config=config)
if reply.function_calls:
    history.append(reply.candidates[0].content)
    parts = [types.Part.from_function_response(name=c.name, response=handle_call(c))
             for c in reply.function_calls]
    history.append(types.Content(role="user", parts=parts))
    reply = client.models.generate_content(model=MODEL, contents=history, config=config)
print("Answer:", reply.text)
for entry in LOG:
    print("LOG", entry)
