"""LU5 · Exercise 1: a prompt is a specification."""
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

SYSTEM_PROMPT = """You are a placement mentor at an Indian engineering college.
Score a student's résumé for the job described in the message.
Use only the résumé: never invent skills the student did not list.
Give a whole-number score from 1 (poor fit) to 10 (excellent fit).
Keep the comment under 100 words.

Example of a well-scored answer:
Résumé: "Priya S. B.Tech CSE. Python (2 projects), SQL, Excel."
Answer: {"name": "Priya S", "skills": ["Python", "SQL", "Excel"],
         "score": 7, "comment": "Strong basics; no statistics yet."}"""

job = "Junior data analyst. Needs SQL, Python (pandas), basic statistics."
resume = ("Arjun K. B.Tech IT, 2026. Skills: Python, pandas, SQL, Power BI. "
          "Project: analysed hostel mess feedback for 1,200 students.")

message = (f"JOB DESCRIPTION:\n{job}\n\nRÉSUMÉ:\n{resume}\n\n"
           "Reply with JSON only, using the keys name, skills, score, comment.")

reply = client.models.generate_content(
    model=MODEL,
    contents=message,
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        temperature=0.2,  # lower = more consistent scoring
    ),
)
print(reply.text)
