"""LU3 · Exercise 2: the feedback classifier, built as a sandwich."""
import re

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
    text = text.strip()
    if not 3 <= len(text) <= 1000:
        return None
    if re.search(r"\d{10}", text):
        return None  # a phone number: personal data stays out of the prompt
    return text


def ask_model(text):
    """[LLM] The only fuzzy judgement in the pipeline."""
    reply = client.models.generate_content(model=MODEL, contents=PROMPT.format(text=text))
    return reply.text or ""


def check_label(raw):
    """[CODE] Accept the label only if both words are on our lists."""
    parts = [p.strip().lower() for p in raw.split(",")]
    if len(parts) == 2 and parts[0] in CATEGORIES and parts[1] in SENTIMENTS:
        return parts
    return ["needs_review", "needs_review"]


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
