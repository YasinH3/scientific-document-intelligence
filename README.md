# Scientific Document Intelligence

An end-to-end AI application for ingesting scientific PDF documents, indexing their content in PostgreSQL, and interacting with them through a tool-enabled research assistant.

The project combines document processing, vector retrieval, agent orchestration, REST APIs and containerized infrastructure in a single reproducible application.

## Features

- **Document ingestion:** extract PDF text page by page, split it into chunks and generate embeddings.
- **Persistent storage:** store document metadata, text chunks and embeddings in PostgreSQL with pgvector.
- **Semantic search:** retrieve relevant passages using cosine similarity.
- **Agentic RAG:** use a LangGraph agent to select and execute document search and metadata tools.
- **Source references:** prompt the assistant to cite filenames and page numbers from retrieved evidence.
- **REST API:** manage documents, perform searches and interact with the agent through FastAPI.
- **Web interface:** upload PDFs, manage documents, search passages and interact with the assistant using Streamlit.
- **Containerized infrastructure:** run the frontend, backend and database together with Docker Compose, persistent volumes and health checks.

## Architecture

```mermaid
graph TD
    U[User] --> F[Streamlit]
    subgraph Docker Compose
        F -->|HTTP REST| B[FastAPI]
        B --> I[PDF ingestion pipeline]
        I --> E[Sentence Transformers]
        E --> D[(PostgreSQL + pgvector)]
        B --> R[Semantic retrieval]
        R --> D
        B --> A[LangGraph agent]
        A --> T[Document tools]
        T --> R
        T --> D
    end
    A <-->|API| L[OpenAI LLM]
```

### Document ingestion pipeline

```mermaid
graph LR
    P[PDF] --> X[Text extraction]
    X --> C[Chunking]
    C --> E[Embeddings]
    E --> D[(PostgreSQL)]
```

Text is extracted using PyMuPDF while preserving page numbers. LangChain's recursive text splitter creates overlapping chunks, which are encoded with `all-MiniLM-L6-v2` into normalized 384-dimensional vectors. SQLAlchemy persists documents and their associated chunks in a single transaction.

### Agent workflow

```mermaid
graph TD
    Q[Question] --> A[LLM]
    A --> C{Tool calls?}
    C -->|Yes| T[Execute tools]
    T --> A
    C -->|No| R[Final answer]
```

The agent has three read-only tools:

| Tool | Purpose |
| --- | --- |
| `search_document_content` | Retrieve relevant document chunks through vector similarity |
| `list_documents` | List available documents and their IDs |
| `get_document_metadata` | Retrieve metadata for a specific document |

LangGraph manages the message state, conditional transitions and tool execution loop. The agent has a bounded execution limit to prevent indefinite loops.

## Technology stack

| Layer | Technologies |
| --- | --- |
| Language and dependencies | Python 3.12, uv |
| Document processing | PyMuPDF, LangChain Text Splitters |
| Embeddings | Sentence Transformers, all-MiniLM-L6-v2 |
| Database | PostgreSQL 17, pgvector |
| Data access | SQLAlchemy, Psycopg |
| Backend | FastAPI, Pydantic, Uvicorn |
| AI orchestration | LangChain, LangGraph, OpenAI API |
| Frontend | Streamlit, HTTPX |
| Infrastructure | Docker, Docker Compose |
| Planned quality automation | Pytest, Ruff, GitHub Actions |

## Getting started

### Prerequisites

- Docker Engine and Docker Compose v2
- Git
- An OpenAI API key with API access (required for agent queries)
- Internet access for the initial image build and embedding model download

### 1. Clone the repository

Clone this repository using its GitHub URL and open the project directory.

```bash
git clone <repository-url>
cd scientific-document-intelligence
```

### 2. Configure environment variables

```bash
cp .env.example .env
```

Configure `.env` using the following development example. Replace the password and API key placeholders; keep the credentials consistent across both database URLs. URL-encode special characters in the password when constructing database URLs.

```dotenv
POSTGRES_USER=admin
POSTGRES_PASSWORD=research_dev_password
POSTGRES_DB=research

DATABASE_URL=postgresql+psycopg://admin:research_dev_password@localhost:5432/research
DOCKER_DATABASE_URL=postgresql+psycopg://admin:research_dev_password@db:5432/research

OPENAI_API_KEY=your_api_key
LLM_MODEL=gpt-4.1-mini
```

Never commit `.env` or include it in a Docker image. OpenAI API usage may incur charges.

### 3. Start the application

```bash
docker compose up --build -d
```

The database is initialized automatically by the backend. Compose waits for the database and backend health checks before starting dependent services.

```bash
docker compose ps
docker compose logs -f backend
```

| Service | Address |
| --- | --- |
| Streamlit application | http://localhost:8501 |
| FastAPI / Swagger UI | http://localhost:8000/docs |
| Backend health check | http://localhost:8000/health |

The first document ingestion downloads the embedding model if it is not already cached. Named Docker volumes preserve database contents and the model cache between container recreations.

### 4. Try the application

1. Open Streamlit at `http://localhost:8501`.
2. Upload a scientific PDF and select **Process document**.
3. Open **Documents** to inspect the document repository.
4. Open **Semantic Search** to retrieve relevant passages.
5. Open **AI Assistant** and ask a question about the uploaded documents.
6. Inspect the returned source references and tools used by the agent.

Example questions:

- What documents are available?
- What is the metadata of document 1?
- What methodologies are described in the uploaded papers?
- What are the main findings and limitations of the research?

### Stop the application

```bash
docker compose down
```

This preserves the named volumes. Do not add `-v` unless you intend to delete the stored documents, embeddings and model cache.

## Local development

For development outside the application containers, install `uv` and run the following from the repository root:

```bash
uv sync
docker compose up -d db
uv run python -m src.database.init_db
```

Start the backend and frontend in separate terminals:

```bash
uv run uvicorn src.main:app --reload
```

```bash
uv run streamlit run frontend/app.py
```

Use the local `DATABASE_URL` with `localhost` when running Python outside Docker. Stop the containerized backend and frontend first if they are already using ports 8000 and 8501.

## API reference

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Check backend and database connectivity |
| POST | `/documents` | Upload and ingest a PDF |
| GET | `/documents` | List stored documents |
| GET | `/documents/{document_id}` | Retrieve document metadata |
| DELETE | `/documents/{document_id}` | Delete a document and its chunks |
| POST | `/search` | Retrieve relevant text chunks |
| POST | `/chat` | Execute the research agent |

Interactive API documentation is available at `/docs`.

### Upload a document

```bash
curl -X POST http://localhost:8000/documents \
  -F "file=@article.pdf"
```

### Semantic search

```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "Deep learning in drug discovery", "top_k": 3}'
```

### Ask the agent

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What documents are available?"}'
```

## Project structure

```text
scientific-document-intelligence/
├── src/
│   ├── main.py
│   ├── config.py
│   ├── api/          # REST endpoints, schemas and dependencies
│   ├── database/     # ORM models, connections and initialization
│   ├── ingestion/    # PDF extraction, chunking and embeddings
│   ├── retrieval/    # Vector similarity search
│   └── agents/       # LangGraph workflow and tools
├── frontend/         # Streamlit application and HTTP client
├── scripts/          # Development and ingestion utilities
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .env.example
├── .gitignore
├── pyproject.toml
└── uv.lock
```

## Data model

```mermaid
erDiagram
    DOCUMENTS ||--o{ CHUNKS : contains
    DOCUMENTS {
        int id PK
        string filename
        datetime created_at
    }
    CHUNKS {
        int id PK
        int document_id FK
        text content
        int page_number
        vector embedding
    }
```

Documents and chunks are linked through a one-to-many relationship. Embeddings are stored directly in PostgreSQL using pgvector.

## Current limitations

- The system is a local MVP, not a publicly deployed production service.
- PDF extraction targets text-based documents; scanned PDFs require OCR, which is not implemented.
- The embedding model is primarily intended for English text.
- Retrieval uses exact vector search rather than an approximate nearest-neighbor index.
- Original PDF files are not retained permanently.
- Chat history is displayed in the frontend session, but the backend agent does not retain conversational memory across requests.
- Source references are prompted rather than automatically verified.
- Authentication, background ingestion and document deduplication are not implemented.
- Retrieved document text may be transmitted to the external LLM provider. Do not upload confidential documents without appropriate authorization.



## Author

Yasin Hanin — Artificial Intelligence student at Universidad Rey Juan Carlos (URJC).

Built as a portfolio project to explore the engineering of end-to-end AI systems, with an emphasis on document intelligence, agentic workflows, data persistence and reproducible deployment.
