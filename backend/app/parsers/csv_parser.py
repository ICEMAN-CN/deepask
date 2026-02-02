"""
CSV File Parser
Extracts structured data from CSV files with first row as headers.
"""
from typing import List
from app.parsers.base import FileParser
from app.models.base import Document
from pathlib import Path
import hashlib
import csv


class CSVParser(FileParser):
    """Parses CSV files"""
    
    def parse(self, file_path: str) -> List[Document]:
        path = Path(file_path)
        filename = path.name
        
        rows_data = []
        headers = []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                # Use CSV Sniffer to detect delimiters
                sample = f.read(1024)
                f.seek(0)
                dialect = csv.Sniffer().sniff(sample)
                
                reader = csv.reader(f, dialect=dialect)
                
                # Read first row as headers
                try:
                    headers = next(reader)
                except StopIteration:
                    # Empty CSV
                    content_hash = hashlib.sha256("".encode('utf-8')).hexdigest()
                    
                    doc = Document(
                        id=f"doc_{content_hash[:16]}",
                        tenant_id="default",
                        title=filename,
                        content="",
                        metadata={"filename": filename, "error": "empty_file"},
                        embedding=None,
                        source_type="local_file",
                        content_hash=content_hash
                    )
                    return [doc]
                
                # Read data rows
                for row in reader:
                    # Combine headers and row into a dictionary
                    row_dict = {}
                    for i, header in enumerate(headers):
                        row_dict[header] = row[i] if i < len(row) else ""
                    
                    rows_data.append(row_dict)
                    
        except UnicodeDecodeError:
            # Fallback encoding
            with open(file_path, 'r', encoding='gbk') as f:
                reader = csv.reader(f)
                headers = next(reader)
                for row in reader:
                    rows_data.append(dict(zip(headers, row)))
        
        # Generate content hash
        # Hash based on string representation of data
        content_str = str(rows_data)
        content_hash = hashlib.sha256(content_str.encode('utf-8')).hexdigest()
        
        metadata = {
            "filename": filename,
            "row_count": len(rows_data),
            "headers": headers,
            "file_type": "text/csv",
            "data_preview": rows_data[:5]  # Store first 5 rows
        }
        
        doc = Document(
            id=f"doc_{content_hash[:16]}",
            tenant_id="default",
            title=filename,
            content=content_str,  # Store JSON string as content
            metadata=metadata,
            embedding=None,
            source_type="local_file",
            content_hash=content_hash
        )
        
        return [doc]
