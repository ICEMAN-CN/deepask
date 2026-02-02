"""
PDF File Parser
Extracts text and structure from PDF files using PyPDF2.
"""
from typing import List
from app.parsers.base import FileParser
from app.models.base import Document
from pathlib import Path
import hashlib


class PDFParser(FileParser):
    """Parses PDF documents"""
    
    def parse(self, file_path: str) -> List[Document]:
        path = Path(file_path)
        filename = path.name
        
        try:
            import pypdf2
            reader = pypdf2.PdfReader(file_path)
        except ImportError:
            raise ImportError("pypdf2 is not installed. Run: pip install pypdf2")
        
        # Extract text from all pages
        text_content = ""
        pages = []
        
        for page_num, page in enumerate(reader.pages):
            page_text = page.extract_text()
            if page_text:
                text_content += f"\n\nPage {page_num + 1}:\n{page_text}"
                pages.append(page_num + 1)
        
        # Generate content hash
        content_hash = hashlib.sha256(text_content.encode('utf-8')).hexdigest()
        
        # Extract PDF metadata
        pdf_metadata = reader.metadata
        
        metadata = {
            "filename": filename,
            "pages": len(pages),
            "file_type": "application/pdf",
            "pdf_metadata": pdf_metadata if pdf_metadata else {}
        }
        
        # Return document (content can be chunked later)
        doc = Document(
            id=f"doc_{content_hash[:16]}",
            tenant_id="default",
            title=filename,
            content=text_content,
            metadata=metadata,
            embedding=None,
            source_type="local_file",
            content_hash=content_hash
        )
        
        return [doc]
