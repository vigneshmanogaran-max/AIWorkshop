"""LU9 · Exercise 1: one tool, one round trip."""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()
FEES_DB = {"KAL101": 12500, "KAL102": 0}  # a pretend database: rupees due


def get_fees_due(student_id):
    return FEES_DB.get(student_id, "unknown id")


# The menu entry: name, purpose and inputs. No code is sent.
fees_tool = types.FunctionDeclaration(
    name="get_fees_due",
    description="Look up the tuition fees a student still owes, in INR.",
    parameters_json_schema={
        "type": "object",
        "properties": {"student_id": {"type": "string", "description": "e.g. KAL101"}},
        "required": ["student_id"],
    },
)

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[fees_tool])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

question = "How much does student KAL101 still owe?"
history = [types.Content(role="user", parts=[types.Part(text=question)])]

# Round 1: the model replies with a request, not an answer.
first = client.models.generate_content(model=MODEL, contents=history, config=config)
call = first.function_calls[0]
print("Model asked for:", call.name, dict(call.args))

# Our code runs the real function and wraps the result.
amount = get_fees_due(call.args["student_id"])
result = types.Part.from_function_response(name=call.name, response={"fees_due_inr": amount})

# Round 2: history + the model's request + our result.
history.append(first.candidates[0].content)  # the model must see its own request
history.append(types.Content(role="user", parts=[result]))
final = client.models.generate_content(model=MODEL, contents=history, config=config)
print("Final answer:", final.text)
