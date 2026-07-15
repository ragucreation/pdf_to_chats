import os
from pypdf import PdfReader
from typing import List, Dict, Any

def load_pdf(file_path: str) -> List[Dict[str, Any]]:
    """
    Loads a PDF file and extracts text page-by-page.
    
    Args:
        file_path (str): Absolute path to the PDF file.
        
    Returns:
        List[Dict[str, Any]]: A list of dictionaries, each containing:
            - "text": Extracted text of the page.
            - "page_number": 1-based page number.
            - "source": Filename of the PDF.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found at: {file_path}")
        
    doc_name = os.path.basename(file_path)
    documents = []
    
    try:
        reader = PdfReader(file_path)
        total_pages = len(reader.pages)
        empty_pages = 0
        
        for page_idx in range(total_pages):
            page = reader.pages[page_idx]
            text = page.extract_text()
            if text:
                text = text.strip()
            else:
                text = ""
            
            # Simple check for empty/scanned pages
            if not text:
                empty_pages += 1
                text = "[Scanned Page / Image Content - Text extraction unavailable]"
                
            documents.append({
                "text": text,
                "page_number": page_idx + 1,
                "source": doc_name
            })
            
        # If more than 80% of pages are empty, flag as potentially scanned
        if total_pages > 0 and (empty_pages / total_pages) > 0.8:
            print(f"Warning: '{doc_name}' seems to be a scanned PDF. Text extraction might be incomplete.")
            
    except Exception as e:
        print(f"Error loading PDF {file_path}: {e}")
        raise e
        
    return documents
