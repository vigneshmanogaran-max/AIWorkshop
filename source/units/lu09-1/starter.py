"""LU9 · Exercise 1: one tool, one round trip.

The model never runs anything. It asks; your code acts.
  1. question + tool menu go out      2. a request comes back
  3. your code runs the function      4. the result goes back; the answer comes out
"""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()
FEES_DB = {"KAL101": 12500, "KAL102": 0}  # a pretend database: rupees due


def get_fees_due(student_id):
    return FEES_DB.get(student_id, "unknown id")


# TODO 1: describe the tool for the model: name "get_fees_due", a one-line
#         description, and parameters_json_schema with one required string
#         property, "student_id". Only this description is sent, never the code.
fees_tool = types.FunctionDeclaration(name="get_fees_due")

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

# TODO 2: run the real function with call.args["student_id"] and wrap the result:
#         types.Part.from_function_response(name=call.name, response={"fees_due_inr": ...})
# TODO 3: append the model's own reply (first.candidates[0].content) to history,
#         then a user Content holding your result, and call the model again.
#         Print the final answer's text.
