"""LU18 · Exercise 1: the Year 1 capstone core — notes in, a checked quiz out.

Build app.py around make_quiz() with Streamlit on your laptop (LU6), deploy
it, and write the README. This is the engine.
"""
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()


class Question(BaseModel):
    question: str
    # TODO 1: options: exactly four strings  -> list[str] = Field(min_length=4, max_length=4)
    # TODO 2: answer_index: which option is right, 0 to 3  -> Field(ge=0, le=3)
    explanation: str          # why, in one line


class Quiz(BaseModel):
    topic: str
    questions: list[Question]


def make_quiz(notes, n=3):
    """Return a Quiz, or None if the model's reply didn't fit the shape."""
    # TODO 3: a config with a system instruction (fair questions, ONLY from the
    #         notes, exactly one correct option), response_mime_type JSON and
    #         response_schema=Quiz. Return reply.parsed.
    reply = client.models.generate_content(model=MODEL, contents=f"Make {n} questions.\nNOTES:\n{notes}")
    return reply.parsed


NOTES = """Photosynthesis happens in chloroplasts. Chlorophyll absorbs light, mostly red and
blue. Plants take in carbon dioxide and release oxygen. Glucose made in photosynthesis
stores energy for the plant."""

quiz = make_quiz(NOTES)
if quiz is None:
    print("The model's reply did not fit the Quiz shape. Try again.")
else:
    print(f"Quiz: {quiz.topic}")
    for i, q in enumerate(quiz.questions, 1):
        print(f"\n{i}. {q.question}")
        for letter, opt in zip("ABCD", q.options):
            print(f"   {letter}) {opt}")
        print(f"   Answer: {'ABCD'[q.answer_index]} - {q.explanation}")
