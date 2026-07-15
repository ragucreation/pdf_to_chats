import os
import json
from typing import List, Set
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

INDEX_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "embeddings"))
FAISS_PATH = os.path.join(INDEX_DIR, "faiss_index")
METADATA_PATH = os.path.join(INDEX_DIR, "metadata.json")

def load_metadata() -> dict:
    """Loads metadata about indexed documents."""
    if os.path.exists(METADATA_PATH):
        try:
            with open(METADATA_PATH, "r") as f:
                return json.load(f)
        except Exception:
            return {"indexed_files": []}
    return {"indexed_files": []}

def save_metadata(metadata: dict):
    """Saves metadata about indexed documents."""
    os.makedirs(INDEX_DIR, exist_ok=True)
    with open(METADATA_PATH, "w") as f:
        json.dump(metadata, f, indent=4)

def get_indexed_files() -> Set[str]:
    """Returns the set of filenames already in the vector database."""
    metadata = load_metadata()
    return set(metadata.get("indexed_files", []))

def save_vector_store(db: FAISS, new_files: List[str]):
    """Persists the FAISS index and updates document metadata."""
    os.makedirs(INDEX_DIR, exist_ok=True)
    db.save_local(FAISS_PATH)
    
    metadata = load_metadata()
    indexed_files = set(metadata.get("indexed_files", []))
    indexed_files.update(new_files)
    metadata["indexed_files"] = list(indexed_files)
    save_metadata(metadata)

def load_vector_store(embedding_model: Embeddings) -> FAISS:
    """Loads the FAISS index if it exists, otherwise returns None."""
    if os.path.exists(FAISS_PATH):
        try:
            # allow_dangerous_deserialization=True is required for loading local FAISS
            return FAISS.load_local(FAISS_PATH, embedding_model, allow_dangerous_deserialization=True)
        except Exception as e:
            print(f"Error loading FAISS index: {e}")
            return None
    return None

def build_or_update_vector_store(chunks: List[Document], embedding_model: Embeddings, filenames: List[str]) -> FAISS:
    """
    Creates a new FAISS index or appends new documents to an existing one.
    
    Args:
        chunks (List[Document]): New document chunks to embed and store.
        embedding_model (Embeddings): Embedding model to use.
        filenames (List[str]): List of source files being added.
        
    Returns:
        FAISS: Loaded/Updated FAISS database.
    """
    db = load_vector_store(embedding_model)
    
    if not chunks:
        return db
        
    if db is None:
        print("Creating new FAISS vector database...")
        db = FAISS.from_documents(chunks, embedding_model)
    else:
        print("Appending to existing FAISS vector database...")
        db.add_documents(chunks)
        
    save_vector_store(db, filenames)
    return db

def clear_vector_store():
    """Deletes the saved FAISS index and resets metadata."""
    if os.path.exists(FAISS_PATH):
        # FAISS creates two files: index.faiss and index.pkl
        for filename in ["index.faiss", "index.pkl"]:
            file_path = os.path.join(FAISS_PATH, filename)
            if os.path.exists(file_path):
                os.remove(file_path)
        try:
            os.rmdir(FAISS_PATH)
        except Exception:
            pass
            
    if os.path.exists(METADATA_PATH):
        os.remove(METADATA_PATH)
        
    print("Vector database cleared.")
