# DeepAsk Data Ingestion Guide

## Overview
DeepAsk supports multiple data sources for RAG ingestion. This guide covers file uploads, database imports, and API integrations.

## Supported File Types

| Type | Parser | Features |
| :--- | :--- | :--- |
| TXT | `TXTParser` | UTF-8/GBK fallback encoding |
| PDF | `PDFParser` | Page extraction, metadata extraction |
| DOCX | `DOCXParser` | Paragraph extraction, table extraction |
| CSV | `CSVParser` | Delimiter detection, header handling |

## Ingestion Process

### 1. Upload File
**Endpoint:** `POST /api/v1/ingest/file`

**Request Body:**
```json
{
  "file": <binary>,
  "tenant_id": "your_tenant_id",
  "source_type": "book" | "game" | "legal" | "inventory"
}
```

**Process:**
1.  Parser extracts text and metadata.
2.  SHA256 hash is calculated for deduplication.
3.  Content is chunked (default: 500 chars).
4.  Chunks are embedded (Phase 3).
5.  Documents are stored in PostgreSQL + pgvector.

### 2. Deduplication

**Strategy:**
- Documents are checked by `content_hash` before ingestion.
- If hash exists in database:
  - `force_update=false`: Returns "Already exists" error.
  - `force_update=true`: Deletes old document, inserts new one.

**Benefits:**
- Prevents duplicate embeddings (saves cost).
- Supports document updates without re-processing.

### 3. Chunking Strategy

**Default: Fixed-Size**
- **Chunk Size**: 500 characters (configurable).
- **Overlap**: 50 characters.
- **Result:** Better performance for RAG retrieval.

**Future: Semantic Chunking**
- Use NLP (e.g., spaCy) to split by sentences/paragraphs.
- Better for legal and technical documents.

## Cache Layers

### L1: Query Cache
- **Store:** Redis.
- **Key:** `query:{tenant_id}:{query_hash}`.
- **TTL:** 3600 seconds (1 hour).
- **Purpose:** Accelerate repeated queries.

### L2: Embedding Cache
- **Store:** Redis.
- **Key:** `embedding:{content_hash}`.
- **TTL:** 2592000 seconds (30 days).
- **Purpose:** Avoid re-embedding unchanged documents.

## Batch Processing

**Optimization:**
- Embeddings are generated in batches of 32.
- Reduces API calls.
- Faster than one-by-one processing.

## Troubleshooting

### Parser Errors
- **PDF**: Ensure `pypdf2` is installed (`pip install pypdf2`).
- **DOCX**: Ensure `python-docx` is installed (`pip install python-docx`).

### Redis Connection
- **Error:** "Connection refused"
- **Fix:** Ensure Redis is running (`redis-server` or `docker-compose up redis`).

### Database Connection
- **Error:** "relation documents does not exist"
- **Fix:** Run `database/init.sql` to create tables.
