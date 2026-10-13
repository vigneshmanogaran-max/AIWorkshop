"""LU6 · Exercise 2: a placement-mentor chat app. Run: streamlit run app.py"""
import os

import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
SYSTEM = "You are a friendly placement mentor. Answer in under 100 words."


def get_api_key():
    """Host secrets first (Streamlit Cloud), then the environment."""
    try:
        return st.secrets["GEMINI_API_KEY"]
    except (KeyError, FileNotFoundError):  # no secrets file or no key in it
        return os.environ.get("GEMINI_API_KEY")


st.title("Placement Mentor")
api_key = get_api_key()
if not api_key:
    st.error("No GEMINI_API_KEY found. See README.")
    st.stop()  # end this run cleanly; nothing below executes

client = genai.Client(api_key=api_key)

# session_state survives reruns; ordinary variables don't.
if "messages" not in st.session_state:
    st.session_state.messages = []
messages = st.session_state.messages

for msg in messages:  # redraw the conversation so far
    st.chat_message(msg["role"]).write(msg["text"])

if question := st.chat_input("Ask about placements, résumés, interviews"):
    st.chat_message("user").write(question)
    messages.append({"role": "user", "text": question})
    # Resend the whole history: the API remembers nothing.
    history = [types.Content(role="model" if m["role"] == "assistant" else "user",
                             parts=[types.Part(text=m["text"])]) for m in messages]
    with st.spinner("Thinking..."):
        reply = client.models.generate_content(
            model=MODEL, contents=history,
            config=types.GenerateContentConfig(system_instruction=SYSTEM))
    st.chat_message("assistant").write(reply.text)
    messages.append({"role": "assistant", "text": reply.text})
