import re
low = code.lower()
C.ok("It starts with a title (# …)", bool(re.match(r"\s*# \S", code)), "The first line should be # App name.")
C.ok("It says in a sentence what the app does", len(re.sub(r"(?m)^#.*$", "", code.split("##")[0]).strip()) > 40 and "todo" not in code.split("##")[0].lower(),
     "Under the title, write one sentence a stranger understands.")
C.ok("It links the live app", bool(re.search(r"https://[\w\-]+\.streamlit\.app", code)),
     "Paste your public link, ending in .streamlit.app.")
C.ok("It shows how to install: pip install -r requirements.txt", "pip install -r requirements.txt" in low,
     "The host and a stranger both rebuild your environment from requirements.txt.")
C.ok("It shows how to run: streamlit run app.py", "streamlit run app.py" in low, "Give the exact command.")
C.ok("It explains where the key goes (GEMINI_API_KEY, secrets)", "gemini_api_key" in low and "secrets" in low,
     "Say how to set GEMINI_API_KEY or .streamlit/secrets.toml.")
C.ok("It warns never to commit the key", "never commit" in low or "do not commit" in low or "don't commit" in low,
     "Add a line such as: Never commit your key.")
C.ok("No TODOs left", "todo" not in low, "Replace every TODO.")
