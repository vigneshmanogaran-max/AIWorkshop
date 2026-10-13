"""LU17 · Exercise 1: checks, a cache, a daily cap and a log."""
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
    if not 3 <= len(question.strip()) <= 500:                      # input check
        log(user=user, event="refused", reason="length")
        return "Please ask a question between 3 and 500 characters."
    found = [kind for kind, rx in PII.items() if re.search(rx, question)]
    if found:                                                      # PII check
        log(user=user, event="refused", reason="pii", kinds=found)  # kinds, never the data
        return "Please remove personal details (" + ", ".join(found) + ") and ask again."
    key = (MODEL, question.strip().lower())
    if key in CACHE:                                               # cache
        log(user=user, event="cache_hit")
        return CACHE[key]
    if USAGE.get(user, 0) >= DAILY_CAP:                            # daily cap
        log(user=user, event="refused", reason="daily_cap")
        return "You've reached today's limit. Please try again tomorrow."
    reply = client.models.generate_content(model=MODEL, contents=question)
    USAGE[user] = USAGE.get(user, 0) + 1
    CACHE[key] = reply.text
    log(user=user, event="answered", model=MODEL,
        tokens=reply.usage_metadata.total_token_count)
    return reply.text


for q in ["What is the attendance rule?", "what is the attendance rule?  ",
          "Call me on 9876543210 about fees", "Hi"]:
    print(f"> {q}\n  {safe_ask('S101', q)}")
