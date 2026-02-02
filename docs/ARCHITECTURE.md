# DeepAsk System Architecture

## Overview
DeepAsk is an enterprise-grade, multi-tenant RAG (Retrieval-Augmented Generation) platform designed for general-purpose knowledge management.

### Core Philosophy
- **Modularity**: Every component is a pluggable module (Adapters, Models, Strategies).
- **Multi-Tenancy**: Full data isolation at the database level (`tenant_id`).
- **Switchability**: All LLMs and Embedding models are configurable via environment variables or runtime settings.
- **Scalability**: Built for SaaS delivery (Redis cache, Celery queues, Database sharding).

## System Layers

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend Layer                        │
│                  React 18 + Vite + Ant Design                │
│                   (Dashboard/Chat/Config)                │
└─────────────────────────┬───────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                     Backend API Layer                        │
│                  FastAPI + Uvicorn                        │
│                 (REST + WebSocket)                        │
└─────────────────────────┬───────────────────────────────────┘
                      │
         ┌──────────────┴──────────────┐
         │                             │
         ▼                             ▼
┌────────────────────┐         ┌─────────────────────┐
│   Document Store   │         │   Cache & Queue     │
│  PostgreSQL       │         │   Redis + Celery    │
│   + pgvector      │         └─────────────────────┘
└────────────────────┘
         │                             │
         └──────────────┬──────────────┘
                        │
                        ▼
         ┌─────────────────────────────────┐
         │       RAG Core Service       │
         │  - Retrieval (Vector/Keyword)  │
         │  - Hybrid Search (Rerank)       │
         │  - Generation (LLM)            │
         │  - Memory (Session/Summary)      │
         └──────────────┬──────────────┘
                        │
         ┌──────────────┴──────────────┐
         │                             │
         ▼                             ▼
┌────────────────────┐         ┌─────────────────────┐
│  Embedding Model  │         │    Chat LLM Model   │
│    (OpenAI/Local)  │         │   (OpenAI/Local)   │
└────────────────────┘         └─────────────────────┘
```

## Data Models

### 1. Tenant (SaaS Core)
*   Isolates configuration (API keys, branding, prompts) per organization.
*   Supports custom logos and prompt templates per business type.

### 2. Document (Universal Storage)
*   Generic structure for Books, Games, Legal docs, Inventory items.
*   Supports dynamic `metadata` (JSON) for flexible business schemas.
*   `content_hash` ensures data deduplication.

### 3. ChatSession (Conversational Context)
*   Stores multi-round history.
*   Includes `summary` for context compression (saves tokens).
*   Isolated by `tenant_id`.

## Key Components (Phase 2 & 3)

### Data Ingestion Pipeline
1.  **File Adapter** (Local/Crawler/API).
2.  **Parser** (PDF/DOCX/TXT).
3.  **Chunker** (Semantic splitting).
4.  **Cache Layer** (Redis) - Check `content_hash` before re-embedding.
5.  **Embedding Service** (Batch processing).
6.  **Vector Store** (pgvector insertion).

### RAG Query Pipeline
1.  **Query Embedding**: Convert user query to vector.
2.  **Hybrid Search**:
    *   Vector Search (Cosine Similarity).
    *   Keyword Search (Postgres `tsquery`).
    *   Combine & Rerank (LLM-based rescoring).
3.  **Prompt Builder**:
    *   Inject context (Top-K chunks).
    *   Inject tenant-specific templates.
    *   Apply Few-Shot Examples (configured per business type).
4.  **Generation**: Call LLM with streaming support.
5.  **Citation**: Return source document IDs for trust.

### Session Management
1.  **Session Store**: Store history in Redis.
2.  **Summarization**: After every 3 turns, call LLM to generate a summary.
3.  **Context Injection**: Next query includes summary instead of full history (saves ~70% tokens).

## Technology Decisions

| Component | Choice | Reasoning |
| :--- | :--- | :--- |
| Web Framework | **FastAPI** | Performance, Async, Pydantic validation, Auto-Swagger. |
| UI Library | **Ant Design 5** | Enterprise-grade components, accessible, design system consistency. |
| State Management | **Zustand 4.4** | Lightweight, no boilerplate, React 18 ready. |
| Database | **PostgreSQL** | JSONB support, reliability, mature ecosystem. |
| Vector DB | **pgvector** | Single DB reduces latency, lower opex. |
| Cache | **Redis 7.2** | Rich data structures, Streams, simple pub/sub. |
| Task Queue | **Celery 5.4** | Battle-hardened, admin UI (Flower), scalable. |
| LLM Framework | **LangChain 0.1** | Abstractions for Prompts/Chains/Agents. |
| Docs Parser | **Unstructured** | High accuracy on tables, images, formulas. |
| Build Tool | **Vite 5.1** | Extremely fast HMR, ecosystem standard. |

## Scalability Strategy

### Horizontal Scaling
*   **API Layer**: Deploy behind Nginx/Gunicorn.
*   **Worker Layer**: Scale Celery workers independently of API.
*   **Database**: Connection pooling (PgBouncer).

### Vertical Scaling
*   **LLM**: Switch to larger models (`qwen2.5:14b`) for complex tasks.
*   **GPU**: For high-volume embedding, switch to hosted models (OpenAI).

## Security Considerations
*   **Tenant Isolation**: Row-level security (RLS) in PostgreSQL.
*   **API Key Encryption**: Encrypt keys at rest (AES-256).
*   **Rate Limiting**: Per-tenant limits enforced in FastAPI middleware.
*   **PII Redaction**: Parser must redact sensitive info (SSN, Credit Cards).
