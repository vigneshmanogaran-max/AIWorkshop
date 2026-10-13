simulate([{"text": "A fine of Rs 500 per week applies [1], so Rs 1,500 [1]."}, {"text": "I don't know."}])
ns = load(code)
ns["MIN_SCORE"] = 0.15  # suits the lab's stand-in embeddings
reset_trace()
simulate([{"text": "Fees are due by the 10th [1]."}])
ans, src = quiet(ns["ask"], "When are tuition fees due?")[0]
gen = [r for r in TRACE["requests"] if r["path"].endswith(":generateContent")]
prompt = json.dumps(gen[0]["body"]["contents"]) if gen else ""
C.ok("A covered question reaches the chat model once", len(gen) == 1, f"{len(gen)} chat call(s).")
C.ok("The prompt carries the retrieved passage", "10th of each month" in prompt,
     "Put the retrieved chunks' text into the prompt.")
C.ok("Sources are numbered [1], [2], …", "[1]" in prompt and "[2]" in prompt, "Number each chunk like [1] text.")
C.ok("The prompt insists on the sources only", "only" in prompt.lower(), "Say: answer ONLY from the sources.")
C.ok("The prompt asks for citations", "cite" in prompt.lower(), "Ask for citations like [1] after each fact.")
C.ok("The prompt allows an honest \"I don't know\"", "know" in prompt.lower(),
     "Tell the model to reply I don't know when the sources don't cover it.")
C.ok("ask() returns the answer and the source ids, best first", ans.startswith("Fees") and src and src[0] == "fees-1",
     f"Returned answer {ans!r} with sources {src!r}.")
reset_trace()
ans2, src2 = quiet(ns["ask"], "Who won the IPL final?")[0]
gen2 = [r for r in TRACE["requests"] if r["path"].endswith(":generateContent")]
C.ok("An off-topic question gets \"I don't know\" without a chat call (below MIN_SCORE)",
     not gen2 and "know" in ans2.lower() and src2 == [],
     f"{len(gen2)} chat call(s); answer {ans2!r}. Return early when the best score < MIN_SCORE.")
