import os
import streamlit as st
from dotenv import load_dotenv
from ui import setup_ui, display_chat_messages
from utils import (
    load_vectorstore,
    get_ai_response,
    whisper_transcribe,
    elevenlabs_tts
)

load_dotenv()


# ------------------------------
# Session state defaults
# ------------------------------
for key, default in [
    ('chat_history', []), ('conversation_history', []), ('vectorstore', None),
    ('uploaded_files', []), ('knowledge_updated', False), ('user_input', ""),
    ('recording_state', 'ready'), ('speech_text', "")
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ------------------------------
# Reset chat
# ------------------------------
def reset_chat():
    st.session_state.chat_history = []
    st.session_state.conversation_history = []
    st.session_state.user_input = ""
    st.rerun()


# ------------------------------
# Audio recording
# ------------------------------
def start_recording():
    st.session_state.recording_state = "listening"
    st.rerun()


def record_and_transcribe():
    status_area = st.empty()
    try:
        status_area.markdown("Listening...", unsafe_allow_html=True)
        transcript = whisper_transcribe()
        st.session_state.user_input = transcript
        status_area.markdown("Done! Click Send.", unsafe_allow_html=True)
        st.session_state.recording_state = "ready"
    except Exception as e:
        status_area.error(f"Error: {e}")
        st.session_state.recording_state = "ready"


# ------------------------------
# Send query
# ------------------------------
def send_query():
    if st.session_state.user_input:
        query = st.session_state.user_input
        st.session_state.chat_history.append({"role": "user", "content": query})
        language_code = st.session_state.get("language_code", "en")

        with st.spinner("Thinking..."):
            answer, sources = get_ai_response(query, lang=language_code)
            audio_file = elevenlabs_tts(answer, lang=language_code) if answer else None

        st.session_state.chat_history.append({
            "role": "assistant",
            "content": answer,
            "audio": audio_file,
            "sources": sources
        })
        st.session_state.user_input = ""
        st.rerun()


# ------------------------------
# Main
# ------------------------------
def main():
    setup_ui(reset_chat=reset_chat, remove_file=None)

    # st.image("logo.png")
    st.title("AI Chatbot")
    st.markdown("Ask questions about products, services, or policies")

    chat_container = st.container()
    with chat_container:
        display_chat_messages()

    st.markdown("### Ask a Question")
    col1, col2, col3 = st.columns([6, 1, 1])

    with col1:
        st.session_state.user_input = st.text_input(
            "Type your question...",
            value=st.session_state.user_input,
            label_visibility="collapsed"
        )

    with col2:
        if st.session_state.recording_state == "listening":
            record_and_transcribe()
        elif st.button("🎤 Speak"):
            start_recording()

    with col3:
        if st.button("Send"):
            send_query()

    with st.expander("How to use Euron AI Chatbot", expanded=False):
        st.markdown("""
        1. Ask questions by typing or speaking.
        2. Upload documents to enhance AI knowledge.
        3. Change language in the sidebar.
        4. Reset chat anytime from the sidebar.
        """)


if __name__ == "__main__":
    main()