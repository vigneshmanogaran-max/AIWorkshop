"""LU6 · Exercise 2: a placement-mentor chat app. Press Run, then use the App tab.

Streamlit runs this WHOLE file again every time the user sends a message.
Ordinary variables reset on every run; only st.session_state survives.
"""
import os

import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.8-flash"
SYSTEM = "You are a friendly placement mentor. Answer in under 100 words."


def get_api_key():
    """Host secrets first (Streamlit Cloud), then the environment."""
    # TODO 1: try st.secrets["GEMINI_API_KEY"]; if that raises KeyError or
    #         FileNotFoundError, fall back to os.environ.get("GEMINI_API_KEY").
    return os.environ["GEMINI_API_KEY"]


st.title("Placement Mentor")
api_key = get_api_key()
# TODO 2: if there's no key, show st.error("No GEMINI_API_KEY found. See README.")
#         and call st.stop(), so the app ends politely instead of crashing.

client = genai.Client(api_key=api_key)

messages = []  # TODO 3: this resets on every run! Keep the list in st.session_state.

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
