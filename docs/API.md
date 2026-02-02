# DeepAsk API Documentation

## Base URL
```
http://localhost:8001/api/v1
```

## Authentication
Currently, basic tenant isolation is used via URL parameters or headers.
Future: JWT or API Key authentication.

## Endpoints

### Health
`GET /health`
Returns service status and version.

### Management
`GET /api/v1/tenants`
List all configured tenants (organizations).

### Data Ingestion
`POST /api/v1/ingest/file`
Upload and ingest a document.

**Request:**
```json
{
  "file": <binary>,
  "tenant_id": "string",
  "source_type": "book" | "game" | "legal" | "inventory",
  "metadata": {
    "custom_field": "value"
  }
}
```

**Response:**
```json
{
  "status": "processing",
  "job_id": "uuid"
}
```

### Chat (Core RAG)
`POST /api/v1/chat`
Submit a query and get AI-generated response with citations.

**Request:**
```json
{
  "query": "What are the penalties for late delivery?",
  "tenant_id": "string",
  "session_id": "string | null",
  "stream": true
}
```

**Response (Streaming):**
```
data: { "chunk": "...", "citations": ["doc_id_1", "doc_id_2"] }
done: true
```

**Response (Non-Streaming):**
```json
{
  "answer": "The penalty is...",
  "citations": ["doc_id_1"]
}
```

## Error Handling

All endpoints return standard error format:
```json
{
  "detail": "Error description"
}
```
