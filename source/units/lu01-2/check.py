models = [{"name": f"models/gemini-test-{i}", "supportedGenerationMethods": ["generateContent"],
           "inputTokenLimit": 1000 + i} for i in range(10)]
models.insert(3, {"name": "models/text-embedding-x", "supportedGenerationMethods": ["embedContent"],
                  "inputTokenLimit": 2048})
models.append({"name": "models/imagen-x", "supportedGenerationMethods": ["predict"]})
simulate([{"models": models}])
ns = load(code)
out = ns["__printed__"]
C.ok("Your program asks the API for its model list", any(r["path"].startswith("models") for r in TRACE["requests"]),
     "Loop over client.models.list().")
C.ok("Models that can't generate text are skipped", "embedding" not in out and "imagen" not in out,
     "Check \"generateContent\" in model.supported_actions and `continue` if it's missing.")
C.ok("The count is right (10 text models)", "10 text-generation" in out,
     "Count only the models you keep.")
C.ok("Only the first 8 are printed", "gemini-test-7" in out and "gemini-test-8" not in out,
     "Print inside `if count <= 8:`.")
C.ok("Each line shows the input limit (the context window)", "1007" in out,
     "Print model.input_token_limit next to the name.")
