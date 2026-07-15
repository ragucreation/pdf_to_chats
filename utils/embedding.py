import os
from langchain_core.embeddings import Embeddings

def get_embedding_model(provider: str = "gemini", api_key: str = None) -> Embeddings:
    """
    Returns an embedding model instance based on the provider.
    
    Args:
        provider (str): One of 'gemini', 'openai', 'huggingface', 'ollama'.
        api_key (str): Optional API key. If not provided, it looks in environment variables.
        
    Returns:
        Embeddings: LangChain Embeddings instance.
    """
    provider = provider.lower()
    
    if provider == "gemini":
        from langchain_google_genai import GoogleGenerativeAIEmbeddings
        # Gemini uses GOOGLE_API_KEY
        key = api_key or os.getenv("GOOGLE_API_KEY")
        if not key:
            raise ValueError("Google API Key not found. Please set GOOGLE_API_KEY or provide it.")
        return GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=key)
        
    elif provider == "openai":
        from langchain_openai import OpenAIEmbeddings
        key = api_key or os.getenv("OPENAI_API_KEY")
        if not key:
            raise ValueError("OpenAI API Key not found. Please set OPENAI_API_KEY or provide it.")
        return OpenAIEmbeddings(model="text-embedding-3-small", openai_api_key=key)
        
    elif provider == "huggingface":
        # Fallback to local HuggingFace embeddings
        from langchain_community.embeddings import HuggingFaceEmbeddings
        model_name = os.getenv("HF_MODEL_NAME", "BAAI/bge-small-en-v1.5")
        print(f"Loading local HuggingFace Embeddings model: {model_name}...")
        return HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

    elif provider == "ollama":
        # Local Ollama embeddings — no API key required
        from langchain_ollama import OllamaEmbeddings
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        model_name = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
        print(f"Using Ollama Embeddings model: {model_name} at {base_url}")
        return OllamaEmbeddings(model=model_name, base_url=base_url)
        
    else:
        raise ValueError(f"Unsupported embedding provider: {provider}")
