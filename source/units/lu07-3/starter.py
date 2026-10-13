"""LU7 · Exercise 3: a tiny vector store, and a search keywords can't do.

A vector database (Chroma, pgvector, Pinecone) stores vectors and finds the
nearest ones fast. This one fits in a class, so you can see how it works.
"""
import math

from google import genai
from google.genai import types

EMBED_MODEL = "gemini-embedding-001"
client = genai.Client()


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def embed(texts, task):
    result = client.models.embed_content(model=EMBED_MODEL, contents=texts,
                                         config=types.EmbedContentConfig(task_type=task))
    return [e.values for e in result.embeddings]


class VectorStore:
    def __init__(self):
        self.texts = []
        self.vectors = []

    def add(self, texts):
        """Embed and store a list of texts (one API call)."""
        self.texts += texts
        self.vectors += embed(texts, "RETRIEVAL_DOCUMENT")

    def search(self, query, k=2):
        """Return the k stored texts closest in meaning to the query, best first."""
        # TODO: embed the query (RETRIEVAL_QUERY), score every stored vector,
        #       and return the texts of the top k. Don't return more than k.
        return self.texts[:k]


def keyword_search(query, texts):
    """The old way: texts sharing at least one word (3+ letters) with the query."""
    words = {w.strip("?.,").lower() for w in query.split() if len(w) > 2}
    return [t for t in texts if words & {w.strip("?.,").lower() for w in t.split()}]


FAQ = [
    "Semester tuition fees are due by the 10th of each month.",
    "A late payment fine of Rs 500 applies after the due date.",
    "The hostel mess menu changes every Monday.",
    "Dinner in the mess is served from 7 to 9 pm.",
    "The library is open from 8 am to 10 pm on weekdays.",
]
store = VectorStore()
store.add(FAQ)
print("Keyword search:", keyword_search("When must I clear my dues?", FAQ) or "nothing found")
print("Vector search: ", store.search("When must I clear my dues?"))
