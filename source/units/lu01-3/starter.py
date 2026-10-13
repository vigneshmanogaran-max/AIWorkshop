"""LU1 · Exercise 3: one tiny app, every layer labelled.

Split the campus helper into one function per layer, so you can see
which layer each line belongs to.
"""
from google import genai

MODEL = "gemini-3.8-flash"
client = genai.Client()

CAMPUS_NOTE = ("Library hours: 8 am to 10 pm. Mentor office hours: Tue and Thu, "
               "3-5 pm. Placement cell: Block B, first floor.")


# ======== LAYER 2: ORCHESTRATION — decide what the model sees ========
def build_prompt(question):
    """Return the full prompt. Plain code: no API call here."""
    # TODO 1: include CAMPUS_NOTE and the question, and a rule that the model
    #         must answer ONLY from the note and say it doesn't know otherwise.
    return question


# ======== LAYER 3: MODEL ACCESS — an API call to a provider ========
def call_model(prompt):
    """Send the prompt to the model and return its text."""
    # TODO 2: call client.models.generate_content with MODEL and the prompt
    return "(no answer yet)"


# ======== LAYER 1: YOUR PRODUCT — what the user sees ========
def show(question, answer):
    print(f"You:    {question}")
    print(f"Helper: {answer.strip()}\n")


# LAYER 4, the model itself, lives at Google. We only see what comes back.
for q in ["When can I meet my mentor?", "What is the hostel fee?"]:
    show(q, call_model(build_prompt(q)))
