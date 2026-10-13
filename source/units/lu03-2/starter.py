"""LU3 · Exercise 2: the feedback classifier, built as a sandwich.

  [CODE] clean the input  →  [LLM] label it  →  [CODE] check the label

The model's reply is untrusted input, like a form a stranger filled in.
"""
from google import genai

MODEL = "gemini-3.8-flash"
CATEGORIES = {"teaching", "facilities", "food", "placements", "other"}
SENTIMENTS = {"positive", "neutral", "negative"}
PROMPT = """Classify this student feedback. Reply with exactly
category,sentiment (two words, one comma, nothing else).
category: one of teaching, facilities, food, placements, other
sentiment: one of positive, neutral, negative
Feedback: {text}"""
client = genai.Client()


def clean_input(text):
    """[CODE] Return the trimmed text, or None if it shouldn't reach the model."""
    # TODO 1: trim spaces. Return None if it's shorter than 3 or longer than
    #         1000 characters, or if it contains a 10-digit phone number
    #         (personal data never goes to the model). Hint: re.search(r"\d{10}", text)
    return text


def ask_model(text):
    """[LLM] The only fuzzy judgement in the pipeline."""
    reply = client.models.generate_content(model=MODEL, contents=PROMPT.format(text=text))
    return reply.text or ""


def check_label(raw):
    """[CODE] Accept the label only if both words are on our lists."""
    # TODO 2: split on the comma, strip spaces and lower-case each part.
    #         If there are exactly two parts and both are on the allowed lists,
    #         return [category, sentiment]. Otherwise return
    #         ["needs_review", "needs_review"]. Never guess for the model.
    return raw.split(",")


def label(item):
    """The whole sandwich. Returns [category, sentiment], or None if skipped."""
    text = clean_input(item)
    if text is None:
        return None
    return check_label(ask_model(text))


feedback = ["The DSA mentor explains recursion really clearly.",
            "Wi-Fi in Block C drops every afternoon.", "   ",
            "Call me on 9876543210 about the hostel.",
            "Mess food is okay, nothing special."]
for item in feedback:
    result = label(item)
    print("Skipped" if result is None else f"{result[0]:<12} {result[-1]:<9}", "|", item.strip())
