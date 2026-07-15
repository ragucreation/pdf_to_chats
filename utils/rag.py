import os
from typing import List, Dict, Any, Tuple
from langchain_core.documents import Document
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.prompts import PromptTemplate

# Import Prompts
from utils.prompt import (
    QA_SYSTEM_PROMPT,
    SUMMARIZATION_PROMPT,
    QUIZ_PROMPT,
    FLASHCARD_PROMPT,
    COMPARISON_PROMPT
)

def get_llm(provider: str = "gemini", api_key: str = None, model_name: str = None):
    """
    Returns the appropriate LLM chat model instance based on configuration.
    """
    provider = provider.lower()
    
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        key = api_key or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise ValueError("Google API Key not found. Please set GOOGLE_API_KEY or provide it.")
        model = model_name or "gemini-1.5-flash"
        return ChatGoogleGenerativeAI(model=model, google_api_key=key, temperature=0.2)
        
    elif provider == "openai":
        from langchain_openai import ChatOpenAI
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("OpenAI API Key not found. Please set OPENAI_API_KEY or provide it.")
        model = model_name or "gpt-4o-mini"
        return ChatOpenAI(model=model, openai_api_key=key, temperature=0.2)
        
    elif provider == "ollama":
        from langchain_ollama import ChatOllama
        model = model_name or "gemma4:31b-cloud"
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        return ChatOllama(model=model, base_url=base_url, temperature=0.2)
        
    else:
        raise ValueError(f"Unsupported LLM provider: {provider}")

def query_rag(
    query: str,
    vector_db,
    provider: str = "gemini",
    api_key: str = None,
    model_name: str = None,
    chat_history: List[Dict[str, str]] = None,
    k: int = 5
) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Queries the vector database, constructs the prompt context, feeds it to the LLM,
    and returns the LLM's response along with citations (source documents and pages).
    
    Args:
        query (str): The user question.
        vector_db: FAISS index object.
        provider (str): 'gemini', 'openai', or 'ollama'.
        api_key (str): Optional API key for LLM provider.
        model_name (str): Optional name of model to query.
        chat_history (List[Dict[str, str]]): List of previous chat messages.
        k (int): Number of source documents to retrieve.
        
    Returns:
        Tuple[str, List[Dict[str, Any]]]: The LLM generated answer, and a list of citation details.
    """
    if chat_history is None:
        chat_history = []
        
    # 1. Retrieve relevant chunks
    docs = vector_db.similarity_search(query, k=k)
    
    # 2. Format Context
    context_parts = []
    citations = []
    
    for idx, doc in enumerate(docs):
        meta = doc.metadata
        source_name = meta.get("source", "Unknown Document")
        page_num = meta.get("page", 1)
        chunk_id = meta.get("chunk_id", f"c_{idx}")
        
        context_parts.append(
            f"--- Snippet {idx+1} | Source: {source_name} | Page: {page_num} ---\n"
            f"{doc.page_content}\n"
        )
        
        citations.append({
            "source": source_name,
            "page": page_num,
            "snippet": doc.page_content,
            "chunk_id": chunk_id
        })
        
    context_str = "\n".join(context_parts)
    
    # 3. Format Chat History
    chat_history_str = ""
    for msg in chat_history:
        role = msg.get("role", "user").capitalize()
        content = msg.get("content", "")
        chat_history_str += f"{role}: {content}\n"
        
    # 4. Construct Prompt
    prompt_template = PromptTemplate.from_template(QA_SYSTEM_PROMPT)
    filled_prompt = prompt_template.format(
        context=context_str,
        chat_history=chat_history_str
    )
    
    # 5. Call LLM
    llm = get_llm(provider, api_key, model_name)
    
    messages = [
        SystemMessage(content=filled_prompt),
        HumanMessage(content=query)
    ]
    
    response = llm.invoke(messages)
    
    # Clean up redundant duplicate citations in metadata list
    seen_citations = set()
    unique_citations = []
    for cit in citations:
        key = (cit["source"], cit["page"])
        if key not in seen_citations:
            seen_citations.add(key)
            unique_citations.append(cit)
            
    return response.content, unique_citations

def generate_summary(
    vector_db,
    provider: str = "gemini",
    api_key: str = None,
    model_name: str = None,
    max_chunks: int = 15
) -> str:
    """
    Retrieves key chunks from the database to generate an overall summary of the documents.
    """
    # Simply fetch a spread of chunks (using similarity search for "main topics" or fetching doc chunks)
    # Since FAISS is loaded, we can run a wide search
    docs = vector_db.similarity_search("executive summary main findings introduction conclusion key points", k=max_chunks)
    
    context_str = "\n".join([f"[Source: {d.metadata.get('source', 'Doc')} Page {d.metadata.get('page', '1')}]\n{d.page_content}" for d in docs])
    
    prompt = SUMMARIZATION_PROMPT.format(context=context_str)
    
    llm = get_llm(provider, api_key, model_name)
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content

def generate_quiz(
    vector_db,
    provider: str = "gemini",
    api_key: str = None,
    model_name: str = None,
    k: int = 10
) -> str:
    """
    Generates a multiple-choice quiz based on retrieved document contents.
    """
    docs = vector_db.similarity_search("concepts definitions key facts data results", k=k)
    context_str = "\n".join([d.page_content for d in docs])
    
    prompt = QUIZ_PROMPT.format(context=context_str)
    
    llm = get_llm(provider, api_key, model_name)
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content

def generate_flashcards(
    vector_db,
    provider: str = "gemini",
    api_key: str = None,
    model_name: str = None,
    k: int = 10
) -> str:
    """
    Generates a set of flashcards based on retrieved document contents.
    """
    docs = vector_db.similarity_search("terms vocabulary core ideas definitions questions answers", k=k)
    context_str = "\n".join([d.page_content for d in docs])
    
    prompt = FLASHCARD_PROMPT.format(context=context_str)
    
    llm = get_llm(provider, api_key, model_name)
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content

def compare_documents(
    query: str,
    vector_db,
    provider: str = "gemini",
    api_key: str = None,
    model_name: str = None,
    k: int = 8
) -> str:
    """
    Compares information across multiple documents for a specific user query.
    """
    docs = vector_db.similarity_search(query, k=k)
    context_parts = []
    
    for idx, doc in enumerate(docs):
        meta = doc.metadata
        context_parts.append(
            f"--- Document: {meta.get('source')} | Page: {meta.get('page')} ---\n"
            f"{doc.page_content}\n"
        )
        
    context_str = "\n".join(context_parts)
    prompt = COMPARISON_PROMPT.format(context=context_str, query=query)
    
    llm = get_llm(provider, api_key, model_name)
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content
