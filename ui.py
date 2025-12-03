import streamlit as st
from utils import extract_text_from_file

# ------------------------------
# Custom CSS
# ------------------------------
def apply_custom_css():
    st.markdown("""
    <style>
    .chat-message { padding: 10px; border-radius: 10px; margin: 8px 0; font-size: 16px; line-height: 1.5; }
    .chat-user { background: #DCF8C6; text-align: right; }
    .chat-bot { background: #F1F0F0; text-align: left; }
    .stButton>button { background-color: #4F46E5; color: white; border-radius: 8px; padding: 8px 16px; border: none; }
    .stButton>button:hover { background-color: #4338CA; }
    .stTextInput input { border: 2px solid #4F46E5 !important; border-radius: 6px !important; }
    </style>
    """, unsafe_allow_html=True)


# ------------------------------
# Setup UI
# ------------------------------
def setup_ui(reset_chat, remove_file):
    st.set_page_config(page_title="AI Chatbot", layout="wide")
    apply_custom_css()

    with st.sidebar:
        st.title("AI Chatbot")
        st.markdown("----")

        languages = {
            "English": "en",
            "Spanish": "es",
            "French": "fr",
            "German": "de",
            "Chinese": "zh-CN",
            "Japanese": "ja",
            "Hindi": "hi"
        }
        selected_language = st.selectbox("Select Language", list(languages.keys()), index=0)
        st.session_state.language_code = languages[selected_language]

        st.markdown("### Add Knowledge")
        upload_file = st.file_uploader("Upload documents", type=["pdf", "txt", "md", "html"])
        if upload_file is not None:
            content = extract_text_from_file(upload_file)
            st.session_state.uploaded_files.append({"name": upload_file.name, "content": content})
            st.session_state.knowledge_updated = True
            st.success(f"Uploaded: {upload_file.name}")


# ------------------------------
# Display chat messages
# ------------------------------
def display_chat_messages():
    for chat in st.session_state.chat_history:
        if chat["role"] == "user":
            st.markdown(f"**You:** {chat['content']}")
        else:
            st.markdown(f"**Bot:** {chat['content']}")