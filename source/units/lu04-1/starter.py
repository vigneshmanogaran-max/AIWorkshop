"""LU4 · Exercise 1: your first call to a model.

Your API key is NOT in this file. The workshop passes it to your program
as the GEMINI_API_KEY environment variable, the same way your laptop will.
"""
from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()  # reads GEMINI_API_KEY from the environment

# TODO 1: call client.models.generate_content with model=MODEL and
#         contents="Explain recursion to a first-year student in two sentences."
reply = None

# TODO 2: print the reply's text.

# TODO 3: print the tokens in, tokens out, and the total.
#         They live on reply.usage_metadata: prompt_token_count,
#         candidates_token_count and total_token_count.
