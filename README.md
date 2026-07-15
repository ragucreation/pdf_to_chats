# Intelligent PDF Chat Assistant using RAG and Large Language Models

**Author:** RAGUVARAN

An advanced AI-powered document analysis system that allows users to upload single or multiple PDFs, perform semantic searches across them, and chat with documents in natural language. The assistant retrieves relevant pages, highlights source paragraphs, and generates context-aware answers complete with page-level citations.

---

## 🚀 Key Features

### 🌟 Core Features
- **Multi-Document Support**: Process and chat with multiple PDF files simultaneously.
- **Page-Level Citations**: Interactive source pills show the exact page and source document for every claim.
- **Persistent Conversational Memory**: Supports multi-turn conversations while retaining previous context.
- **Optimized FAISS Search**: Local, fast vector storage using hierarchical indexing for semantic matching.

### ✨ Advanced Features
- **Interactive Quiz Generator**: Dynamically designs multiple-choice quizzes from your PDFs, complete with answers and context-based explanations.
- **3D Flip Flashcards**: Automatically extracts key terminology and concepts into interactive front-to-back study cards.
- **Side-by-Side Comparison**: Input comparative queries and compile synthesized comparison results across uploaded PDFs.
- **Document Summarization**: One-click extraction of executive summaries and key bullet points.
- **🎙️ Voice UI Capabilities**: Integrated client-side Speech-to-Text (record question using your microphone) and Text-to-Speech (reads answers aloud).
- **Export Capabilities**: Save your entire chat history as Markdown documents.

---

## 🏗️ AI Architecture

```
User
 │
Upload PDF(s)
 │
PDF Parser (PyMuPDF)
 │
Text Extraction (Page-by-page)
 │
Chunking (RecursiveCharacterTextSplitter)
 │
Embedding Model (Gemini / OpenAI / BGE Local)
 │
Vector Database (FAISS)
 │
Retriever (Similarity Search)
 │
LLM (Gemini 1.5 Flash / GPT-4o Mini / Llama 3.1)
 │
Answer Output + Citations (Streamlit App)
```

---

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend API**: FastAPI, Uvicorn
- **Vector DB**: FAISS (Facebook AI Similarity Search)
- **Framework**: LangChain, Pydantic
- **Parsing**: PyMuPDF (`fitz`)
- **LLM Integrations**: Google Gemini, OpenAI, Ollama (Llama 3.1 / Gemma 2)

---

## 📂 Folder Structure

```
pdf-chat-assistant/
│
├── requirements.txt         # Project dependencies
├── README.md                # System documentation
├── api.py                   # FastAPI backend server
├── app.py                   # Streamlit frontend application
│
├── utils/                   # RAG Core utilities
│   ├── __init__.py
│   ├── pdf_loader.py        # PyMuPDF parser (with scanned doc checks)
│   ├── chunker.py           # Text splitter and chunk ID generator
│   ├── embedding.py         # Embedding model factory (Gemini, OpenAI, HuggingFace)
│   ├── vector_db.py         # FAISS database manager
│   ├── prompt.py            # Custom prompts library (QA, Summarize, Quiz, Flashcard)
│   └── rag.py               # Main retrieval and generator pipeline
│
├── data/                    # Local storage space
├── uploads/                 # Uploaded source PDFs
├── embeddings/              # Saved FAISS index binaries
├── models/                  # Custom offline model checkpoint directory
├── frontend/                # Custom frontend resources
└── backend/                 # Custom backend resources
```

---

## ⚡ Installation and Setup

### 1. Clone & Set Up Workspace
Navigate to your project folder:
```bash
cd "d:\programs\case study\pdf to chat"
```

### 2. Set Up Virtual Environment (Optional but Recommended)
```bash
python -m venv venv
venv\Scripts\activate     # On Windows
source venv/bin/activate  # On macOS/Linux
```

### 3. Install Dependencies
Install all required libraries listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables
Create a `.env` file in the root directory (or enter keys directly inside the application's UI settings panel):
```env
GOOGLE_API_KEY="your-gemini-api-key"
OPENAI_API_KEY="your-openai-api-key"
OLLAMA_BASE_URL="http://localhost:11434"
```

---

## 🚦 How to Run

To run the application, you need to launch both the **FastAPI Backend Server** and the **Streamlit Frontend Application**.

### Step 1: Start the Backend API
Run Uvicorn to start the FastAPI server on port 8000:
```bash
uvicorn api:app --reload --port 8000
```
- API Docs will be available at: [http://localhost:8000/docs](http://localhost:8000/docs)

### Step 2: Start the Frontend UI
In a separate terminal, launch the Streamlit app:
```bash
streamlit run app.py --server.port 8501
```
- The web app will open automatically in your browser at: [http://localhost:8501](http://localhost:8501)

---

## 💡 How to Use

1. **Configure Engine**: In the left sidebar, choose your provider (Gemini, OpenAI, or Ollama) and input your API key (if using Gemini/OpenAI).
2. **Upload Documents**: Drag and drop single or multiple PDF documents into the file uploader and click **Process & Index PDFs**.
3. **Start Chatting**: Type your questions in the input field. View citations by clicking on page source pills to expand the exact paragraphs retrieved.
4. **Speak/Listen**: Click **Record** to dictate your question, and click the **Read Answer** button below the bot response to hear it read out loud.
5. **Study**: Open the **Quiz** or **Flashcard** tabs to generate educational materials based on your documents.
