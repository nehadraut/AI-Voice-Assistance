import io
import os

import speech_recognition as sr
import streamlit as st
from dotenv import load_dotenv
from gtts import gTTS
from openai import OpenAI

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")


# Language name: (speech recognition code, voice code)
LANGUAGES = {"English": ("en-IN", "en"), "Hindi": ("hi-IN", "hi"), "Marathi": ("mr-IN", "mr")}
STYLES = {"Friendly": "a friendly", "Teacher": "a patient teacher-like", "Professional": "a formal"}


def listen(code):
    """Record from the microphone and turn speech into text."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:  # needs PyAudio
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=15)
    return recognizer.recognize_google(audio, language=code)


def think(messages, language, style, length):
    """Get a reply from the AI model."""
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=API_KEY)
    system = {"role": "system", "content": f"You are {STYLES[style]} voice assistant. Reply in {language}, "
              "{length}, in plain sentences without symbols or formatting."}
    response = client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[system] + messages[-10:]
    )
    return response.choices[0].message.content


def speak(text, code, slow):
    """Turn the reply into speech and play it."""
    audio = io.BytesIO()
    gTTS(text=text, lang=code, slow=slow).write_to_fp(audio)
    st.audio(audio.getvalue(), format="audio/mp3", autoplay=True)


# Web page
st.set_page_config(page_title="Voice Assistant", page_icon="🎙️", layout="wide")
st.markdown("""
<style>
.block-container {max-width:900px; padding-top:3rem}
.header {background:linear-gradient(120deg,#0b1f3a,#1d4ed8); padding:28px 32px;
  border-radius:14px; margin-bottom:20px}
.header h1 {color:#ffffff; margin:0; font-size:30px; padding:0}
.header p {color:#cbd5e1; margin:6px 0 0}
.stButton button, .stDownloadButton button {border-radius:8px; font-weight:600}
[data-testid="stMetric"], [data-testid="stChatMessage"] {border:1px solid rgba(148,163,184,.3);
  border-radius:12px; padding:14px}
</style>
<div class="header"><h1>Voice Assistant</h1>
<p>Speak or type. Get answers in text and voice.</p></div>
""", unsafe_allow_html=True)

if not API_KEY:
    st.error("OPENROUTER_API_KEY not found. Add it to your .env file and restart.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Settings")
    language = st.selectbox("Language", list(LANGUAGES))
    style = st.selectbox("Assistant style", list(STYLES))
    length = st.radio("Answer length", ["short", "detailed"], format_func=str.title, horizontal=True)
    st.divider()
    voice_on = st.toggle("Voice reply", value=True)
    slow = st.toggle("Slow speech")

listen_code, voice_code = LANGUAGES[language]

stats = st.columns(3)
stats[0].metric("Language", language)
stats[1].metric("Style", style)
stats[2].metric("Questions", sum(m["role"] == "user" for m in st.session_state.messages))

col1, col2, col3 = st.columns(3)
talk = col1.button("🎤 Speak", type="primary", use_container_width=True)
replay = col2.button("Replay answer", use_container_width=True)
if col3.button("New chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

quick = None
ideas = {"Plan my day": "Help me plan a productive day.",
         "Explain a topic": "Ask me which topic I want explained.",
         "Interview practice": "Ask me one interview question and wait for my answer."}
for col, (label, prompt) in zip(st.columns(3), ideas.items()):
    if col.button(label, use_container_width=True):
        quick = prompt

question = st.chat_input("Or type your question") or quick

if talk:
    try:
        with st.spinner("Listening... speak now"):
            question = listen(listen_code)
    except sr.WaitTimeoutError:
        st.warning("I didn't hear anything. Please try again.")
    except sr.UnknownValueError:
        st.warning("Sorry, I couldn't understand that.")
    except Exception as e:
        st.error(f"Microphone or speech error: {e}")

# Show old messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking..."):
                answer = think(st.session_state.messages, language, style, length)
            st.write(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
            if voice_on:
                speak(answer, voice_code, slow)
        except Exception as e:
            st.error(f"Something went wrong: {e}")

# Replay the last answer
answers = [m["content"] for m in st.session_state.messages if m["role"] == "assistant"]
if replay and answers and not question:
    speak(answers[-1], voice_code, slow)

# Export (placed last so it includes the newest answer)
if answers:
    chat_text = "\n\n".join(f"{m['role'].title()}: {m['content']}" for m in st.session_state.messages)
    st.sidebar.download_button("Download transcript", chat_text, "transcript.txt",
                               use_container_width=True)