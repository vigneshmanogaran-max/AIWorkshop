"""LU4 · Exercise 3: a careful call.

Real services fail: too many requests (429), server trouble (5xx), a dead
network. Your program must cope without showing anyone a traceback.
"""
import random
import time

from google import genai
from google.genai import errors

MODEL = "gemini-3.8-flash"
RETRYABLE = {429, 500, 502, 503, 504}  # temporary: worth another try
client = genai.Client()


def ask_safely(prompt, attempts=4):
    """Return the reply text, or a friendly message if the service fails.

    - Retry only codes in RETRYABLE, waiting 2, 4, 8 s (plus random jitter).
    - Never retry other errors such as 400 or 403: the request or key is wrong.
    - Never let a traceback reach the user.
    """
    for attempt in range(1, attempts + 1):
        try:
            reply = client.models.generate_content(model=MODEL, contents=prompt)
            return reply.text
        except errors.APIError as e:
            # TODO 1: if e.code is not in RETRYABLE, or this was the last
            #         attempt, return a friendly message that includes e.code.
            # TODO 2: otherwise wait 2 ** attempt seconds plus random.random().
            pass
        # TODO 3: catch any other Exception (network down, timeout) and
        #         return a friendly message instead of crashing.
    return "The AI service is busy. Please try again in a minute."


print(ask_safely("In two sentences: why should a student learn SQL?"))
