from typing import List, Dict, Any
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

def split_documents(
    pages: List[Dict[str, Any]], 
    chunk_size: int = 1000, 
    chunk_overlap: int = 200
) -> List[Document]:
    """
    Splits page-level documents into smaller chunks for vector embeddings.
    
    Args:
        pages (List[Dict[str, Any]]): List of pages containing 'text', 'page_number', and 'source'.
        chunk_size (int): Max character length of a chunk.
        chunk_overlap (int): Overlap size between adjacent chunks.
        
    Returns:
        List[Document]: List of LangChain Document objects with updated metadata.
    """
    langchain_docs = []
    for page in pages:
        doc = Document(
            page_content=page["text"],
            metadata={
                "source": page["source"],
                "page": page["page_number"]
            }
        )
        langchain_docs.append(doc)
        
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = splitter.split_documents(langchain_docs)
    
    # Add unique chunk ids and display names for citation referencing
    for idx, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"{chunk.metadata['source']}_p{chunk.metadata['page']}_c{idx}"
        
    return chunks
