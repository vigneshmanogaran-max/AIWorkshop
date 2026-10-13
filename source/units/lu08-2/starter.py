"""LU8 · Exercise 2: RAG — an open-book exam for the model.

Prepare once: chunk → embed → store.  Every question: embed → find the
nearest chunks → paste them into the prompt → answer with citations.
"""
import math

from google import genai
from google.genai import types

EMBED_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-3.8-flash"
MIN_SCORE = 0.0  # raise this after printing your real scores (see Try this)
client = genai.Client()

HANDBOOK = {
    "fees-1": "Semester tuition fees are due by the 10th of each month. Pay online through the student portal.",
    "fees-2": "A late payment fine of Rs 500 is added for each week after the due date.",
    "hostel-1": "The hostel mess menu changes every Monday. Dinner is served from 7 to 9 pm.",
    "library-1": "The library is open from 8 am to 10 pm on weekdays and 9 am to 5 pm on Saturdays.",
    "attendance-1": "Attendance below 75 percent in a subject means you cannot sit its end-semester exam.",
}


def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def embed(texts, task):
    r = client.models.embed_content(model=EMBED_MODEL, contents=texts,
                                    config=types.EmbedContentConfig(task_type=task))
    return [e.values for e in r.embeddings]


# ---- prepare once (ingestion) ----
IDS = list(HANDBOOK)
VECTORS = embed([HANDBOOK[i] for i in IDS], "RETRIEVAL_DOCUMENT")


def retrieve(question, k=3):
    """Return [(score, chunk_id, text)] for the k nearest chunks, best first."""
    q = embed([question], "RETRIEVAL_QUERY")[0]
    scored = sorted(((cosine_similarity(q, v), cid) for v, cid in zip(VECTORS, IDS)), reverse=True)
    return [(s, cid, HANDBOOK[cid]) for s, cid in scored[:k]]


def ask(question):
    """Return (answer, [chunk ids used as sources])."""
    hits = retrieve(question)
    # TODO 1: if even the best hit scores below MIN_SCORE, return
    #         ("I don't know.", []) WITHOUT calling the chat model.
    # TODO 2: number the hits as sources: "[1] <text>", "[2] <text>", ...
    # TODO 3: build a prompt that says: answer ONLY from the sources, cite
    #         sources like [1] after each fact, and reply exactly "I don't know."
    #         if they don't contain the answer. Then add the sources and the question.
    prompt = question
    reply = client.models.generate_content(model=CHAT_MODEL, contents=prompt)
    return reply.text, [cid for _, cid, _ in hits]


for q in ["If I pay three weeks late, how much extra do I owe?", "Who won the IPL final?"]:
    answer, sources = ask(q)
    print(f"Q: {q}\nA: {answer}\nSources: {', '.join(sources) or 'none'}\n")
