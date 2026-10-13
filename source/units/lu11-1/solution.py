"""LU11 · Exercise 1: a chat that summarises itself."""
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
    old, history = history[:-KEEP_RECENT], history[-KEEP_RECENT:]
    transcript = "\n".join(f"{m['role']}: {m['parts'][0]['text']}" for m in old)
    prompt = ("Summarise this conversation in under 60 words. Keep names, goals and "
              f"decisions.\n\nEarlier summary: {summary or '(none)'}\n\n{transcript}")
    reply = client.models.generate_content(model=MODEL, contents=prompt)
    summary = reply.text


def ask(question):
    history.append({"role": "user", "parts": [{"text": question}]})
    if len(history) > MAX_MESSAGES:
        summarise_old_turns()
    system = "You are a friendly placement mentor. Answer in under 60 words."
    if summary:
        system += f"\nSummary of the earlier conversation: {summary}"
    reply = client.models.generate_content(
        model=MODEL, contents=history,
        config=types.GenerateContentConfig(system_instruction=system))
    history.append({"role": "model", "parts": [{"text": reply.text}]})
    return reply.text


for q in ["I'm Priya, a second-year CSE student.", "I like backend work.",
          "Which language should I focus on?", "How many projects do I need?",
          "What about DSA?", "Remind me: what's my name and what do I like?"]:
    print(f"You: {q}\nMentor: {ask(q)}  [resent {len(history) - 1} messages]\n")
