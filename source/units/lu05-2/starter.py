"""LU5 · Exercise 2: structured output for a batch of résumés.

Asking for JSON in words usually works. Giving the API a schema always
gives you JSON in exactly that shape, already turned into a Python object.
"""
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()

SYSTEM_PROMPT = """You are a placement mentor at an Indian engineering college.
Score a student's résumé for the job described, from 1 (poor fit) to 10.
Use only the résumé: never invent skills. Keep the comment under 100 words."""

job = "Junior data analyst. Needs SQL, Python (pandas), basic statistics."


class ResumeScore(BaseModel):
    """The output contract: exactly what our code expects back."""
    name: str
    # TODO 1: add three more fields:
    #   skills:  a list of strings
    #   score:   a whole number from 1 to 10, enforced with Field(ge=1, le=10)
    #   comment: a string


resumes = [
    "Arjun K. B.Tech IT. Python, pandas, SQL, Power BI. Mess-data project.",
    "Meena V. B.Sc Maths. Statistics, R, Excel. No coding projects.",
    "Rahul P. B.Tech Mech. AutoCAD, SolidWorks. Basic C.",
]

config = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    temperature=0.2,
    # TODO 2: ask for JSON only, in exactly the ResumeScore shape:
    #         response_mime_type="application/json", response_schema=ResumeScore
)

print(f"{'Name':<10}{'Score':>6}  Skills")
for resume in resumes:
    reply = client.models.generate_content(
        model=MODEL, contents=f"JOB: {job}\nRÉSUMÉ: {resume}", config=config)
    result = reply.parsed  # a ResumeScore object, or None if it didn't fit
    # TODO 3: if result is None, print "Could not parse:" and reply.text,
    #         then `continue` to the next résumé instead of crashing.
    print(f"{result.name:<10}{result.score:>6}  {', '.join(result.skills)}")
