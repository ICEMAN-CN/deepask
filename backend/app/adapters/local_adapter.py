"""
Local File Adapter
Handles files uploaded via the API (drag-and-drop)
"""
from typing import List
from app.adapters.base import DataSourceAdapter
from app.parsers.txt_parser import TXTParser
from app.parsers.pdf_parser import PDFParser
from app.parsers.docx_parser import DOCXParser
from app.parsers.csv_parser import CSVParser
from app.models.base import Document
from pathlib import Path


class LocalAdapter(DataSourceAdapter):
    """Adapter for local file uploads"""
    
    def __init__(self, db_session):
        super().__init__(db_session)
        self.parsers = {
            "text/plain": TXTParser(),
            "application/pdf": PDFParser(),
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document": DOCXParser(),
            "text/csv": CSVParser()
        }
    
    async def fetch(self) -> List[Document]:
        """
        This adapter doesn't actively fetch.
        It receives files via the Ingestion Service.
        
        Returns:
            Empty list (files are passed separately)
        """
        return []
    
    async def process_file(self, file_path: str, file_type: str, tenant_id: str) -> Document:
        """
        Process a single file using the appropriate parser
        
        Args:
            file_path: Path to the uploaded file
            file_type: MIME type (e.g., 'application/pdf')
            tenant_id: Tenant ID for isolation
        
        Returns:
            Parsed Document object
        """
        parser = self.parsers.get(file_type)
        
        if not parser:
            # Default to TXT parser for unknown types
            parser = TXTParser()
        
        try:
            documents = parser.parse(file_path)
            
            if documents:
                doc = documents[0]
                doc.tenant_id = tenant_id
                doc.source_type = "local_file"
                
                return doc
            else:
                raise ValueError(f"Parser returned empty document for {file_path}")
                
        except Exception as e:
            raise RuntimeError(f"Failed to parse file {file_path}: {str(e)}")
    
    def get_status(self) -> dict:
        """
        Get status of local adapter
        
        Returns:
            Status information
        """
        return {
            "source": "local",
            "status": "ready",
            "supported_formats": list(self.parsers.keys())
        }
