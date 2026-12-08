# rag-document-intelligence

PDF in, chunks in postgres with pgvector, search with a text question. Embeddings from Ollama `nomic-embed-text`. CLI only for now, no answer endpoint yet.

## Setup

Docker, Python 3.11+, Ollama with `nomic-embed-text` installed.

    copy .env.example .env
    docker compose up -d
    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

PDFs go in `data/sample_docs/`. Activate the venv and from the project root:

    $env:PYTHONPATH = (Get-Location).Path

## Run

    python scripts/ingest_cli.py data\sample_docs\yourfile.pdf
    python scripts/search_cli.py "your question"

Postgres on localhost:5432. If you `docker compose down -v`, ingest again.