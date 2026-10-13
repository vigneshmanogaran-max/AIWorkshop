good = {"topic": "Photosynthesis", "questions": [
    {"question": "Where does photosynthesis happen?", "options": ["Mitochondria", "Chloroplasts", "Nucleus", "Ribosome"],
     "answer_index": 1, "explanation": "The notes say chloroplasts."}]}
bad = {"topic": "Photosynthesis", "questions": [
    {"question": "Which gas is released?", "options": ["Oxygen", "Nitrogen", "Helium"], "answer_index": 5, "explanation": "x"}]}
simulate([{"json": good}])
ns = load(code)
reqs = TRACE["requests"]
gen = reqs[0]["body"].get("generationConfig", {}) if reqs else {}
schema = json.dumps(gen.get("responseJsonSchema", {}))
C.ok("The API is asked for JSON in the Quiz shape", gen.get("responseMimeType") == "application/json" and "questions" in schema,
     "Set response_mime_type=\"application/json\" and response_schema=Quiz.")
C.ok("The schema demands exactly four options", '"minItems": 4' in schema and '"maxItems": 4' in schema,
     "options: list[str] = Field(min_length=4, max_length=4)")
C.ok("The schema limits answer_index to 0–3", '"minimum": 0' in schema and '"maximum": 3' in schema,
     "answer_index: int = Field(ge=0, le=3)")
C.ok("The instructions keep questions to the notes", "only" in json.dumps(reqs[0]["body"].get("systemInstruction", "")).lower() if reqs else False,
     "Tell the model to use ONLY the notes given.")
C.ok("A valid quiz prints with lettered options and the answer", "B) Chloroplasts" in ns["__printed__"] and "Answer: B" in ns["__printed__"],
     "Run it and check the output.")
simulate([{"json": bad}])
try:
    ns2 = load(code)
    out, err = ns2["__printed__"], None
except Exception as e:  # noqa: BLE001
    out, err = "", e
C.ok("A reply that breaks the shape (3 options, answer 5) is caught, not shown",
     err is None and "did not fit" in out,
     f"Your program crashed with {type(err).__name__}: {err}" if err else f"Printed: {out[:100]!r}")
