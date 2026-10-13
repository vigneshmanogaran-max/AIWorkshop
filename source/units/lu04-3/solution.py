"""LU4 · Exercise 3: a careful call."""
import random
import time

from google import genai
from google.genai import errors

MODEL = "gemini-3.8-flash"
RETRYABLE = {429, 500, 502, 503, 504}
client = genai.Client()


def ask_safely(prompt, attempts=4):
    """Return the reply text, or a friendly message if the service fails."""
    for attempt in range(1, attempts + 1):
        try:
            reply = client.models.generate_content(model=MODEL, contents=prompt)
            return reply.text
        except errors.APIError as e:
            if e.code not in RETRYABLE or attempt == attempts:
                return f"The AI service is unavailable ({e.code}). Try again later."
            wait = 2 ** attempt + random.random()  # 2, 4, 8 s plus jitter
            print(f"Attempt {attempt} failed ({e.code}); retrying in {wait:.1f} s")
            time.sleep(wait)
        except Exception as e:  # network down, timeout and similar
            return f"Could not reach the AI service ({type(e).__name__})."
    return "The AI service is busy. Please try again in a minute."


print(ask_safely("In two sentences: why should a student learn SQL?"))
