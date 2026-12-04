# SupportFlow AI

**A local-first, provider-agnostic AI customer-support platform built around real business workflows.**

SupportFlow AI combines document-based knowledge retrieval, locally hosted language models and traditional backend services to help customers get accurate support answers and access their own booking and payment information.

The platform is being developed incrementally, starting with a working document question-answering application and evolving into a complete business-aware customer-support system.

The core application is designed to run locally without requiring paid AI APIs or cloud infrastructure.

---

## Project Progress

**Overall progress: 35%**

| Phase | Description | Progress |
|---|---|---:|
| Phase 1 | Foundation and project setup | 100% |
| Phase 2 | Document processing and ingestion | 100% |
| Phase 3 | Local RAG engine | 80% |
| Phase 4 | FastAPI backend and React UI | API 100%, UI 0% |
| Phase 5 | Booking and business backend | 0% |
| Phase 6 | Conversations and tool execution | 0% |
| Phase 7 | Advanced retrieval and provider integrations | 0% |
| Phase 8 | Production engineering | 0% |
| Phase 9 | Evaluation and final delivery | 0% |

Progress percentages represent the current implementation status, not estimated time spent.

---

## Current Implementation

### 1. Document Processing

- Markdown and PDF document support.
- Document validation and file-size limits.
- Content extraction with heading and page information.
- Document quality assessment.
- Text normalization.
- Paragraph-based chunking with configurable overlap.
- Deterministic document fingerprints and chunk identifiers.
- Metadata preservation for source references.

### 2. Embedding Generation

- Provider-independent embedding interface.
- Ollama embedding provider.
- Support for `nomic-embed-text`.
- Batch document embedding.
- Query embedding.
- Embedding dimension and input validation.

### 3. Vector Storage and Retrieval

- Persistent local ChromaDB storage.
- Cosine similarity-based semantic retrieval.
- Document chunk metadata storage.
- Source-aware retrieval.
- Configurable retrieval limits.

### 4. RAG Answer Generation

- Provider-independent generation interface.
- Local Ollama chat model using `qwen3:4b-instruct`.
- Retrieval and context assembly.
- Grounded answer generation.
- Source references in generated responses.
- Fallback response when available information is insufficient.

### 5. FastAPI Backend

Implemented HTTP endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Application health check |
| POST | `/api/v1/documents` | Upload and index Markdown/PDF documents |
| POST | `/api/v1/chat` | Ask questions using the RAG pipeline |

Additional implementation:

- Pydantic request and response schemas.
- Shared application service dependencies.
- Reusable AI providers and vector storage.
- Temporary upload file handling.
- Original filename preservation.
- API input validation and error responses.
- Swagger/OpenAPI documentation.

### 6. Automated Testing

The backend currently has **107 passing tests**.

Coverage includes:

- Document validation and extraction.
- Text normalization and chunking.
- Document identifiers.
- Embedding providers.
- ChromaDB vector storage.
- Document indexing and retrieval.
- Context assembly and answer generation.
- RAG pipeline integration.
- Document upload API.
- Chat API.
- Request validation and fallback behavior.

API tests use mocked services where appropriate, avoiding unnecessary Ollama and ChromaDB calls.

---

## Architecture

The application follows a modular, provider-independent architecture.

```text
                    React Frontend
                          |
                          v
                    FastAPI Backend
                          |
             +------------+------------+
             |                         |
             v                         v
       Document API                Chat API
             |                         |
             v                         v
     Document Ingestion           RAG Pipeline
             |                         |
     +-------+-------+          +------+------+
     |       |       |          |             |
  Extract  Normalize Chunk    Retrieval    Generation
     |       |       |          |             |
     +-------+-------+          v             v
             |                ChromaDB      Ollama
             v
       Document Indexing
             |
       Embedding Provider
             |
           Ollama
```

The architecture separates application logic from infrastructure providers so that additional embedding, generation and vector-storage implementations can be introduced without rewriting the core business logic.

---

## Technology Stack

| Area | Technology |
|---|---|
| Backend | Python, FastAPI |
| Data validation | Pydantic |
| Configuration | Pydantic Settings |
| Package management | uv |
| Document processing | pypdf, custom Markdown processing |
| Embeddings | Ollama, nomic-embed-text |
| Language model | Ollama, qwen3:4b-instruct |
| Vector database | ChromaDB |
| Frontend | React, planned |
| Testing | pytest, pytest-asyncio |
| Database | PostgreSQL, planned |
| Containerization | Docker, planned |

---

## Local Development

### Prerequisites

- Python 3.12+
- uv
- Ollama
- Git

### Clone the repository

```bash
git clone https://github.com/pckrishnadas88/supportflow-ai.git

cd supportflow-ai/backend
```

### Install dependencies

```bash
uv sync --all-groups
```

### Download local models

```bash
ollama pull nomic-embed-text:latest
ollama pull qwen3:4b-instruct
```

Make sure Ollama is running before using the AI endpoints.

### Start the backend

```bash
uv run uvicorn app.main:app --reload
```

### Access the API

- Health check: `http://localhost:8000/health`
- Swagger documentation: `http://localhost:8000/docs`

### Run tests

```bash
uv run pytest -v
```

---

## Local Data Storage

ChromaDB uses persistent local storage.

```text
backend/
└── data/
    ├── chroma/
    └── uploads/
```

- `data/chroma/` stores vector database data.
- `data/uploads/` is used for temporary uploaded documents.

These are runtime-generated files and should not be committed to Git.

Original uploaded documents are not currently maintained as a permanent document library.

---

## Development Roadmap

### Phase 4 — Minimal React Interface

- React and Vite application.
- Document upload interface.
- Customer chat interface.
- Display grounded answers.
- Expandable source citations.
- Loading and error states.

**Goal:** A working browser-based document question-answering application.

### Phase 5 — Business Backend

- PostgreSQL integration.
- Booking management.
- Customer records.
- Payment information.
- Business service layer.
- Customer-specific data access.

**Goal:** Allow the assistant to answer questions about actual customer bookings and payments.

### Phase 6 — Conversations and Tool Execution

- Conversation history.
- Multi-turn conversations.
- Context-aware follow-up questions.
- Tool/function calling.
- Booking lookup.
- Booking cancellation workflows.
- Payment status lookup.
- Human handoff.

**Goal:** Move beyond document question-answering into business-aware customer support.

### Phase 7 — Advanced AI Capabilities

- Retrieval quality improvements.
- Relevance thresholds.
- Improved no-answer handling.
- Advanced RAG strategies.
- LangChain integration.
- LangGraph for stateful workflows and orchestration.
- Additional embedding and generation provider adapters.
- Optional Azure OpenAI and AWS Bedrock integrations.

**Goal:** Build a flexible AI orchestration layer while preserving local-first operation.

### Phase 8 — Production Engineering

- Authentication and authorization.
- Customer data isolation.
- Background processing.
- Improved error handling and retries.
- Logging and observability.
- Performance optimization.
- Docker-based deployment.
- Security improvements.

**Goal:** Make the platform reliable for realistic business workloads.

### Phase 9 — Evaluation and Final Delivery

- RAG evaluation.
- Answer quality measurement.
- Retrieval evaluation.
- Automated regression tests.
- End-to-end workflow testing.
- Technical documentation.
- Product demonstration.

**Goal:** Deliver a complete, demonstrable customer-support platform.

---

## Design Principles

- **Local-first:** Core functionality should work without paid external AI services.
- **Provider-independent:** AI providers should be replaceable through defined interfaces.
- **Modular architecture:** Document processing, retrieval, generation and business logic remain separate.
- **Grounded responses:** Answers should be based on retrieved information rather than unsupported assumptions.
- **Source transparency:** Responses should expose the documents and sections used to generate answers.
- **Business-aware:** The long-term assistant should combine knowledge retrieval with controlled access to business operations.
- **Incremental development:** Each milestone should deliver working functionality without compromising existing features.

---

## Repository

GitHub: https://github.com/pckrishnadas88/supportflow-ai

**Current milestone:** Document ingestion, local embedding generation, persistent vector storage, semantic retrieval, grounded answer generation and FastAPI upload/chat endpoints are implemented and tested. The next milestone is the React-based user interface.