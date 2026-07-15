import sys
errors = []

checks = [
    ('pdf_loader', 'from utils.pdf_loader import load_pdf'),
    ('chunker', 'from utils.chunker import split_documents'),
    ('embedding', 'from utils.embedding import get_embedding_model'),
    ('vector_db', 'from utils.vector_db import build_or_update_vector_store, load_vector_store, get_indexed_files, clear_vector_store'),
    ('prompt', 'from utils.prompt import QA_SYSTEM_PROMPT, SUMMARIZATION_PROMPT, QUIZ_PROMPT, FLASHCARD_PROMPT, COMPARISON_PROMPT'),
    ('rag', 'from utils.rag import query_rag, generate_summary, generate_quiz, generate_flashcards, compare_documents'),
    ('fastapi/uvicorn/pydantic', 'import fastapi, uvicorn, pydantic'),
    ('ChatGoogleGenerativeAI + Embeddings', 'from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings'),
    ('ChatOpenAI + OpenAIEmbeddings', 'from langchain_openai import ChatOpenAI, OpenAIEmbeddings'),
    ('ChatOllama (langchain_ollama)', 'from langchain_ollama import ChatOllama'),
    ('OllamaEmbeddings (langchain_ollama)', 'from langchain_ollama import OllamaEmbeddings'),
    ('HuggingFaceEmbeddings', 'from langchain_community.embeddings import HuggingFaceEmbeddings'),
    ('FAISS vectorstore', 'from langchain_community.vectorstores import FAISS'),
    ('streamlit', 'import streamlit'),
]

for name, stmt in checks:
    try:
        exec(stmt)
        print(f'[PASS] {name}')
    except Exception as e:
        print(f'[FAIL] {name}: {e}')
        errors.append(name)

# Extra: check streamlit version
try:
    import streamlit
    print(f'       streamlit version: {streamlit.__version__}')
except:
    pass

print()
if errors:
    print(f'FAILED: {len(errors)} issue(s): {errors}')
    sys.exit(1)
else:
    print(f'All {len(checks)} checks PASSED. Project is healthy.')
