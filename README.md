# SupportFlow AI

**A local-first, provider-agnostic conversational AI and customer-support platform designed for enterprise workflows.**

Developed and tested locally with Ollama, with an extensible architecture designed to support cloud AI providers such as Azure OpenAI and AWS Bedrock through provider adapters.

SupportFlow AI demonstrates how Generative AI can be integrated into a traditional backend application to support real business workflows, retrieve company knowledge, access customer-specific information securely, and escalate conversations to human support agents.

The goal is to build a complete, tested and production-oriented application — not just a chatbot or a basic RAG demonstration.

---

## Project progress

**Overall project completion: 7%**

**Current milestone: Milestone 1 – Project Foundation (100%)**

Progress percentages are estimates based on completed and verified project work. They will be updated as milestones and features are implemented and tested.

| Milestone | Description | Progress |
|---|---|---:|
| 1 | Project foundation | 100% |
| 2 | Document processing and ingestion | 0% |
| 3 | RAG engine | 0% |
| 4 | Business backend and database | 0% |
| 5 | Conversational AI and tool calling | 0% |
| 6 | Advanced retrieval and agent workflows | 0% |
| 7 | Production engineering and reliability | 0% |
| 8 | React frontend | 0% |
| 9 | Evaluation, documentation and final delivery | 0% |

---

# 1. Product overview

SupportFlow AI simulates the customer-support system of a booking-based business.

Customers can interact with an AI assistant to:

- Ask questions about company policies and procedures.
- Check booking and payment status.
- Ask about cancellations and refunds.
- Continue multi-turn conversations.
- Request human assistance when needed.

Support agents can:

- View customer conversations.
- Inspect conversation history and summaries.
- Take over escalated conversations.
- Respond to customers.
- Resolve support requests.

Administrators can:

- Upload and manage knowledge-base documents.
- Inspect conversations and AI responses.
- Review unresolved questions.
- Monitor system activity and analytics.

The application will use locally generated customer and booking data. No real customer database or paid external service is required.

# 2. Architecture

The application will separate knowledge retrieval, business operations and AI orchestration.

```text
                    CUSTOMER / ADMIN / AGENT
                              |
                              v
                        React Frontend
                              |
                              v
                        FastAPI Backend
                              |
                    AI Orchestration Layer
                              |
              +---------------+----------------+
              |               |                |
              v               v                v
          RAG Engine      Business Tools    Conversation
              |               |             Management
              v               v                |
          ChromaDB       PostgreSQL            |
              |          Bookings              |
              |          Customers             |
              |          Payments              |
              |          Refunds               |
              |                                |
              +---------------+----------------+
                              |
                              v
                       Local LLM Runtime
                            Ollama

              Background Processing
                       RabbitMQ
                           |
                     Python Workers

              Observability and Testing
              Pytest / OpenTelemetry
```

The architecture will evolve as the application grows. Components will be introduced incrementally and tested independently.

## 2.1 Knowledge-base data versus business data

These are two different kinds of information and must be handled differently.

**Knowledge-base information**

Examples:

- Cancellation policies.
- Refund policies.
- Terms and conditions.
- Company FAQs.
- Support procedures.

These documents will be processed, chunked, embedded and retrieved through RAG.

**Live business information**

Examples:

- Customer profile.
- Booking status.
- Payment status.
- Refund status.
- Customer booking history.

This information will be retrieved through controlled backend APIs and tools backed by PostgreSQL.

The LLM will not receive unrestricted database access or execute arbitrary SQL.

The backend will enforce authentication, customer ownership and authorization before returning business information.

# 3. Technology stack

The project will prioritize free, locally executable technologies.

| Area | Technology |
|---|---|
| Programming language | Python |
| Backend framework | FastAPI |
| Data validation | Pydantic |
| Configuration | Pydantic Settings |
| ORM | SQLAlchemy |
| Database | PostgreSQL |
| Database migrations | Alembic |
| Local LLM runtime | Ollama |
| Embedding models | Ollama-compatible embedding models |
| Vector database | ChromaDB |
| Frontend | React |
| Background processing | RabbitMQ |
| Background workers | Python |
| Testing | Pytest |
| API testing | FastAPI TestClient |
| Observability | OpenTelemetry |
| Containers | Docker and Docker Compose |
| Dependency management | uv |
| Version control | Git and GitHub |
| CI/CD | GitHub Actions |

The technology choices may evolve where a better local alternative is justified.

# 4. Local-first development principles

The application must work locally without paid APIs or cloud infrastructure.

Principles:

- No paid LLM APIs.
- No paid embedding APIs.
- No managed cloud database.
- No mandatory cloud deployment.
- No external customer data.
- No paid SaaS dependencies required for core functionality.
- Locally hosted AI models and infrastructure.
- Reproducible development environment.

Internet access may be required to download packages, container images and models. Normal application functionality should not depend on paid external services.

The local architecture should also make it possible to discuss equivalent enterprise services, such as Azure OpenAI and Azure AI Search, without claiming that those cloud services have been implemented.

# 5. Development roadmap

## Milestone 1 – Project foundation

**Progress: 100%**

Objective: Establish a clean, testable and reproducible backend foundation.

- [x] Create the project repository structure.
- [x] Create the Python virtual environment.
- [x] Install FastAPI and initial dependencies.
- [x] Implement centralized configuration with Pydantic Settings.
- [x] Implement the FastAPI application entry point.
- [x] Implement the `/health` endpoint.
- [x] Write the first automated API test.
- [x] Resolve the TestClient deprecation warning.
- [x] Configure `pyproject.toml`.
- [x] Separate runtime and development dependencies.
- [x] Generate `uv.lock`.
- [x] Synchronize the environment using `uv sync --locked --extra dev`.
- [x] Verify tests and dependency consistency.
- [x] Define the local environment configuration template.
- [x] Verify root-level `.gitignore` and Git exclusions.
- [x] Verify a clean environment can reproduce the installation.
- [x] Complete and verify the initial repository setup.

**Completion criteria:** A new developer should be able to set up the backend from documented instructions, start the API and run all foundation tests successfully.

## Milestone 2 – Document processing and ingestion

**Progress: 0%**

Objective: Build a reusable document ingestion pipeline.

- [ ] Design document storage and metadata models.
- [ ] Support Markdown document ingestion.
- [ ] Support PDF document ingestion.
- [ ] Extract text from documents.
- [ ] Normalize extracted content.
- [ ] Implement document chunking.
- [ ] Preserve source and page metadata where available.
- [ ] Handle duplicate documents.
- [ ] Track document versions.
- [ ] Support document updates and deletion.
- [ ] Handle failed document ingestion.
- [ ] Add automated ingestion tests.

**Completion criteria:** Documents can be uploaded, processed, tracked, updated and deleted reliably.

## Milestone 3 – RAG engine

**Progress: 0%**

Objective: Build a working retrieval-augmented generation pipeline using local models.

- [ ] Integrate Ollama.
- [ ] Select and configure a local embedding model.
- [ ] Generate embeddings for document chunks.
- [ ] Store embeddings in ChromaDB.
- [ ] Implement semantic search.
- [ ] Implement metadata-based filtering.
- [ ] Implement context retrieval.
- [ ] Construct grounded LLM prompts.
- [ ] Generate answers using the local LLM.
- [ ] Return source citations with answers.
- [ ] Handle empty retrieval results.
- [ ] Handle unavailable LLM services.
- [ ] Add RAG integration tests.

**Advanced retrieval work:**

- [ ] Hybrid search.
- [ ] Keyword and semantic retrieval.
- [ ] Reranking.
- [ ] Retrieval threshold tuning.
- [ ] Context-window management.
- [ ] Retrieval evaluation datasets.

**Completion criteria:** Users can ask questions about company documents and receive relevant answers supported by identifiable sources.

## Milestone 4 – Business backend and database

**Progress: 0%**

Objective: Build the traditional business backend that the AI layer will interact with.

- [ ] Integrate PostgreSQL.
- [ ] Integrate SQLAlchemy.
- [ ] Configure database connection pooling.
- [ ] Configure Alembic migrations.
- [ ] Design customer models.
- [ ] Design booking models.
- [ ] Design payment models.
- [ ] Design refund models.
- [ ] Design support-ticket models.
- [ ] Generate synthetic customer and booking data.
- [ ] Create authentication.
- [ ] Implement role-based authorization.
- [ ] Enforce customer data ownership.
- [ ] Implement booking APIs.
- [ ] Implement payment-status APIs.
- [ ] Implement refund-status APIs.
- [ ] Implement customer-profile APIs.
- [ ] Add database and API integration tests.

Initial dataset target: approximately 20–50 synthetic customers with realistic bookings and related transactions.

**Completion criteria:** The business application works independently of the LLM and securely provides customer-specific information through backend APIs.

## Milestone 5 – Conversational AI and tool calling

**Progress: 0%**

Objective: Connect the AI layer with the business backend and create meaningful conversations.

- [ ] Design conversation and message models.
- [ ] Implement conversation creation.
- [ ] Implement message persistence.
- [ ] Implement multi-turn conversations.
- [ ] Implement conversation history retrieval.
- [ ] Implement prompt templates.
- [ ] Implement conversation context management.
- [ ] Implement conversation summarization.
- [ ] Implement structured LLM outputs.
- [ ] Implement tool selection and invocation.
- [ ] Validate tool arguments.
- [ ] Handle tool execution failures.
- [ ] Implement human escalation.

Planned business tools:

- `get_customer_profile`
- `get_customer_bookings`
- `get_booking_status`
- `get_payment_status`
- `get_refund_status`
- `get_cancellation_policy`
- `create_support_ticket`

The model may request tool execution, but the backend remains responsible for validating arguments, checking permissions and executing the operation.

**Completion criteria:** Customers can interact naturally with the assistant, retrieve authorized business information and request human support.

## Milestone 6 – Advanced retrieval and agent workflows

**Progress: 0%**

Objective: Move beyond basic RAG and simple tool calling.

- [ ] Improve retrieval quality.
- [ ] Implement hybrid retrieval.
- [ ] Implement reranking.
- [ ] Improve query interpretation.
- [ ] Support complex customer questions.
- [ ] Implement conditional tool workflows.
- [ ] Implement multi-step operations.
- [ ] Introduce safe agent execution boundaries.
- [ ] Implement conversation handoff.
- [ ] Improve conversation summaries.
- [ ] Add regression datasets for AI workflows.
- [ ] Evaluate tool selection and execution accuracy.

**Completion criteria:** The assistant can handle more complex support workflows while retaining predictable backend control.

## Milestone 7 – Production engineering and reliability

**Progress: 0%**

Objective: Engineer the application to handle realistic failures, operational challenges and growing workloads.

### Backend reliability

- [ ] Consistent API error handling.
- [ ] Structured logging.
- [ ] Request validation.
- [ ] Database transactions.
- [ ] Connection pooling.
- [ ] Request timeouts.
- [ ] Controlled retries with backoff.
- [ ] Rate limiting.
- [ ] Idempotency for repeatable operations.
- [ ] Graceful shutdown.
- [ ] Resource protection.
- [ ] Background job processing.
- [ ] Worker concurrency management.
- [ ] Backpressure.
- [ ] Failed-job handling and recovery.

### Security

- [ ] Authentication.
- [ ] Role-based authorization.
- [ ] Customer-level data isolation.
- [ ] Secure secret management.
- [ ] Input validation.
- [ ] Prompt-injection defenses.
- [ ] Tool execution authorization.
- [ ] Protection against unrestricted database access.
- [ ] Safe handling of sensitive information.
- [ ] Security-focused integration tests.

### AI reliability and evaluation

- [ ] Retrieval relevance evaluation.
- [ ] Answer correctness evaluation.
- [ ] Citation correctness checks.
- [ ] Hallucination-oriented tests.
- [ ] Tool selection evaluation.
- [ ] Tool execution validation.
- [ ] Regression testing for prompts and models.
- [ ] Graceful handling of model timeouts and unavailable models.

### Observability

- [ ] Structured application logs.
- [ ] Request tracing.
- [ ] Conversation tracing.
- [ ] LLM latency measurement.
- [ ] Tool invocation tracking.
- [ ] Database latency monitoring.
- [ ] Background worker monitoring.
- [ ] Error and failure metrics.
- [ ] Local resource usage monitoring.

### Testing and delivery

- [ ] Unit tests.
- [ ] Integration tests.
- [ ] API tests.
- [ ] Database tests.
- [ ] Authorization tests.
- [ ] Failure scenario tests.
- [ ] Performance and load tests.
- [ ] GitHub Actions CI pipeline.
- [ ] Docker Compose local environment.
- [ ] Database migration verification.
- [ ] Backup and restore procedure.

**Important reliability scenarios to test:**

- PostgreSQL unavailable.
- Ollama unavailable.
- LLM request times out.
- Empty RAG retrieval.
- Database connection exhaustion.
- Business tool failure.
- Queue unavailable.
- Background worker crashes.
- Duplicate job submission.
- Document ingestion failure.
- Customer attempts to access another customer's booking.
- High-volume requests exceed available processing capacity.

**Completion criteria:** The system handles expected failures safely, exposes useful operational information, and has automated tests for critical reliability and security boundaries.

## Milestone 8 – React frontend

**Progress: 0%**

Objective: Build a usable product interface for customers, agents and administrators.

### Customer interface

- [ ] Customer login.
- [ ] Chat interface.
- [ ] Conversation history.
- [ ] Source citations.
- [ ] Booking and payment information.
- [ ] Human-support request.

### Support agent console

- [ ] Agent login.
- [ ] Escalated conversation list.
- [ ] Conversation details.
- [ ] AI conversation summary.
- [ ] Agent takeover.
- [ ] Agent replies.
- [ ] Resolve support cases.

### Administrator dashboard

- [ ] Admin login.
- [ ] Knowledge-base document management.
- [ ] Document ingestion status.
- [ ] Conversation inspection.
- [ ] Unresolved question overview.
- [ ] Basic analytics.
- [ ] AI response inspection.

**Completion criteria:** The complete product can be operated through a usable frontend without needing direct API calls for normal workflows.

## Milestone 9 – Evaluation, documentation and final delivery

**Progress: 0%**

Objective: Prepare a complete, reproducible portfolio product.

- [ ] Finalize architecture documentation.
- [ ] Document major design decisions.
- [ ] Document API endpoints.
- [ ] Document local development.
- [ ] Document deployment and setup.
- [ ] Add architecture diagrams.
- [ ] Add database relationship diagrams.
- [ ] Prepare synthetic demo data.
- [ ] Prepare sample support conversations.
- [ ] Run the complete automated test suite.
- [ ] Perform end-to-end testing.
- [ ] Verify local deployment from scratch.
- [ ] Prepare a product demonstration.
- [ ] Document limitations and trade-offs.
- [ ] Prepare technical articles about implementation decisions.

**Completion criteria:** Someone unfamiliar with the project can clone it, run it locally, explore the main workflows and understand its architecture and engineering decisions.

---

# 6. Production readiness standards

Production readiness is not a label we will apply just because the application starts successfully.

Each capability must be implemented and verified.

| Area | Required evidence |
|---|---|
| Security | Authentication, authorization and negative access-control tests |
| Data integrity | Database constraints and transaction tests |
| Reliability | Timeouts, retries, idempotency and failure recovery |
| Scalability | Controlled concurrency, queueing and backpressure |
| AI quality | Retrieval and answer evaluation |
| Observability | Logs, traces and meaningful metrics |
| Testing | Automated unit, integration and workflow tests |
| Deployment | Reproducible local environment and migrations |
| Operations | Backup, recovery and service-health procedures |

This is a production-oriented engineering exercise. A fully hardened commercial deployment will not be claimed without actual deployment, security review and operational validation.

# 7. Planned repository structure

The project will use a monorepo to keep the frontend, backend, infrastructure and documentation together.

```text
supportflow-ai/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── repositories/
│   │   ├── services/
│   │   ├── ai/
│   │   │   ├── ingestion/
│   │   │   ├── embeddings/
│   │   │   ├── retrieval/
│   │   │   ├── orchestration/
│   │   │   ├── prompts/
│   │   │   ├── tools/
│   │   │   └── evaluation/
│   │   ├── workers/
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── tests/
│   ├── .env.example
│   ├── pyproject.toml
│   └── uv.lock
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── infrastructure/
│   ├── docker/
│   └── scripts/
│
├── docs/
│   ├── architecture/
│   ├── decisions/
│   └── api/
│
├── .gitignore
├── docker-compose.yml
└── README.md
```

This is the target structure. Directories will be introduced when their components are implemented rather than creating empty folders prematurely.

# 8. Current backend setup

The initial backend is implemented using FastAPI and Pydantic Settings.

### Requirements

- Python 3.12+
- uv

### Setup

```bash
git clone <your-repository-url>
cd supportflow-ai/backend
```

Synchronize dependencies:

```bash
uv sync --locked --extra dev
```

Create local configuration:

```bash
cp .env.example .env
```

### Start the API

```bash
uv run uvicorn app.main:app --reload
```

API:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Health endpoint:

http://127.0.0.1:8000/health

### Run tests

```bash
uv run pytest -v
```

Check dependency consistency:

```bash
uv pip check
```

# 9. Engineering principles

The project will follow these principles throughout implementation:

1. **Build incrementally:** Implement and test one meaningful component at a time.
2. **Separate responsibilities:** Business logic, AI orchestration, retrieval and APIs must have clear boundaries.
3. **Keep the LLM controlled:** The model can propose actions, but the backend validates and executes them.
4. **Prefer reliable workflows:** Transactions, authorization, idempotency, retries and backpressure matter.
5. **Test failures:** Successful requests are only one part of system behaviour.
6. **Keep dependencies justified:** Avoid introducing libraries without a clear architectural benefit.
7. **Document decisions:** Explain important design choices, limitations and trade-offs.
8. **Verify before claiming:** A feature is complete only after implementation and relevant testing.

# 10. Project completion goal

The final product should demonstrate the ability to build and operate an integrated AI-enabled backend system, including:

- Local LLM integration.
- Production-oriented RAG.
- Secure access to live business data.
- Multi-turn conversational workflows.
- AI tool calling.
- Human-agent handoff.
- Retrieval and answer evaluation.
- Observability.
- Asynchronous processing.
- Queue management and backpressure.
- Authentication and authorization.
- Automated testing.
- React frontend.
- Reproducible local deployment.

The central objective is to demonstrate **Applied AI engineering built on strong backend engineering fundamentals**.

The project should showcase both AI knowledge and the ability to engineer reliable software systems around AI.