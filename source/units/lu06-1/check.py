lines = [l.strip() for l in code.splitlines() if l.strip() and not l.strip().startswith("#")]
def covers(*pats):
    return any(l.rstrip("/") in [p.rstrip("/") for p in pats] for l in lines)
C.ok("Your secrets file is ignored", covers(".streamlit/secrets.toml", ".streamlit", ".streamlit/", "secrets.toml"),
     "Add the line .streamlit/secrets.toml. A key that is ever pushed must be treated as leaked.")
C.ok("The virtual environment is ignored", covers(".venv", ".venv/", "venv", "venv/"),
     "Add .venv/. It's large and specific to your machine; requirements.txt rebuilds it.")
C.ok("Python's cache is ignored", covers("__pycache__", "__pycache__/", "*.pyc"),
     "Add __pycache__/.")
bad = [l for l in lines if l in ("*", "*.py", "app.py", "requirements.txt", "README.md", "*.md", "*.txt")]
C.ok("Nothing the host needs is ignored", not bad,
     f"These lines would hide files the host needs: {bad}. The host only sees what's in the repo.")
