"""LU4 · Exercise 2: a chat that remembers."""
from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()

history = []  # every turn so far, both sides


def ask(question):
    """Send the question with the whole history, remember both sides,
    and return the reply text."""
    history.append({"role": "user", "parts": [{"text": question}]})
    reply = client.models.generate_content(model=MODEL, contents=history)
    history.append({"role": "model", "parts": [{"text": reply.text}]})
    return reply.text


print("Mentor:", ask("I'm a second-year CSE student. What should I learn first?"))
print("Mentor:", ask("How long should that take me?"))
print(f"\nHistory now holds {len(history)} messages.")
