"""
Base Parser Interface
"""
from typing import List
from app.models.base import Document

class FileParser(ABC):
    """Abstract Base Class for File Parsers"""
    
    @abstractmethod
    def parse(self, file_path: str) -> List[Document]:
        """
        Parse a file and return a list of Documents.
        
        Args:
            file_path: Path to the file
            
        Returns:
            List of Document objects
        """
        pass
