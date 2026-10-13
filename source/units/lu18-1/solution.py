"""LU18 · Exercise 1: Year 1 capstone core: notes in, a checked quiz out."""
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
client = genai.Client()


class Question(BaseModel):
    question: str
    options: list[str] = Field(min_length=4, max_length=4)
    answer_index: int = Field(ge=0, le=3)    # which option is right
    explanation: str          # why, in one line


class Quiz(BaseModel):
    topic: str
    questions: list[Question]


def make_quiz(notes, n=3):
    """Return a Quiz, or None if the model's reply didn't fit the shape."""
    config = types.GenerateContentConfig(
        system_instruction="You write fair multiple-choice questions using ONLY the notes "
                           "given. Exactly one option is correct.",
        response_mime_type="application/json", response_schema=Quiz, temperature=0.4)
    reply = client.models.generate_content(
        model=MODEL, contents=f"Make {n} questions.\nNOTES:\n{notes}", config=config)
    return reply.parsed  # a Quiz object, or None if the shape was wrong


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
