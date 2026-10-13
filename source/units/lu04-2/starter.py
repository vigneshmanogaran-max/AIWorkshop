"""LU4 · Exercise 2: a chat that remembers.

The model remembers nothing between calls. A chat "remembers" only because
your code keeps the history and sends all of it, every time.
"""
from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()

history = []  # every turn so far, both sides


def ask(question):
    """Send the question with the whole history, remember both sides,
    and return the reply text."""
    # TODO 1: add the user's turn to history:
    #         {"role": "user", "parts": [{"text": question}]}

    # TODO 2: call the model with contents=history (the WHOLE list)
    reply = client.models.generate_content(model=MODEL, contents=question)

    # TODO 3: add the model's turn to history, with role "model"

    # TODO 4: return the reply text
    return reply.text


print("Mentor:", ask("I'm a second-year CSE student. What should I learn first?"))
print("Mentor:", ask("How long should that take me?"))
print(f"\nHistory now holds {len(history)} messages.")
