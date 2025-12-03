# Chatbot – Customer Support AI

An AI-powered customer support chatbot that can answer questions about products, services, or policies. The chatbot supports both text and speech inputs, multiple languages, and integrates with document uploads to enhance its knowledge base. It uses Azure OpenAI, Whisper, and ElevenLabs for natural language understanding and speech capabilities.

<!-- --- -->

## Features

- **Text and Voice Input**: Ask questions by typing or speaking.
- **Multi-Language Support**: English, Spanish, French, German, Chinese, Japanese, Hindi.
- **Document Upload**: Upload PDF, TXT, MD, or HTML files to enhance the chatbot's knowledge.
- **Speech Output**: AI responses can be converted to audio using ElevenLabs TTS.
- **Knowledge Base with RAG**: Supports Retrieval-Augmented Generation using FAISS vector store for storing and retrieving document chunks.
- **Chat History**: Maintains a conversational context for more relevant responses.
- **Custom UI**: Styled chat interface using Streamlit with sidebar controls.

<!-- --- -->

## Tech Stack

- **Frontend**: Streamlit
- **AI & NLP**: Azure OpenAI (GPT-4), Whisper, Google Translator
- **Vector Database**: FAISS for semantic search
- **Text-to-Speech**: ElevenLabs API
- **File Handling**: PyMuPDF, standard Python file operations
- **Other Utilities**: Python-dotenv, deep-translator, sounddevice, scipy, numpy

<!-- --- -->

## Installation

1. Clone the repository:
    ```bash
    git clone https://github.com/yourusername/chatbot.git
    cd chatbot


2. Create and activate a virtual environment:
    ```bash
    python -m venv venv
    source venv/bin/activate  # Linux/macOS
    venv\Scripts\activate     # Windows


3. Install dependencies:
    ```bash
    pip install -r requirements.txt
    Note: Streamlit, Whisper, ElevenLabs, FAISS, LangChain, Transformers, and other dependencies are required. Version compatibility may vary.


<!-- --- -->

## Environment Variables
- AZURE_OPENAI_API_KEY=<your_azure_openai_key>
- AZURE_OPENAI_ENDPOINT=<your_azure_openai_endpoint>
- AZURE_OPENAI_DEPLOYMENT_NAME=<your_azure_openai_deployment_name>
- ELEVENLABS_API_KEY=<your_elevenlabs_api_key>



Run the Streamlit app:
streamlit run app.py




## Project Structure
    chatbot/
    │
    ├─ app.py                  # Main Streamlit app
    ├─ ui.py                   # UI setup and chat display
    ├─ utils.py                # Helper functions: text extraction, AI response, TTS, transcription
    ├─ vectorstore/            # Saved FAISS vector store
    ├─ requirements.txt        # Python dependencies
    └─ .env                    # Environment variables (API keys)



## Supported File Types for Upload
- PDF
- TXT
- Markdown (MD)
- HTML
- Uploaded files are split into chunks, embedded using OpenAI embeddings, and stored in FAISS for retrieval-based responses.


## License
- MIT License – feel free to use and modify for your own projects.


## Acknowledgements
- Streamlit: Web app interface
- Azure OpenAI: GPT models
- Whisper: Speech-to-text
- ElevenLabs: Text-to-speech
- FAISS: Vector database
- LangChain: LLM orchestration