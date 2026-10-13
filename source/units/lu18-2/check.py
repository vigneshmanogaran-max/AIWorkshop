import re
sections = ["Who it is for", "Live demo", "How it works", "How to run it locally", "How I tested it",
            "A design choice", "Something that failed", "Limits", "Use of AI tools"]
parts = re.split(r"(?m)^## ", code)
body = {p.split("\n", 1)[0].strip(): (p.split("\n", 1)[1] if "\n" in p else "").strip() for p in parts[1:]}
def text_for(prefix):
    for k, v in body.items():
        if k.lower().startswith(prefix.lower()):
            return v
    return ""
C.ok("The project has a real name", bool(re.match(r"\s*# \S", code)) and not re.match(r"\s*# Project name\s*$", code.splitlines()[0] if code else ""),
     "Replace '# Project name' with your project's name.")
for s in sections:
    t = text_for(s)
    C.ok(f"\"{s}…\" is filled in", len(t.split()) >= 8 or (s == "Live demo" and "http" in t),
         f"Write at least a sentence under ## {s}.")
C.ok("The live demo is a public link", bool(re.search(r"https://\S+", text_for("Live demo"))), "Paste your deployed link.")
C.ok("Testing reports numbers, not adjectives", bool(re.search(r"\d", text_for("How I tested it"))),
     "Say how many test cases and what the results were.")
C.ok("The failure section says how you know the fix worked", bool(re.search(r"\d|re-?ran|test", text_for("Something that failed"), re.I)),
     "Show evidence: what you re-ran and what changed.")
