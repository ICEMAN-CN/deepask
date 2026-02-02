"""
Base Adapter Class for Data Sources
"""
from typing import List
from app.parsers.base import FileParser
from app.models.base import Document


class DataSourceAdapter(ABC):
    """Abstract Base Class for Data Sources"""
    
    def __init__(self, db_session):
        self.db = db_session
    
    @abstractmethod
    async def fetch(self) -> List[Document]:
        """
        Fetch data from external source (API, Crawler, Database)
        
        Returns:
            List of Document objects
        """
        pass
    
    @abstractmethod
    async def get_status(self) -> dict:
        """
        Get status of the data source (connection health, last update time)
        
        Returns:
            Dictionary with status info
        """
        pass
