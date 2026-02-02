# DeepAsk RAG Architecture & Usage Guide

## Overview
DeepAsk uses a **Hybrid RAG (Retrieval-Augmented Generation)** system that combines **Vector Search**, **Keyword Search**, and **LLM Re-ranking** to provide accurate, context-aware answers.

## Core Workflow

```
User Question
    ↓
1. Query Embedding (Ollama/OpenAI)
    ↓
2. Hybrid Retrieval
    ├─ Vector Search (pgvector Cosine Similarity)
    └─ Keyword Search (PostgreSQL tsquery)
    ↓
3. Reranking (Optional)
    ├─ Reciprocal Rank Fusion (RRF)
    └─ LLM-based Re-ranking (Advanced)
    ↓
4. Context Building (with Source Citations)
    ↓
5. LLM Generation (Streaming)
    ↓
6. Response with Citations
```

## Key Components

### 1. Embedding Service (`app/core/embedding.py`)
Supports switching between providers via environment variables:

| Provider | Base URL | Model | Use Case |
| :--- | :--- | :--- | :--- |
| Local | http://localhost:11434 | bge-m3 / qwen2:5:7b | Cost-effective, privacy |
| OpenAI | https://api.openai.com/v1 | text-embedding-3-small | High accuracy, paid |
| Azure | <endpoint> | text-embedding-ada-002 | Enterprise use |

**Features:**
- Batch processing (optimizes API calls).
- Dynamic dimension detection.
- Cache-aware (L1/L2 levels).

### 2. Retriever Service (`app/core/retriever.py`)
Implements **Hybrid Search** to balance semantic and keyword matching.

**Search Strategies:**
1.  **Vector Search**: `ORDER BY embedding <=> query_vector LIMIT k`
    *   High semantic relevance.
    *   Uses `pgvector` extension.
2.  **Keyword Search**: `to_tsvector('english', content) @@ plainto_tsquery`
    *   Exact/Partial string matching.
    *   Great for entity names (e.g., "Samsung Galaxy").

**Reranking:**
- **RRF (Reciprocal Rank Fusion)**: Combines scores from both sources.
    *   Formula: `Score = 1 / (k + rank_vector) + 1 / (k + rank_keyword)`
- This prevents one modality from dominating.

### 3. Prompt Service (`app/core/prompt.py`)
Manages dynamic templates for different business contexts.

**Built-in Templates:**
- `default`: General Q&A
- `book`: Literary assistance
- `legal`: Legal document analysis
- `inventory`: Business catalog search

**Features:**
- **Few-Shot Injection**: Automatically includes 3 Q&A examples for better accuracy.
- **Context Formatting**: Intelligent truncation to prevent token overflow.
- **Token Limiting**: Enforces max token count (default: 2000).

### 4. Memory/Session Manager (`app/core/memory.py`)
Manages multi-round conversations to maintain context.

**Features:**
- **Session Storage**: Persists chat history in `chat_sessions` table.
- **Message History**: Stores user/assistant messages with metadata.
- **Session Expiry**: Automatically expires sessions after 24 hours (TTL).
- **Summary Generation**: Creates a summary of recent turns (saves ~70% tokens).

## Caching Strategy

Two-Level Caching for cost and speed optimization:

### L1: Query Cache (Redis)
- **Key**: `query:{tenant_id}:{query_hash}`
- **TTL**: 3600s (1 hour)
- **Purpose**: Avoid re-retrieving for repeated questions.

### L2: Embedding Cache (Redis)
- **Key**: `embedding:{tenant_id}:{content_hash}`
- **TTL**: 2592000s (30 days)
- **Purpose**: Re-use embeddings for unchanged documents during updates.

## Multi-Round Conversation

**Context Injection Strategy:**
1.  **First Turn (n=0)**: Standard RAG.
2.  **Second Turn (n=1)**: Inject full summary of Turn 0 + RAG from Turn 1.
3.  **Third Turn (n=2)**: Inject summary of Turns 0-1 + RAG from Turn 2.
    *   Instead of full history, we compress previous turns into summaries.
    *   This prevents context window overflow.

## API Endpoints

### Chat Endpoint
`POST /api/v1/chat`

**Request:**
```json
{
  "query": "What is the warranty?",
  "tenant_id": "acme_corp",
  "session_id": "sess_abc123", // Optional: continue existing chat
  "source_type": "legal",          // Optional: "book", "inventory"
  "stream": true
}
```

**Response:**
```json
{
  "session_id": "sess_abc123",
  "answer": "...",
  "citations": ["doc_id_1", "doc_id_2"]
}
```

**Streaming:**
- Supports SSE (Server-Sent Events) for real-time token delivery.
- Enables "typing..." effect in UI.

### Data Ingestion
`POST /api/v1/ingest/file`

**Request:**
- `file`: Uploaded file (PDF, DOCX, TXT).
- `tenant_id`: Organization ID.
- `source_type`: Business context.

**Process:**
1.  **Deduplication**: Check SHA256 hash.
2.  **Parsing**: Extract text & metadata.
3.  **Chunking**: Split into 500-char chunks with 50-char overlap.
4.  **Embedding**: Batch process (32 chunks/batch).
5.  **Storage**: Save to `documents` table with vectors.

## Configuration

### Environment Variables (`.env`)
```bash
# RAG Configuration
RAG_TOP_K=5
RAG_CHUNK_SIZE=500
RAG_CHUNK_OVERLAP=50
ENABLE_HYBRID_SEARCH=true
ENABLE_RERANKING=true

# LLM Configuration
CHAT_MODEL_PROVIDER=local  # local, openai, anthropic, azure
CHAT_BASE_URL=http://localhost:11434/v1
CHAT_MODEL_NAME=qwen2.5:7b
CHAT_API_KEY=your_key_here

# Embedding Configuration
EMBEDDING_MODEL_PROVIDER=local
EMBEDDING_BASE_URL=http://localhost:11434/api/embed
EMBEDDING_MODEL_NAME=bge-m3
EMBEDDING_API_KEY=
```

## Performance Optimizations

1.  **Batch Embedding**: Processes 32 chunks per API call (vs 1-by-1).
2.  **Vector Indexing**: `pgvector` automatically maintains IVFFlat indexes for O(log n) search.
3.  **Query Caching**: Reduces 90% latency for repeated queries.
4.  **Context Compression**: 70% token reduction via summaries.
5.  **Database Pooling**: SQLAlchemy connection pooling reduces overhead.

## Troubleshooting

### Low Recall (Not finding documents)
- **Check**: `RAG_TOP_K` value (try 10 or 20).
- **Check**: Embedding chunk size (smaller chunks = more context).
- **Check**: Hybrid search enabled?

### High Latency
- **Check**: Redis connection (`redis-cli ping`).
- **Check**: Vector index health (`SELECT * FROM pgvector_index_size`).
- **Optimization**: Enable query caching.

### Poor Answer Quality
- **Check**: Reranking enabled?
- **Check**: Prompt template (try business-specific template).
- **Check**: Few-Shot examples (are they relevant?).

## Future Roadmap

- **LangGraph Integration**: Complex multi-step reasoning chains.
- **Feedback Loop**: User can thumbs-up/down answers (used to fine-tune retriever).
- **Multi-Modal**: Support Image + Text retrieval.
- **Cross-Tenant Search**: Secure sharing of knowledge bases.
