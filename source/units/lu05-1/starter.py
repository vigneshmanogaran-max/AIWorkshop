"""LU5 · Exercise 1: a prompt is a specification.

Stable parts (role, task, constraints, example) go in the system
instruction. The changing part (this résumé, this job) goes in the message.
"""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

SYSTEM_PROMPT = """You are a helpful assistant."""
# TODO 1: rewrite SYSTEM_PROMPT so it has all four stable parts:
#   Role:        a placement mentor at an Indian engineering college
#   Task:        score a résumé for the job described, from 1 to 10
#   Constraints: use only the résumé, never invent skills, comment under 100 words
#   Example:     ONE different résumé and the JSON answer you'd want for it

job = "Junior data analyst. Needs SQL, Python (pandas), basic statistics."
resume = ("Arjun K. B.Tech IT, 2026. Skills: Python, pandas, SQL, Power BI. "
          "Project: analysed hostel mess feedback for 1,200 students.")

message = (f"JOB DESCRIPTION:\n{job}\n\nRÉSUMÉ:\n{resume}\n\n"
           "Reply with JSON only, using the keys name, skills, score, comment.")

reply = client.models.generate_content(
    model=MODEL,
    contents=message,
    # TODO 2: add config=types.GenerateContentConfig(...) with
    #         system_instruction=SYSTEM_PROMPT and temperature=0.2
)
print(reply.text)
