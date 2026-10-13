"""LU17 · Exercise 1: a safety wrapper — checks, a cache, a daily cap and a log.

None of this changes what the feature does. All of it decides whether you
can leave it running unattended.
"""
import datetime
import json
import re

from google import genai

MODEL, DAILY_CAP = "gemini-3.8-flash", 3
client = genai.Client()
LOG_FILE = "calls.jsonl"
CACHE = {}           # (model, normalised question) -> answer
USAGE = {}           # user -> model calls made today
PII = {"phone": r"\b[6-9]\d{9}\b", "email": r"\S+@\S+\.\w+",
       "aadhaar-like": r"\b\d{4}\s?\d{4}\s?\d{4}\b"}


def log(**row):
    """One JSON line per event: the record you'll read when something goes wrong."""
    row["at"] = datetime.datetime.now().isoformat(timespec="seconds")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def safe_ask(user, question):
    # TODO 1 (input check): refuse questions shorter than 3 or longer than 500
    #         characters. log(user=user, event="refused", reason="length").
    # TODO 2 (PII): if any PII pattern matches, refuse without calling the model,
    #         and log which kinds were found (never the data itself).
    # TODO 3 (cache): key = (MODEL, question.strip().lower()). If cached, log
    #         event="cache_hit" and return the cached answer: no model call.
    # TODO 4 (cap): if USAGE[user] has reached DAILY_CAP, refuse and log it.
    # Otherwise call the model, count the call, cache the answer and log
    # event="answered" with the token count.
    reply = client.models.generate_content(model=MODEL, contents=question)
    return reply.text


for q in ["What is the attendance rule?", "what is the attendance rule?  ",
          "Call me on 9876543210 about fees", "Hi"]:
    print(f"> {q}\n  {safe_ask('S101', q)}")
