"""
DOCX File Parser
Extracts text, tables and metadata from DOCX files.
"""
from typing import List
from app.parsers.base import FileParser
from app.models.base import Document
from pathlib import Path
import hashlib


class DOCXParser(FileParser):
    """Parses Word documents (.docx)"""
    
    def parse(self, file_path: str) -> List[Document]:
        path = Path(file_path)
        filename = path.name
        
        try:
            from docx import Document as DocxDocument
            doc = DocxDocument(file_path)
        except ImportError:
            raise ImportError("python-docx is not installed. Run: pip install python-docx")
        
        # Extract text from paragraphs
        text_content = ""
        paragraphs = []
        
        for para in doc.paragraphs:
            if para.text.strip():
                text_content += para.text + "\n"
                paragraphs.append(para.text)
        
        # Extract tables
        tables_data = []
        if doc.tables:
            for table in doc.tables:
                table_data = []
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                tables_data.append(table_data)
        
        # Generate content hash
        content_hash = hashlib.sha256(text_content.encode('utf-8')).hexdigest()
        
        # Extract DOCX metadata
        core_props = doc.core_properties
        doc_metadata = {
            "author": core_props.author or "Unknown",
            "created": str(core_props.created) if core_props.created else None,
            "modified": str(core_props.modified) if core_props.modified else None,
            "last_modified_by": core_props.last_modified_by,
            "pages": len(paragraphs) if paragraphs else 0,
            "tables_count": len(tables_data)
        }
        
        metadata = {
            "filename": filename,
            "file_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "tables": tables_data,
            **doc_metadata
        }
        
        # Return document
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
