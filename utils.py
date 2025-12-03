import os
import tempfile
import fitz
import streamlit as st
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import CharacterTextSplitter

# For the chain, this order
try:
    from langchain.chains import ConversationalRetrievalChain
except ImportError:
    from langchain_classic.chains import ConversationalRetrievalChain

from deep_translator import GoogleTranslator
from elevenlabs.client import ElevenLabs
import whisper
import sounddevice as sd
from scipy.io.wavfile import write


import openai

load_dotenv()
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")

AZURE_OPENAI_API_KEY = os.getenv("AZURE_OPENAI_API_KEY")
AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_DEPLOYMENT_NAME = os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME")

# Configure OpenAI client for Azure
openai.api_type = "azure"
openai.api_key = AZURE_OPENAI_API_KEY
openai.api_base = AZURE_OPENAI_ENDPOINT
openai.api_version = "2024-08-01-preview"



VECTOR_STORE_DIR = "vectorstore"
VECTOR_STORE_PATH = os.path.join(VECTOR_STORE_DIR, "company_vectorstore")
DOC_FILE = "company_docs.txt"

# ------------------------------
# Load or create vectorstore
# ------------------------------
def load_vectorstore():
    if st.session_state.vectorstore is not None:
        return st.session_state.vectorstore

    embeddings = OpenAIEmbeddings(api_key=AZURE_OPENAI_API_KEY)

    if os.path.exists(VECTOR_STORE_PATH) and not st.session_state.knowledge_updated:
        try:
            vectorstore = FAISS.load_local(
                VECTOR_STORE_PATH,
                embeddings,
                allow_dangerous_deserialization=True
            )
            st.session_state.vectorstore = vectorstore
            return vectorstore
        except Exception as e:
            st.error(f"Error loading vectorstore: {e}")

    # Create new vectorstore
    try:
        text = ""
        if os.path.exists(DOC_FILE):
            with open(DOC_FILE, "r", encoding="utf-8") as f:
                text = f.read()

        for file_info in st.session_state.uploaded_files:
            text += f"\n\n{file_info['content']}"

        text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        docs = text_splitter.split_text(text)
        vectorstore = FAISS.from_texts(docs, embeddings)
        vectorstore.save_local(VECTOR_STORE_PATH)

        st.session_state.vectorstore = vectorstore
        st.session_state.knowledge_updated = False
        return vectorstore
    except Exception as e:
        st.error(f"Error creating vectorstore: {e}")
        return None

# ------------------------------
# Whisper transcription
# ------------------------------
def whisper_transcribe(duration=5, samplerate=16000):
    audio = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
    sd.wait()
    temp_audio_file = tempfile.mktemp(suffix=".wav")
    write(temp_audio_file, samplerate, (audio * 32767).astype("int16"))
    model = whisper.load_model("base")
    result = model.transcribe(temp_audio_file)
    os.remove(temp_audio_file)
    return result["text"]

# ------------------------------
# ElevenLabs TTS
# ------------------------------
def elevenlabs_tts(text, lang="en", voice="Sam"):
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    audio = client.generate(
        text=text,
        voice=voice,
        model="eleven_multilingual_v2" if lang != "en" else "Eleven Multilingual v2"
    )
    temp_audio_file = tempfile.mktemp(suffix=".mp3")
    with open(temp_audio_file, "wb") as f:
        for chunk in audio:
            f.write(chunk)
    return temp_audio_file


# ------------------------------
# Extract text from uploaded files
# ------------------------------
def extract_text_from_file(uploaded_file):
    file_content = uploaded_file.getvalue()
    file_extension = uploaded_file.name.split(".")[-1].lower()

    if file_extension == "pdf":
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{file_extension}") as tmp_file:
                tmp_file.write(file_content)
                temp_file_path = tmp_file.name

            doc = fitz.open(temp_file_path)
            text = "".join(page.get_text() for page in doc)
            os.unlink(temp_file_path)
            return text
        except Exception as e:
            st.error(f"Error extracting text from PDF: {e}")
            return ""

    elif file_extension in ["txt", "md", "html"]:
        return file_content.decode("utf-8")

    else:
        st.warning(f"Unsupported file type: {file_extension}")
        return ""
    

# # file-> text -> vector 
# # speech -> text 
# # text -> speech 
# # -- done ---
# # model -> ai response last 


# ------------------------------
# Generate AI response
# ------------------------------
def get_ai_response(query, lang="en"):
    vectorstore = load_vectorstore()
    if not vectorstore:
        return "Error loading knowledge base.", []

    query_en = GoogleTranslator(source=lang, target="en").translate(query) if lang != "en" else query

    try:

        # OpenAI key
        # llm = ChatOpenAI(model="gpt-3.5-turbo", openai_api_key=AZURE_OPENAI_KEY)

        llm = ChatOpenAI(
            model_name="gpt-4-km",  
            openai_api_key=AZURE_OPENAI_API_KEY,
            openai_api_base=AZURE_OPENAI_ENDPOINT,
            openai_api_type="azure",
            openai_api_version="2024-08-01-preview"
        )


        qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vectorstore.as_retriever(search_kwargs={"k": 3}),
        return_source_documents=True
        )


        result = qa_chain({"question": query_en, "chat_history": st.session_state.conversation_history})
        answer_en = result["answer"]
        sources = [doc.page_content[:150] + "..." for doc in result.get("source_documents", [])]

        answer = GoogleTranslator(source="en", target=lang).translate(answer_en) if lang != "en" else answer_en

        st.session_state.conversation_history.append((query_en, answer_en))

        return answer, sources

    except Exception as e:
        return f"Error generating response: {e}", []