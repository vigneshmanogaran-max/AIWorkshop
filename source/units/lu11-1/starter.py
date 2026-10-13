"""LU11 · Exercise 1: a chat that summarises itself (short-term memory).

Every call resends the conversation, and the context window is finite.
When the history gets long, fold the oldest turns into a short summary.
"""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

MAX_MESSAGES = 6   # resend at most this many messages
KEEP_RECENT = 2    # after summarising, keep this many recent messages as they are
history = []       # [{"role": "user"/"model", "parts": [{"text": ...}]}]
summary = ""       # the folded-up older conversation


def summarise_old_turns():
    """Fold everything except the last KEEP_RECENT messages into `summary`."""
    global history, summary
    # TODO 1: take old = history[:-KEEP_RECENT]; ask the model (one call) to
    #         summarise them in under 60 words, including the previous summary
    #         if there is one. Store the reply text in `summary`, and keep
    #         only history[-KEEP_RECENT:].


def ask(question):
    history.append({"role": "user", "parts": [{"text": question}]})
    if len(history) > MAX_MESSAGES:
        summarise_old_turns()
    system = "You are a friendly placement mentor. Answer in under 60 words."
    # TODO 2: if there is a summary, add it to the system instruction:
    #         "Summary of the earlier conversation: ..."
    reply = client.models.generate_content(
        model=MODEL, contents=history,
        config=types.GenerateContentConfig(system_instruction=system))
    history.append({"role": "model", "parts": [{"text": reply.text}]})
    return reply.text


for q in ["I'm Priya, a second-year CSE student.", "I like backend work.",
          "Which language should I focus on?", "How many projects do I need?",
          "What about DSA?", "Remind me: what's my name and what do I like?"]:
    print(f"You: {q}\nMentor: {ask(q)}  [resent {len(history) - 1} messages]\n")
