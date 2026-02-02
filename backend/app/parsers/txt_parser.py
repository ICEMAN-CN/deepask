"""
TXT File Parser
Simple text extraction with basic metadata.
"""
from typing import List
from app.parsers.base import FileParser
from app.models.base import Document
from pathlib import Path
import hashlib


class TXTParser(FileParser):
    """Parses plain text files"""
    
    def parse(self, file_path: str) -> List[Document]:
        # Extract filename and size
        path = Path(file_path)
        filename = path.name
        
        # Read content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except UnicodeDecodeError:
            # Fallback encoding
            with open(file_path, 'r', encoding='gbk') as f:
                content = f.read()
        
        # Generate content hash for deduplication
        content_hash = hashlib.sha256(content.encode('utf-8')).hexdigest()
        
        # Basic metadata
        metadata = {
            "filename": filename,
            "size_bytes": len(content.encode('utf-8')),
            "file_type": "text/plain"
        }
        
        # Return as single document (can be chunked later)
        doc = Document(
            id=f"doc_{content_hash[:16]}",
            tenant_id="default",  # Will be overridden during ingestion
            title=filename,
            content=content,
            metadata=metadata,
            embedding=None,  # Will be embedded during ingestion
            source_type="local_file",
            content_hash=content_hash
        )
        
        return [doc]
