simulate([])
ns = load(code)
VS = ns["VectorStore"]
docs = ["The library opens at 8 am.", "Semester tuition fees are due by the 10th.",
        "Dinner in the mess is from 7 to 9.", "Mentor office hours are on Tuesday.",
        "A late payment fine of Rs 500 applies after the due date."]
reset_trace()
s = VS()
quiet(s.add, docs)
C.ok("add() embeds the whole list in one call", len(TRACE["requests"]) == 1,
     f"{len(TRACE['requests'])} calls for {len(docs)} documents.")


def cos(a, b):
    return sum(x * y for x, y in zip(a, b))


for q, k in [("When are tuition fees due?", 2), ("What time is dinner in the mess?", 1), ("fine for paying late", 3)]:
    want = [d for _, d in sorted(((cos(fake_embed(q), fake_embed(d)), d) for d in docs), reverse=True)][:k]
    got, _ = quiet(s.search, q, k)
    C.ok(f"search({q!r}, k={k}) returns the {k} nearest, best first", got == want,
         f"Got {got!r}; expected {want!r}.")
C.ok("The demo finds the fees answer that keyword search misses",
     "nothing found" in ns["__printed__"] and "tuition" in ns["__printed__"].split("Vector search:")[-1],
     "Run the file: keyword search should find nothing, vector search the fees sentence.")
