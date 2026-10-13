"""LU5 · Exercise 3: catch invented skills.

Structured output guarantees the SHAPE of the answer, not the TRUTH.
Your constraint said "never invent skills". Now check it with code.
"""
from pydantic import BaseModel, Field
from google import genai
from google.genai import types


def invented_skills(skills, resume):
    """Return the skills that do not appear anywhere in the résumé text.

    Compare case-insensitively ('sql' is present in 'SQL, Excel') and ignore
    spaces around each skill. Keep the original order.
    """
    # TODO: return a list of the skills that are not in the résumé.
    return []


# ---- The batch below uses your function on real model output. ----
MODEL = "gemini-3.8-flash"
client = genai.Client()


class ResumeScore(BaseModel):
    name: str
    skills: list[str]
    score: int = Field(ge=1, le=10)
    comment: str


config = types.GenerateContentConfig(
    system_instruction=("You are a placement mentor. Score the résumé for a junior "
                        "data analyst role, 1 to 10. List the candidate's relevant skills."),
    temperature=0.7,  # deliberately loose, to tempt the model
    response_mime_type="application/json",
    response_schema=ResumeScore,
)

resumes = [
    "Arjun K. B.Tech IT. Python, pandas, SQL, Power BI. Mess-data project.",
    "Meena V. B.Sc Maths. Statistics, R, Excel. No coding projects.",
    "Rahul P. B.Tech Mech. AutoCAD, SolidWorks. Basic C.",
    "Divya S. B.Com. Tally, Excel. Built a budget tracker for her hostel.",
    "Karthik R. B.Tech ECE. Arduino, embedded C. Line-following robot.",
]

flagged = 0
for resume in resumes:
    result = client.models.generate_content(
        model=MODEL, contents=resume, config=config).parsed
    if result is None:
        print("Could not parse a reply.")
        continue
    extra = invented_skills(result.skills, resume)
    flagged += bool(extra)
    note = f"  INVENTED: {', '.join(extra)}" if extra else ""
    print(f"{result.name:<12}{result.score:>3}{note}")
print(f"\n{flagged} of {len(resumes)} answers broke the 'never invent' rule.")
