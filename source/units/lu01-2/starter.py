"""LU1 · Exercise 2: see the model-access layer.

Ask the API which models your key can reach right now. This is also your
fix whenever a model name in a tutorial stops working.
"""
from google import genai

client = genai.Client()

count = 0
for model in client.models.list():
    # TODO 1: skip models that can't generate text.
    #         A model can if "generateContent" is in model.supported_actions.
    count += 1
    # TODO 2: print the first 8 only: the name and model.input_token_limit
    print(model.name)

print(f"\n{count} text-generation models available to this key.")
