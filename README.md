# SupportFlow AI

**A local-first, provider-agnostic AI customer-support platform built
around real business workflows.**

SupportFlow AI combines document-based knowledge retrieval, locally
hosted language models and traditional backend services to help
customers get accurate support answers and access their own booking and
payment information.

The product is being built incrementally: first as a working document
question-answering application, then as a business-aware support
assistant, and ultimately as a complete customer-support platform with
customer, agent and administrator workflows.

The core product is designed to run locally without paid API or cloud
dependencies. Its AI integration layer is designed to support additional
providers such as Azure OpenAI and AWS Bedrock through isolated
adapters. Those cloud adapters are future work, not currently
implemented.

------------------------------------------------------------------------

## Project status

**Overall project completion: approximately 24%**\
**Current phase: Phase 3 -- Local RAG engine (approximately 40%)**

Progress figures are estimates. A feature is considered complete only
when it has been implemented and the relevant verification has been
performed. Planned architecture is not presented as implemented
functionality.

  ------------------------------------------------------------------------
  Phase            Description                   Progress Status
  ---------------- ---------------- --------------------- ----------------
  1                Project                           100% Complete
                   foundation                             

  2                Document                          100% Complete for
                   processing and                         initial RAG
                   ingestion                              workflow

  3                Local RAG engine                   40% In progress

  4                First usable                        0% Planned
                   application:                           
                   APIs and minimal                       
                   React UI                               

  5                Business backend                    0% Planned
                   and                                    
                   transactional                          
                   data                                   

  6                Conversational                      0% Planned
                   support and tool                       
                   calling                                

  7                Advanced                            0% Planned
                   retrieval,                             
                   agents and                             
                   provider                               
                   integrations                           

  8                Production                          0% Planned;
                   engineering and                        hardening will
                   full product                           be incremental
                   workflows                              

  9                Evaluation,                         0% Planned
                   documentation                          
                   and final                              
                   delivery                               
  ------------------------------------------------------------------------

The immediate objective is a usable document Q&A application with
document ingestion, grounded answers and source citations. Document
processing is implemented and tested. The current work connects
processed chunks to local embeddings and persistent vector storage.
Query retrieval, local chat generation, grounded answers, citations and
the first API/UI workflow remain to be completed.

------------------------------------------------------------------------

# 1. Product overview

SupportFlow AI simulates the customer-support system of a booking-based
business.

### Customers

-   Ask questions about company policies and procedures.
-   Receive answers grounded in company documents, with source
    references.
-   Check their own booking, payment and refund information.
-   Continue multi-turn conversations.
-   Request human assistance when needed.

### Support agents

-   View customer conversations and conversation history.
-   Inspect AI-generated summaries and source references.
-   Take over escalated conversations.
-   Reply to customers and resolve support requests.

### Administrators

-   Upload and manage knowledge-base documents.
-   Inspect document ingestion status.
-   Review conversations and AI responses.
-   Investigate unresolved questions.
-   Monitor system activity and product analytics.

The application will use synthetic customer, booking and transaction
data. It will not require access to a real company's customer database.

## 1.1 Knowledge-base data versus business data

**Knowledge-base information** includes cancellation policies, refund
policies, terms and conditions, FAQs and support procedures. Documents
are extracted, normalized, quality-checked, chunked and prepared for
embedding and retrieval through the RAG pipeline.

**Transactional business information** includes customer profiles,
bookings, payment status and refund status. This information will be
retrieved through controlled backend APIs and database queries, not by
searching a vector database for a customer's current transaction state.

The LLM will not receive unrestricted database access or execute
arbitrary SQL. The backend will validate tool arguments and enforce
authentication, customer ownership and authorization before returning
business information.

------------------------------------------------------------------------

# 2. Product development approach

SupportFlow AI is developed using **incremental vertical slices**. Each
slice should produce a usable part of the product across the necessary
backend, AI and interface layers.

The first usable product slice is document Q&A:

1.  Upload a Markdown or PDF knowledge document.
2.  Extract, validate and process its contents.
3.  Generate embeddings for document chunks.
4.  Store document chunks and embeddings locally.
5.  Ask questions about the uploaded documents.
6.  Receive answers generated by a local LLM using retrieved context.
7.  Inspect the source document and page or section references used for
    the answer.

The document-processing foundation is complete. The embedding adapter,
ChromaDB vector-store adapter and indexing orchestration service are
implemented. The real Ollama-to-ChromaDB integration test is the next
verification checkpoint. Retrieval orchestration and answer generation
are still pending.

The first interface will be deliberately small: document upload and
status, a question-and-answer chat area, and source citations. It will
be a working product feature, not a static mockup.

------------------------------------------------------------------------

# 3. Architecture

The architecture separates the user interface, backend application,
document processing, retrieval, model providers and business operations.

``` text
                 CUSTOMER / SUPPORT AGENT / ADMIN
                                |
                                v
                    React Web Application
                       (planned)
                                |
                                v
                         FastAPI Backend
                                |
                    Application / API Services
                                |
                +---------------+----------------+
                |               |                |
                v               v                v
          Document Q&A    Conversation      Business Services
             / RAG         Management          (planned)
                |               |                |
                v               v                v
        Document Pipeline   Chat Model       PostgreSQL
                |           Interface         (planned)
                |
                v
          Ollama Embeddings
                |
                v
             ChromaDB
         (adapter implemented;
          integration testing
             in progress)

             Later operational components:
              RabbitMQ / Python Workers
              OpenTelemetry / CI / Docker
```

The diagram describes the target architecture and current implementation
boundary. The backend foundation and document-ingestion pipeline are
implemented. The Ollama embedding adapter, ChromaDB adapter and indexing
service are implemented and their focused unit tests have passed. Full
query retrieval and answer generation are not yet complete. Business
services, React UI and operational components remain planned.

## 3.1 Provider-independent AI integration

The application layer depends on internal interfaces rather than
directly on vendor SDKs. The initial implementation uses Ollama locally.
Later adapters may support Azure OpenAI and AWS Bedrock.

Chat generation and embeddings have separate provider interfaces and
configuration. Changing an embedding model may require re-embedding
documents and rebuilding the vector index; embeddings from incompatible
models must not be mixed in the same index.

Provider support is an architectural goal. Azure and AWS integrations
will only be described as implemented after they have actually been
built and tested.

------------------------------------------------------------------------

# 4. Technology stack

The project prioritizes locally executable and free technologies for its
core functionality.

  ---------------------------------------------------------------------------
  Area                    Technology                  Role / status
  ----------------------- --------------------------- -----------------------
  Language                Python 3.12                 Current backend
                                                      language

  API framework           FastAPI                     Implemented foundation

  Data validation         Pydantic                    Implemented document
                                                      schemas and
                                                      configuration

  Configuration           Pydantic Settings           Implemented foundation

  Dependency management   uv                          Current project tooling

  Testing                 Pytest, pytest-asyncio      Current testing
                                                      framework

  PDF extraction          pypdf                       Implemented page-level
                                                      PDF text extraction

  Markdown processing     Python standard library /   Implemented
                          project code                heading-aware Markdown
                                                      extraction

  HTTP client             HTTPX                       Used by the Ollama
                                                      embedding adapter

  Local model runtime     Ollama                      Embedding integration
                                                      implemented; chat
                                                      integration pending

  Embedding model         `nomic-embed-text:latest`   Configured locally;
                                                      768-dimensional output
                                                      verified

  Chat model              `qwen3:4b-instruct`         Installed locally; chat
                                                      adapter and RAG
                                                      generation pending

  Vector database         ChromaDB 1.5.9              Persistent vector-store
                                                      adapter implemented;
                                                      end-to-end integration
                                                      verification pending

  Frontend                React                       Planned for first
                                                      usable UI

  Transactional database  PostgreSQL                  Planned for business
                                                      workflows

  ORM and migrations      SQLAlchemy, Alembic         Deferred until business
                                                      backend work

  Background processing   RabbitMQ and Python workers Later reliability
                                                      capability

  Observability           OpenTelemetry               Later operational
                                                      capability

  Containers              Docker and Docker Compose   Local infrastructure as
                                                      needed

  CI/CD                   GitHub Actions              Planned
  ---------------------------------------------------------------------------

The stack is subject to change where a better justified local
alternative is identified. The table distinguishes installed or
implemented components from planned integrations.

------------------------------------------------------------------------

# 5. Local-first principles

The core application must be useful locally without paid APIs or cloud
infrastructure.

-   No paid LLM API is required for the local product.
-   No paid embedding API is required.
-   No managed cloud database is required.
-   No mandatory cloud deployment is required.
-   No real customer data is required; business data will be synthetic.
-   Core application functionality must not depend on paid SaaS
    services.
-   Models and infrastructure should be runnable locally.
-   Development and test setup should be reproducible.

Internet access may be needed to download packages, container images and
model files. The running application's core workflows should not require
paid external services.

------------------------------------------------------------------------

# 6. Development roadmap

## Phase 1 -- Project foundation

**Progress: 100% -- Complete**

-   [x] Create the monorepo and initial backend structure.
-   [x] Create the Python virtual environment.
-   [x] Install FastAPI and initial dependencies.
-   [x] Implement centralized configuration with Pydantic Settings.
-   [x] Implement the FastAPI application entry point.
-   [x] Implement the `/health` endpoint.
-   [x] Add the initial automated API test.
-   [x] Resolve the TestClient deprecation warning in the current test
    environment.
-   [x] Configure `pyproject.toml` and separate runtime/development
    dependencies.
-   [x] Generate and use `uv.lock`.
-   [x] Configure local environment templates and Git exclusions.
-   [x] Document project setup and roadmap.

A clean-environment verification remains useful as a CI/release check;
it does not need to block current RAG work.

## Phase 2 -- Document processing and ingestion

**Progress: 100% -- Complete for the initial RAG workflow**

### Implemented and verified

-   [x] Define common document schemas for extracted documents,
    sections, chunks, quality reports and ingestion results.
-   [x] Implement a Markdown loader that extracts content into sections.
-   [x] Preserve heading context in Markdown section metadata, including
    nested heading paths.
-   [x] Avoid treating headings inside fenced code blocks as document
    headings.
-   [x] Implement a PDF loader with page-level text extraction and
    page-number provenance.
-   [x] Run extraction against a 30-page sample PDF; all 30 pages
    produced extractable text and retained page references.
-   [x] Implement document validation for supported file extensions,
    file existence/type, empty files and a 20 MB size limit.
-   [x] Implement shared text normalization for Unicode normalization,
    line endings, form feeds, non-breaking spaces, control characters
    and excess whitespace.
-   [x] Preserve section metadata during normalization and avoid
    mutating the original document object.
-   [x] Implement paragraph-aware chunking with configurable chunk size
    and overlap.
-   [x] Split oversized paragraphs while retaining approximate overlap
    between adjacent chunks.
-   [x] Preserve source filename, format, page number, heading and
    metadata in generated chunks.
-   [x] Generate deterministic document fingerprints and chunk
    identifiers.
-   [x] Implement document quality analysis, including empty/unusable
    content checks, replacement-character checks, unusual
    control-character checks and warnings for pages without extracted
    text.
-   [x] Implement an ingestion service coordinating validation,
    extraction, quality analysis, normalization, chunking and
    identifiers.
-   [x] Add automated tests for Markdown loading, PDF loader behaviour,
    validation, normalization, chunking, identifiers, quality analysis
    and end-to-end ingestion orchestration.
-   [x] Run the document-processing tests successfully.

### Known limitations and future document lifecycle work

The initial PDF extraction test against the 30-page sample confirmed
that text was extracted from every page, but pypdf emitted parser
warnings about malformed object references and the extracted text showed
some character-mapping irregularities. A page producing text does not
guarantee that every extracted character is semantically correct. These
warnings and real-world PDF quality need further review as part of later
ingestion-quality hardening.

The following capabilities are not required to start the initial RAG
workflow and remain future enhancements:

-   [ ] Duplicate detection and content checksums beyond the current
    deterministic document fingerprint.
-   [ ] Document version tracking.
-   [ ] Document update and deletion workflows.
-   [ ] Reprocessing and ingestion recovery workflows.
-   [ ] More document formats if justified by product needs.
-   [ ] Scanned PDF OCR support, with explicit handling of extraction
    confidence and page references.
-   [ ] Advanced extraction support for complex tables, columns and
    layout-heavy PDFs.

**Completion criteria met for this phase:** supported Markdown and PDF
files can be validated, extracted, quality-checked, normalized and
converted into chunks with stable identifiers and source metadata, ready
for embedding and retrieval.

## Phase 3 -- Local RAG engine

**Progress: approximately 40% -- In progress**

Objective: deliver document-grounded question answering using local
embedding and chat models.

### Implemented

-   [x] Define provider-independent embedding and chat interfaces.
-   [x] Implement an Ollama embedding adapter using the local
    `/api/embed` endpoint.
-   [x] Support sequential embedding batches to limit local resource
    usage.
-   [x] Validate embedding response shape, count, numeric values and
    expected dimensions.
-   [x] Verify the configured `nomic-embed-text:latest` model returns
    768-dimensional vectors.
-   [x] Define a provider-independent vector-store contract.
-   [x] Implement a persistent ChromaDB vector-store adapter.
-   [x] Configure cosine distance for vector similarity search.
-   [x] Store original chunk text and source metadata alongside
    embeddings.
-   [x] Implement vector upsert, semantic search and document deletion
    operations in the ChromaDB adapter.
-   [x] Use `asyncio.to_thread` to keep synchronous ChromaDB operations
    from blocking the async application event loop.
-   [x] Add ChromaDB tests for upsert/search, persistence after store
    recreation and document deletion; all three focused tests passed.
-   [x] Implement a document indexing service connecting ingestion
    results, embedding generation and vector storage.
-   [x] Add indexing-service unit tests for successful indexing and
    mismatched embedding counts; both tests passed.

### Current verification checkpoint

-   [ ] Run the real Ollama → ChromaDB integration test using a
    temporary database.
-   [ ] Verify semantic retrieval using a real query embedding.
-   [ ] Run the complete backend test suite after the integration test
    is added.
-   [ ] Review and commit the persistent indexing and retrieval
    foundation.

The real integration test has been prepared but its successful execution
has not yet been confirmed. Therefore, the full end-to-end
embedding-to-retrieval workflow is not yet marked complete.

### Remaining implementation

-   [ ] Implement a reusable retrieval service that embeds a query and
    searches ChromaDB.
-   [ ] Add retrieval configuration and metadata filtering where needed.
-   [ ] Implement the Ollama chat adapter for the provider-independent
    chat interface.
-   [ ] Create grounded prompt templates using retrieved context.
-   [ ] Generate answers with the local Qwen model.
-   [ ] Return source document, heading, page number and supporting text
    with answers.
-   [ ] Handle empty or low-confidence retrieval results without
    inventing an answer.
-   [ ] Handle unavailable or timed-out model services.
-   [ ] Add retrieval, answer-generation and citation tests.
-   [ ] Create a small evaluation dataset with expected sources and
    answers.

Advanced hybrid search, reranking and larger evaluation datasets can
follow once the basic RAG workflow works and its quality has been
measured.

**Completion criteria:** a user can ask questions about supplied
documents, receive an answer grounded in retrieved content and inspect
the sources used.

## Phase 4 -- First usable application: APIs and minimal React UI

**Progress: 0% -- Planned after the core RAG workflow**

Objective: make document Q&A usable through an actual interface.

### Backend APIs

-   [ ] Design document ingestion API contracts.
-   [ ] Implement document upload with file validation and size limits.
-   [ ] Expose ingestion status and processing errors.
-   [ ] Implement a question-answering endpoint.
-   [ ] Return answer text, citations and relevant source metadata.
-   [ ] Add API tests for success and failure cases.

### Minimal React interface

-   [ ] Create the React application and local development setup.
-   [ ] Build a document upload and document list view.
-   [ ] Display ingestion status and errors.
-   [ ] Build a simple question-and-answer chat interface.
-   [ ] Display grounded answers and source citations.
-   [ ] Handle loading, empty, error and unavailable-model states.
-   [ ] Verify the complete browser-to-API-to-RAG workflow.

**Completion criteria:** a user can upload a document and ask questions
about it through the browser, with source citations visible in the UI.

## Phase 5 -- Business backend and transactional data

**Progress: 0% -- Planned after the document Q&A application works**

-   [ ] Review and restore the locally stashed PostgreSQL groundwork
    when this phase begins.
-   [ ] Finalize PostgreSQL integration and SQLAlchemy async sessions.
-   [ ] Configure Alembic migrations.
-   [ ] Design customer, booking, payment, refund and support-ticket
    models.
-   [ ] Generate approximately 20--50 synthetic customers and related
    transactions.
-   [ ] Implement customer and booking APIs.
-   [ ] Implement payment and refund APIs.
-   [ ] Add authentication and role-based authorization.
-   [ ] Enforce customer-level data ownership.
-   [ ] Add database, API and authorization tests.

The business backend must work independently of the LLM.
Customer-specific information must be returned through controlled
application services, never through unrestricted model access to SQL or
the database.

**Completion criteria:** the application can securely retrieve synthetic
customer-specific booking and payment information through tested backend
APIs.

## Phase 6 -- Conversational support and tool calling

**Progress: 0% -- Planned**

-   [ ] Define conversation and message data structures.
-   [ ] Implement conversation creation and message persistence.
-   [ ] Implement multi-turn conversation history.
-   [ ] Add conversation context management and summarization.
-   [ ] Implement structured model outputs.
-   [ ] Implement tool selection and invocation.
-   [ ] Validate tool arguments and permissions on the backend.
-   [ ] Handle tool errors and timeouts.
-   [ ] Implement human-support escalation.
-   [ ] Add end-to-end conversation and tool workflow tests.

Planned business tools:

-   `get_customer_profile`
-   `get_customer_bookings`
-   `get_booking_status`
-   `get_payment_status`
-   `get_refund_status`
-   `get_cancellation_policy`
-   `create_support_ticket`

The model may request a tool call, but the backend decides whether it is
permitted and performs the operation.

**Completion criteria:** customers can ask policy questions, retrieve
their authorized business information, continue conversations and
request human help.

## Phase 7 -- Advanced retrieval, agents and provider integrations

**Progress: 0% -- Later enhancement**

### Advanced retrieval

-   [ ] Hybrid retrieval combining semantic and keyword search.
-   [ ] Reranking.
-   [ ] Retrieval threshold tuning.
-   [ ] Query rewriting and query interpretation.
-   [ ] Context-window management.
-   [ ] Advanced retrieval evaluation.

### Agent workflows

-   [ ] Conditional tool workflows.
-   [ ] Bounded multi-step operations.
-   [ ] Explicit agent execution limits.
-   [ ] Human handoff and recovery paths.
-   [ ] Tool selection and execution evaluation.

### Additional model providers

-   [ ] Add an Azure OpenAI adapter.
-   [ ] Add an AWS Bedrock adapter.
-   [ ] Normalize provider-specific tool calls, structured output,
    streaming and errors.
-   [ ] Add provider contract tests.
-   [ ] Document model capability and embedding compatibility.

Switching model providers should require configuration and isolated
adapter work wherever possible. A change in embedding model may require
rebuilding the vector index; provider portability does not mean
different embedding spaces are interchangeable.

**Completion criteria:** the product supports more advanced retrieval
and bounded workflows, and can integrate additional model providers
without coupling core business logic to vendor SDKs.

## Phase 8 -- Production engineering and complete support workflows

**Progress: 0% -- Incremental hardening and product expansion**

### Reliability and operations

-   [ ] Structured application logs.
-   [ ] Request and conversation tracing.
-   [ ] LLM latency and tool execution metrics.
-   [ ] Timeouts and controlled retries with backoff.
-   [ ] Rate limiting and resource protection.
-   [ ] Idempotency for operations that may be retried.
-   [ ] Database transaction and connection-pool testing.
-   [ ] RabbitMQ and Python background workers where asynchronous jobs
    justify them.
-   [ ] Worker concurrency management and backpressure.
-   [ ] Failed-job handling and recovery.
-   [ ] Graceful shutdown and health/readiness checks.
-   [ ] OpenTelemetry integration.
-   [ ] GitHub Actions CI pipeline.
-   [ ] Docker Compose local environment.
-   [ ] Database backup and restore procedures.

### Security and AI quality

-   [ ] Security review of authentication and authorization.
-   [ ] Customer data isolation tests.
-   [ ] Prompt-injection and unsafe tool-execution tests.
-   [ ] Retrieval relevance evaluation.
-   [ ] Answer correctness and citation checks.
-   [ ] Hallucination-oriented regression tests.
-   [ ] Model failure and fallback behaviour.
-   [ ] Performance and failure-scenario tests.

### Expanded product interfaces

-   [ ] Improve the customer chat experience and conversation history.
-   [ ] Add booking and payment information views.
-   [ ] Build a support-agent console.
-   [ ] Display escalated conversation queues.
-   [ ] Support agent takeover, replies and resolution.
-   [ ] Build administrator knowledge-base management.
-   [ ] Display ingestion status and conversation inspection.
-   [ ] Add basic analytics.

**Completion criteria:** important product workflows are observable,
tested and protected against realistic failures. Production readiness is
claimed only to the extent supported by implementation and verification.

## Phase 9 -- Evaluation, documentation and final delivery

**Progress: 0% -- Final delivery stage**

-   [ ] Finalize architecture documentation and design decisions.
-   [ ] Document API contracts.
-   [ ] Document local setup and operation.
-   [ ] Add architecture and database diagrams.
-   [ ] Prepare synthetic demo data and sample conversations.
-   [ ] Run the complete automated test suite.
-   [ ] Perform end-to-end tests across customer, AI and agent
    workflows.
-   [ ] Verify a clean local setup from the repository instructions.
-   [ ] Prepare a complete product demonstration.
-   [ ] Document limitations, trade-offs and future work.
-   [ ] Review security, reliability and operational readiness claims.

**Completion criteria:** someone unfamiliar with the project can clone
it, run it locally, explore the product's main workflows and understand
its architecture and engineering decisions.

------------------------------------------------------------------------

# 7. Production and security principles

Production readiness is not inferred merely because the application
starts. Capabilities must be implemented and verified.

  -----------------------------------------------------------------------
  Area                                Evidence expected
  ----------------------------------- -----------------------------------
  Security                            Authentication, authorization and
                                      negative access-control tests

  Data integrity                      Database constraints and
                                      transaction tests

  Reliability                         Timeouts, retries, idempotency and
                                      recovery tests

  Scalability                         Controlled concurrency, queueing
                                      and backpressure where needed

  AI quality                          Retrieval, answer and citation
                                      evaluation

  Observability                       Useful logs, traces and metrics

  Testing                             Automated unit, integration and
                                      workflow tests

  Deployment                          Reproducible local setup and
                                      migrations

  Operations                          Health checks, backup and recovery
                                      procedures
  -----------------------------------------------------------------------

The project aims for production-oriented engineering. It will not claim
to be a fully hardened commercial deployment without deployment
experience, security review and operational validation.

------------------------------------------------------------------------

# 8. Planned repository structure

The repository is a monorepo. Directories will be introduced as their
components are implemented rather than creating empty folders in
advance. The structure below is the intended destination; not every
directory exists yet.

``` text
supportflow-ai/
|
|-- backend/
|   |-- app/
|   |   |-- api/
|   |   |-- core/
|   |   |-- documents/
|   |   |   |-- loaders/
|   |   |   |-- services/
|   |   |   `-- chunking/
|   |   |-- ai/
|   |   |   |-- embeddings/
|   |   |   |-- chat/
|   |   |   |-- retrieval/
|   |   |   |-- orchestration/
|   |   |   |-- prompts/
|   |   |   |-- tools/
|   |   |   `-- evaluation/
|   |   |-- rag/
|   |   |   `-- services/
|   |   |-- vectorstores/
|   |   |-- db/
|   |   |-- models/
|   |   |-- schemas/
|   |   |-- repositories/
|   |   |-- services/
|   |   |-- workers/
|   |   |-- config.py
|   |   `-- main.py
|   |
|   |-- tests/
|   |-- docs/
|   |-- .env.example
|   |-- pyproject.toml
|   `-- uv.lock
|
|-- frontend/
|   |-- src/
|   |-- public/
|   `-- package.json
|
|-- infrastructure/
|   |-- docker/
|   `-- scripts/
|
|-- docs/
|   |-- architecture/
|   |-- decisions/
|   `-- api/
|
|-- .gitignore
|-- docker-compose.yml
`-- README.md
```

------------------------------------------------------------------------

# 9. Local development

The current implemented backend uses FastAPI, Pydantic Settings, uv,
Pytest and the document-processing dependencies. Ollama and ChromaDB are
installed for the local RAG implementation.

## Requirements

-   Python 3.12 or newer.
-   uv.
-   Ollama for local embedding and chat model execution.

## Setup

``` bash
git clone <your-repository-url>
cd supportflow-ai/backend
uv sync --locked --extra dev
```

Create local configuration if it does not already exist:

``` bash
cp .env.example .env
```

Pull the local models if they are not already installed:

``` bash
ollama pull nomic-embed-text:latest
ollama pull qwen3:4b-instruct
```

Start Ollama using the normal local Ollama service, then start the API:

``` bash
uv run uvicorn app.main:app --reload
```

-   API: http://127.0.0.1:8000
-   Interactive API documentation: http://127.0.0.1:8000/docs
-   Health endpoint: http://127.0.0.1:8000/health

## Run tests

``` bash
uv run pytest -v
```

Check installed dependency consistency:

``` bash
uv pip check
```

The document-ingestion pipeline is implemented and tested, but it is not
yet exposed through an upload API. RAG endpoints and the React UI are
planned for Phase 4, after the core RAG components are complete.

------------------------------------------------------------------------

# 10. Git and development workflow

Git commits and pushes are made at stable, reviewed feature
checkpoints---not after every file and not only after the entire product
is complete.

Completed checkpoints include:

1.  Project foundation.
2.  Document schemas, Markdown/PDF loaders and their tests.
3.  Normalization and validation with tests.
4.  Chunking, metadata and stable identifiers with tests.
5.  Document quality analysis and end-to-end ingestion workflow with
    tests.
6.  Embedding provider interface and Ollama embedding adapter with
    focused tests.
7.  Persistent ChromaDB vector-store adapter with focused tests.
8.  Document indexing service with unit tests.

Upcoming checkpoints:

9.  Verify real Ollama embedding generation with ChromaDB persistence
    and semantic retrieval.
10. Complete retrieval orchestration, local chat generation and source
    citations.
11. Deliver the first browser-to-API-to-RAG product slice.
12. Add business and conversational support feature groups.

Before each checkpoint:

-   Review staged changes.
-   Run relevant tests.
-   Check dependency and configuration changes.
-   Ensure secrets, virtual environments, generated caches and documents
    without redistribution rights are excluded.
-   Commit a coherent, tested feature group and push that checkpoint to
    GitHub.

For document-ingestion and RAG checkpoints, do not add `.env`, `.venv`,
generated caches, the local ChromaDB data directory or the sample PDF
used for manual extraction checks unless its redistribution rights are
known and permission has been obtained.

------------------------------------------------------------------------

# 11. Engineering principles

1.  **Build vertical slices:** deliver complete, usable workflows
    incrementally across backend, AI and UI.
2.  **Separate responsibilities:** keep document processing, retrieval,
    model providers, business logic and APIs independently testable.
3.  **Keep the model controlled:** the LLM may propose actions, but the
    backend validates and executes them.
4.  **Preserve source provenance:** answers should be traceable to the
    documents and pages or sections used.
5.  **Prefer reliable workflows:** use transactions, authorization,
    idempotency, retries and backpressure where appropriate.
6.  **Test failures:** successful requests are only one part of system
    behaviour.
7.  **Keep dependencies justified:** avoid adding frameworks without a
    clear architectural benefit.
8.  **Document decisions:** explain important design choices,
    limitations and trade-offs.
9.  **Verify before claiming:** a feature is complete only after
    implementation and relevant testing.
10. **Keep the local product usable:** cloud integrations and advanced
    infrastructure must not become prerequisites for core local
    workflows.

------------------------------------------------------------------------

# 12. Product outcome

The completed SupportFlow AI platform is intended to demonstrate an
integrated AI-enabled application with:

-   Local document ingestion and processing.
-   Retrieval-augmented generation.
-   Source-grounded answers and citations.
-   Provider-independent model integration.
-   Secure access to transactional business data.
-   Multi-turn conversational support.
-   AI tool calling with backend-enforced permissions.
-   Human-agent handoff.
-   Retrieval and answer evaluation.
-   Observability and operational diagnostics.
-   Asynchronous processing and backpressure where justified.
-   Customer, agent and administrator interfaces.
-   Automated testing and reproducible local operation.

The central objective is to build a useful, extensible customer-support
product while demonstrating **Applied AI engineering grounded in strong
backend engineering fundamentals**.
