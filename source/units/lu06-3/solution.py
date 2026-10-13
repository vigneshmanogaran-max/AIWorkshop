# Placement Mentor

A chatbot that answers placement questions, built with Streamlit and the Gemini API.

Live app: https://placement-mentor.streamlit.app

## Run it on your computer

1. Install Python 3.11 or later.
2. `git clone https://github.com/priya-s/placement-mentor` and `cd placement-mentor`
3. `python -m venv .venv`, then activate it.
4. `pip install -r requirements.txt`
5. Get a free key at Google AI Studio and either set the `GEMINI_API_KEY`
   environment variable or create `.streamlit/secrets.toml` with:
   `GEMINI_API_KEY = "your-key"`
6. `streamlit run app.py`

## Notes

Never commit your key. Model replies may be wrong; check them.
