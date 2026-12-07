# SupportFlow AI

**An AI-powered, provider-independent customer-support platform built around real business workflows.**

SupportFlow AI combines document-based knowledge retrieval, configurable language model providers and traditional backend services to help customers get accurate support answers and access business information.

The platform is being developed incrementally: starting with document-based question answering, then expanding into business-aware support workflows involving customer bookings, payments and conversations.

## Project Goals

- Provide accurate support answers grounded in business documents.
- Retrieve relevant information using semantic search.
- Keep AI provider integrations independent of business logic.
- Combine document-based knowledge with structured business data.
- Build secure backend workflows for customer-specific operations.
- Support future integrations with external AI providers and business systems.

## Current Features

### Backend

- FastAPI application with versioned API routes.
- Configuration management using Pydantic Settings.
- Asynchronous AI provider interfaces.
- Ollama-based embedding and generation implementations.
- Markdown document ingestion.
- PDF document ingestion with page-level provenance.
- Document normalization and validation.
- Heading-aware document processing.
- Paragraph-based chunking with overlap.
- Deterministic document and chunk identifiers.
- Document quality analysis.
- Persistent ChromaDB vector storage.
- PostgreSQL document metadata persistence.
- Document listing, deletion and re-indexing APIs.
- Semantic document retrieval.
- Context assembly for answer generation.
- RAG-based question answering.
- Retrieved source references in API responses.
- User registration and login.
- Argon2 password hashing.
- JWT-based access authentication.
- Workspace membership and role management.
- Workspace-scoped document and chat API authorization.
- Workspace-level vector search isolation.
- Pytest-based automated test suite.

### Frontend

- React application built with Vite.
- Support Assistant page with chat interface.
- Dedicated Knowledge Base page.
- PDF and Markdown document uploads.
- Persistent document listing.
- Document indexing status and metadata.
- Document re-indexing and deletion actions.
- AI-generated answers with retrieved source references.
- Source filenames, headings and page references displayed in conversations.

Frontend authentication and workspace integration are currently being implemented.

### AI and Retrieval

- Provider-independent embedding interface.
- Provider-independent generation interface.
- Ollama integration for development.
- ChromaDB vector search using cosine similarity.
- Document-based retrieval-augmented generation.
- Answers grounded in retrieved document context.
- Fallback response when sufficient information is unavailable.

## Authentication and Workspace Isolation

SupportFlow AI uses JWT-based authentication and workspace membership to protect application data.

### Authentication

- User registration creates a user account and an initial workspace.
- Passwords are hashed using Argon2.
- Login returns a signed JWT access token.
- Protected APIs validate the bearer token.
- Access tokens currently have a configurable expiration time.

### Workspace Access

Users can belong to multiple workspaces.

Supported membership roles:

| Role | Purpose |
|---|---|
| owner | Workspace ownership |
| admin | Workspace administration |
| member | Regular workspace membership |

Protected document and chat endpoints require:

- A valid JWT in the `Authorization` header.
- An accessible workspace ID in the `X-Workspace-ID` header.

The backend verifies workspace membership before allowing access.

Document persistence, indexing and retrieval are scoped to the authenticated workspace. ChromaDB searches and deletions apply workspace filters to prevent cross-workspace document access.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | PostgreSQL |
| Vector Store | ChromaDB |
| Embeddings | Ollama, nomic-embed-text |
| Language Model | Ollama, qwen3:4b-instruct |
| Authentication | JWT, PyJWT |
| Password Hashing | Argon2, pwdlib |
| Validation | Pydantic |
| Testing | Pytest |
| Dependency Management | uv |
| Containerization | Docker Compose |

PostgreSQL infrastructure is configured for the upcoming business-data implementation. Customer, booking and payment workflows are not yet implemented.

## Architecture

```text
                    React Frontend
                          |
                   Authentication
                          |
                    FastAPI Backend
                          |
                 JWT Authentication
                          |
                Workspace Authorization
                          |
             +------------+------------+
             |                         |
        Knowledge Base               Chat API
             |                         |
       Document API                 RAG Pipeline
             |                         |
       Ingestion Service            Embeddings
             |                         |
       Document Loaders             ChromaDB
             |                         |
       Normalization                Retrieval
             |                         |
       Chunking                     Context Assembly
             |                         |
       PostgreSQL                   LLM Generation
       (metadata)                        |
             |                      Support Answer
       Document Storage                  |
       (original files)             Retrieved Sources
```

The AI provider interfaces are designed to separate model integrations from application logic. Ollama is currently used for development, while additional providers can be integrated later.

## API Endpoints

API routes are versioned under `/api/v1`.

### Health Check

```http
GET /health
```

### Authentication

Registration:

```http
POST /api/v1/auth/register
Content-Type: application/json
```

Example request:

```json
{
  "email": "user@example.com",
  "password": "your-password",
  "workspace_name": "Acme Support"
}
```

Login:

```http
POST /api/v1/auth/login
Content-Type: application/json
```

Example request:

```json
{
  "email": "user@example.com",
  "password": "your-password"
}
```

Both successful operations return an access token, user information and accessible workspace memberships.

### Protected API Headers

Document and chat endpoints require:

```http
Authorization: Bearer <access-token>
X-Workspace-ID: <workspace-uuid>
```

The workspace ID must belong to the authenticated user.

### Upload a Document

```http
POST /api/v1/documents
Content-Type: multipart/form-data
```

Supported formats:

- PDF
- Markdown (`.md`)
- Markdown (`.markdown`)

Maximum upload size: 20 MB.

### List Documents

```http
GET /api/v1/documents
```

Returns documents belonging to the selected workspace, including indexing status and metadata.

### Delete a Document

```http
DELETE /api/v1/documents/{document_id}
```

Removes the document from vector storage, permanent file storage and PostgreSQL metadata.

### Re-index a Document

```http
POST /api/v1/documents/{document_id}/reindex
```

Re-processes the original stored document and updates its vector index.

### Ask a Question

```http
POST /api/v1/chat
Content-Type: application/json
```

Example request:

```json
{
  "question": "How many days do customers have to request a refund?"
}
```

Example response:

```json
{
  "answer": "Customers have 14 days to request a refund after their booking date.",
  "sources": [
    {
      "source_name": "refund-policy.md",
      "chunk_index": 0,
      "page_number": null,
      "heading": "Refund Policy"
    }
  ]
}
```

The API retains chunk-level metadata for traceability and debugging. The customer-facing interface displays meaningful source references rather than internal chunk identifiers.

## Project Setup

### Prerequisites

- Python 3.12+
- uv
- Node.js and npm
- Ollama
- Docker and Docker Compose

### 1. Install Ollama

Ollama is used as the current development provider for text embeddings and language model generation.

**macOS**

Download and install Ollama:

https://ollama.com/download

Alternatively, if you use Homebrew:

```bash
brew install ollama
```

**Linux**

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

**Windows**

Download the installer:

https://ollama.com/download

### 2. Download the Required Models

Pull the embedding model:

```bash
ollama pull nomic-embed-text
```

Pull the language model:

```bash
ollama pull qwen3:4b-instruct
```

Verify that both models are available:

```bash
ollama list
```

### 3. Start Ollama

On macOS and Windows, launch the Ollama application.

On Linux, the installation normally configures Ollama as a service. If it is not running, start it using:

```bash
ollama serve
```

Verify that the API is responding:

```bash
curl http://localhost:11434/api/tags
```

The Ollama API is normally available at:

```text
http://localhost:11434
```

### 4. Backend Setup

From the project root, enter the backend directory:

```bash
cd backend
```

Install Python dependencies:

```bash
uv sync
```

Configure the required environment variables using the project's environment configuration.

Authentication requires a JWT secret key. Generate a secure secret:

```bash
openssl rand -hex 32
```

Set the generated value in the backend environment configuration. Do not commit `.env` files or expose authentication secrets.

Start PostgreSQL using Docker Compose:

```bash
docker compose up -d
```

Verify that the database container is running:

```bash
docker compose ps
```

Apply database migrations:

```bash
uv run alembic upgrade head
```

Start the FastAPI backend:

```bash
uv run uvicorn app.main:app --reload
```

Backend API:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

To stop PostgreSQL when finished, run from the backend directory:

```bash
docker compose down
```

### 5. Frontend Setup

From the project root:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Frontend development server:

```text
http://localhost:5173
```

### 6. Running Tests

From the backend directory:

```bash
uv run pytest
```

## Current Development Status

| Milestone | Status |
|---|---|
| Project foundation | Complete |
| Document processing and ingestion | Complete |
| Embedding and vector storage | Complete |
| Core RAG pipeline | Implemented |
| FastAPI document and chat APIs | Implemented |
| Persistent document management | Implemented |
| React Support Assistant | Implemented |
| React Knowledge Base | Implemented |
| User authentication backend | Implemented |
| Workspace membership and authorization | Implemented |
| Workspace-scoped document and retrieval operations | Implemented |
| Frontend authentication integration | In progress |
| Conversation persistence | Planned |
| Business data models and services | Planned |
| Customer booking and payment workflows | Planned |
| AI tool calling | Planned |
| Advanced retrieval and evaluation | Planned |
| Production hardening | Planned |

**Overall project progress: approximately 70%.**

Progress represents the current implementation roadmap, not production readiness.

## Roadmap

### Phase 1 – Foundation

- Backend project structure.
- Configuration and dependency management.
- Initial API and development infrastructure.

### Phase 2 – Document Processing

- PDF and Markdown loaders.
- Content normalization.
- Chunking and metadata.
- Document ingestion and indexing.

### Phase 3 – RAG Engine

- Embedding provider abstraction.
- Vector storage.
- Semantic retrieval.
- Context assembly.
- Grounded answer generation.

### Phase 4 – Application Interface

- React dashboard.
- Document upload and management.
- AI-powered support chat.
- Retrieved source references.

### Phase 5 – Authentication and Multi-Workspace Support

- User registration and login.
- Password hashing and JWT authentication.
- Workspace membership and roles.
- Workspace-scoped API authorization.
- Frontend authentication and workspace integration.

### Phase 6 – Business Backend

- Customer data models.
- Booking data models.
- Payment data models.
- Business service layer.
- Synthetic business dataset.

### Phase 7 – Conversations and AI Tools

- Conversation persistence.
- Multi-turn conversation support.
- Customer-specific context.
- Controlled backend tool calling.
- Booking and payment information retrieval.

### Phase 8 – Advanced AI Capabilities

- Retrieval improvements.
- Better context management.
- Additional provider integrations.
- AI response evaluation.

### Phase 9 – Production Engineering

- API reliability and error handling.
- Observability and performance improvements.
- Security hardening.
- End-to-end authorization testing.

### Phase 10 – Evaluation and Delivery

- End-to-end testing.
- Documentation.
- Demonstration workflows.
- Product demonstration.

## Design Principles

- **Provider independence:** AI integrations should not dictate application architecture.
- **Backend-controlled business logic:** AI models must not directly access unrestricted business databases.
- **Grounded responses:** Document-based answers should use retrieved knowledge.
- **Security:** Customer-specific business information must be protected through backend authorization.
- **Incremental development:** Each milestone should produce working, testable functionality.
- **Maintainability:** Prefer clear interfaces and reusable business services over unnecessary abstraction.

## Current Limitations

- The current chat API processes individual questions without persistent conversation history.
- Business-aware booking and payment workflows are not implemented yet.
- Frontend authentication integration is still being completed and verified.
- Conversation history and multi-turn context are not persisted.
- Retrieval relevance thresholds and advanced evaluation are still planned.
- Ollama is the current development model provider; additional provider integrations are future work.
- Production deployment, refresh tokens and broader security hardening are not yet implemented.

## License

To be decided.