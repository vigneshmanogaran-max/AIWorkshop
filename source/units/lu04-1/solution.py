"""LU4 · Exercise 1: your first call to a model."""
from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()  # reads GEMINI_API_KEY from the environment

reply = client.models.generate_content(
    model=MODEL,
    contents="Explain recursion to a first-year student in two sentences.")

print(reply.text)

usage = reply.usage_metadata
print(f"\nTokens in: {usage.prompt_token_count}, "
      f"out: {usage.candidates_token_count}, "
      f"total: {usage.total_token_count}")
