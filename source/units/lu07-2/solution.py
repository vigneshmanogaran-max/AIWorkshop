"""LU7 · Exercise 2: rank sentences by meaning."""
import math

from google import genai
from google.genai import types

EMBED_MODEL = "gemini-embedding-001"
client = genai.Client()

SENTENCES = [
    "When is the tuition deadline?",
    "Is there a fine for late payment?",
    "What's on the hostel mess menu?",
    "Mess timings for dinner",
    "Library opening hours",
]


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def embed(texts, task):
    """Embed a LIST of texts in one API call. task is RETRIEVAL_DOCUMENT for
    the things you search, RETRIEVAL_QUERY for the question."""
    result = client.models.embed_content(
        model=EMBED_MODEL, contents=texts,
        config=types.EmbedContentConfig(task_type=task))
    return [e.values for e in result.embeddings]


def rank(query, sentences):
    """Return [(score, sentence), ...] sorted from most to least similar."""
    doc_vectors = embed(sentences, "RETRIEVAL_DOCUMENT")  # one call for all
    query_vector = embed([query], "RETRIEVAL_QUERY")[0]
    scored = [(cosine_similarity(query_vector, v), s) for v, s in zip(doc_vectors, sentences)]
    return sorted(scored, reverse=True)


for score, sentence in rank("fees due date", SENTENCES):
    print(f"{score:6.3f}  {sentence}")
