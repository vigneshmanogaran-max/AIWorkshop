"""LU1 · Exercise 2: see the model-access layer."""
from google import genai

client = genai.Client()

count = 0
for model in client.models.list():
    actions = model.supported_actions or []
    if "generateContent" not in actions:
        continue  # embedding models and others can't write replies
    count += 1
    if count <= 8:
        print(f"{model.name:40} input limit: {model.input_token_limit}")

print(f"\n{count} text-generation models available to this key.")
