import os
import shutil
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import utils
from utils.pdf_loader import load_pdf
from utils.chunker import split_documents
from utils.embedding import get_embedding_model
from utils.vector_db import (
    build_or_update_vector_store,
    load_vector_store,
    get_indexed_files,
    clear_vector_store
)
from utils.rag import (
    query_rag,
    generate_summary,
    generate_quiz,
    generate_flashcards,
    compare_documents
)

app = FastAPI(
    title="Intelligent PDF Chat Assistant API",
    description="RAG-based API backend for processing PDFs and asking questions with citations.",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Pydantic Schemas
class ChatRequest(BaseModel):
    query: str
    provider: str = "gemini"
    api_key: Optional[str] = None
    model_name: Optional[str] = None
    chat_history: Optional[List[Dict[str, Any]]] = []

class TaskRequest(BaseModel):
    provider: str = "gemini"
    api_key: Optional[str] = None
    model_name: Optional[str] = None

class CompareRequest(BaseModel):
    query: str
    provider: str = "gemini"
    api_key: Optional[str] = None
    model_name: Optional[str] = None

# Endpoints
@app.get("/")
def read_root():
    return {"message": "Welcome to the Intelligent PDF Chat Assistant API!"}

@app.post("/upload")
async def upload_documents(
    files: List[UploadFile] = File(...),
    provider: str = Form("gemini"),
    api_key: Optional[str] = Form(None)
):
    """
    Uploads multiple PDF files, extracts text, chunks them, generates embeddings,
    and indexes them in the FAISS vector database.
    """
    try:
        # Load embedding model based on settings
        embedding_model = get_embedding_model(provider=provider, api_key=api_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    already_indexed = get_indexed_files()
    new_chunks = []
    processed_files = []
    
    for file in files:
        if not file.filename.endswith(".pdf"):
            continue
            
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        
        # Save file to uploads folder
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
            
        # Skip embedding if already indexed to save time/tokens
        if file.filename in already_indexed:
            print(f"File '{file.filename}' already indexed. Skipping chunking/embedding.")
            processed_files.append(file.filename)
            continue
            
        try:
            # Load and parse PDF
            pages = load_pdf(file_path)
            # Split page text into chunks
            chunks = split_documents(pages)
            new_chunks.extend(chunks)
            processed_files.append(file.filename)
        except Exception as e:
            # Clean up the file if processing failed
            if os.path.exists(file_path):
                os.remove(file_path)
            raise HTTPException(status_code=500, detail=f"Failed to process file '{file.filename}': {str(e)}")
            
    if new_chunks:
        try:
            # Embed and build/update vector store
            build_or_update_vector_store(new_chunks, embedding_model, processed_files)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update vector database: {str(e)}")
            
    return {
        "status": "success",
        "message": f"Successfully indexed {len(processed_files)} file(s).",
        "files": processed_files
    }

@app.post("/chat")
def chat_with_docs(request: ChatRequest):
    """
    RAG Chat endpoint. Searches the vector database and answers the user query.
    """
    try:
        embedding_model = get_embedding_model(provider=request.provider, api_key=request.api_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Embedding setup failed: {str(e)}")
        
    vector_db = load_vector_store(embedding_model)
    if not vector_db:
        raise HTTPException(
            status_code=400, 
            detail="Vector database is empty. Please upload some PDF files first."
        )
        
    try:
        answer, citations = query_rag(
            query=request.query,
            vector_db=vector_db,
            provider=request.provider,
            api_key=request.api_key,
            model_name=request.model_name,
            chat_history=request.chat_history
        )
        return {
            "answer": answer,
            "citations": citations
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat execution failed: {str(e)}")

@app.post("/summarize")
def summarize_docs(request: TaskRequest):
    """Generates a summary of the indexed documents."""
    try:
        embedding_model = get_embedding_model(provider=request.provider, api_key=request.api_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    vector_db = load_vector_store(embedding_model)
    if not vector_db:
        raise HTTPException(status_code=400, detail="No documents uploaded yet.")
        
    try:
        summary = generate_summary(vector_db, request.provider, request.api_key, request.model_name)
        return {"summary": summary}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary generation failed: {str(e)}")

@app.post("/quiz")
def quiz_docs(request: TaskRequest):
    """Generates an interactive multiple-choice quiz from the indexed documents."""
    try:
        embedding_model = get_embedding_model(provider=request.provider, api_key=request.api_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    vector_db = load_vector_store(embedding_model)
    if not vector_db:
        raise HTTPException(status_code=400, detail="No documents uploaded yet.")
        
    try:
        quiz_raw = generate_quiz(vector_db, request.provider, request.api_key, request.model_name)
        return {"quiz": quiz_raw}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")

@app.post("/flashcards")
def flashcard_docs(request: TaskRequest):
    """Generates a set of flashcards from the indexed documents."""
    try:
        embedding_model = get_embedding_model(provider=request.provider, api_key=request.api_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    vector_db = load_vector_store(embedding_model)
    if not vector_db:
        raise HTTPException(status_code=400, detail="No documents uploaded yet.")
        
    try:
        flashcards_raw = generate_flashcards(vector_db, request.provider, request.api_key, request.model_name)
        return {"flashcards": flashcards_raw}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Flashcards generation failed: {str(e)}")

@app.post("/compare")
def compare_docs_endpoint(request: CompareRequest):
    """Compares information across documents for a specific topic query."""
    try:
        embedding_model = get_embedding_model(provider=request.provider, api_key=request.api_key)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
        
    vector_db = load_vector_store(embedding_model)
    if not vector_db:
        raise HTTPException(status_code=400, detail="No documents uploaded yet.")
        
    try:
        comparison = compare_documents(request.query, vector_db, request.provider, request.api_key, request.model_name)
        return {"comparison": comparison}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")

@app.get("/documents")
def get_documents():
    """Returns a list of all currently indexed files."""
    return {"files": list(get_indexed_files())}

@app.post("/clear")
def clear_all():
    """Clears the vector store and deletes all uploaded PDF files."""
    try:
        # Clear database
        clear_vector_store()
        
        # Clear uploads folder
        if os.path.exists(UPLOAD_DIR):
            for file in os.listdir(UPLOAD_DIR):
                file_path = os.path.join(UPLOAD_DIR, file)
                if os.path.isfile(file_path):
                    os.remove(file_path)
                    
        return {"status": "success", "message": "Vector store and uploads successfully cleared."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear store: {str(e)}")
