simulate([])
ns = load(code)
reset_trace()
docs = ["The library opens at 8 am.", "Semester tuition fees are due by the 10th.",
        "Dinner in the mess is from 7 to 9.", "Mentor office hours are on Tuesday."]
res, _ = quiet(ns["rank"], "When are fees due?", docs)
emb = [r for r in TRACE["requests"] if r["path"].endswith(":batchEmbedContents")]
C.ok("Embeddings are fetched in batches (2 calls: documents, then the query)", len(emb) == 2,
     f"Your code made {len(emb)} embedding calls for 4 documents. Embed the whole list in one call.")
tasks = [r["body"]["requests"][0].get("taskType") for r in emb]
C.ok("Documents use RETRIEVAL_DOCUMENT and the question RETRIEVAL_QUERY",
     "RETRIEVAL_DOCUMENT" in tasks and "RETRIEVAL_QUERY" in tasks,
     f"Task types sent: {tasks}.")
C.ok("rank() returns every sentence with a score", isinstance(res, list) and len(res) == 4,
     f"Got {res!r}.")
if isinstance(res, list) and len(res) == 4:
    scores = [r[0] for r in res]
    C.ok("Results are sorted best first", scores == sorted(scores, reverse=True), f"Scores in order: {scores}.")
    C.ok("The fees sentence comes top for \"When are fees due?\"", "tuition" in res[0][1],
         f"Top result was {res[0][1]!r}.")
    C.ok("Scores are real cosine values (between -1 and 1, not all zero)",
         all(-1.0001 <= s <= 1.0001 for s in scores) and any(abs(s) > 0.01 for s in scores),
         f"Scores: {scores}.")
