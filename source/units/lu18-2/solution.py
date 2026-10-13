# Study Buddy Quiz

## Who it is for and the problem
First-year students at our campus who revise from long handwritten notes and have no quick way to test themselves before internals. Study Buddy turns pasted notes into a five-question quiz in about ten seconds.

## Live demo
https://study-buddy-quiz.streamlit.app

## How it works
- Streamlit page: paste notes, press Make quiz.
- Gemini (gemini-3.8-flash) with structured output: a Pydantic Quiz schema forces four options and one answer index.
- Replies that don't fit the schema are rejected and retried once, never shown.
- Libraries: streamlit, google-genai and pydantic, with versions pinned in requirements.txt.

## How to run it locally
1. `git clone https://github.com/priya-s/study-buddy-quiz`
2. `python -m venv .venv` and activate it
3. `pip install -r requirements.txt`
4. Set `GEMINI_API_KEY`, or put it in `.streamlit/secrets.toml`
5. `streamlit run app.py`

## How I tested it
Ten sets of notes from three subjects. For each quiz I checked every answer against the notes by hand: 46 of 50 questions were correct and answerable from the notes; 4 used outside knowledge.

## A design choice I made, and why
I used a schema instead of asking for JSON in the prompt. Without it, about one reply in eight came wrapped in extra text and broke the page.

## Something that failed, and how I fixed it
Quizzes on short notes repeated the same fact in several questions. I added "each question must test a different fact" to the system instruction and re-ran my ten test notes: repeats dropped from 9 to 1.

## Limits and what I'd do next
It can't read photos of notes yet, and it sometimes uses knowledge that isn't in the notes. Next: a check that every answer's explanation quotes the notes.

## Use of AI tools
I used Gemini CLI to scaffold app.py and write the first tests, and reviewed every change with git diff before committing.
