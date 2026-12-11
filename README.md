# rag-document-intelligence

PDF in, chunks in postgres with pgvector, search with a text question. Embeddings from Ollama `nomic-embed-text`. Answers use Ollama chat (`llama3.2`) with retrieved chunks; low scores get a refusal.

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

Ask (retrieve + Ollama chat):

    ollama pull llama3.2
    python scripts/ask_cli.py "Go open source"

API:

    uvicorn app.main:app --reload --port 8000

Eval (fixed questions in `eval/questions.json`):

    python scripts/eval_run.py --report docs/EVAL_RESULTS.md

Postgres on localhost:5432. If you `docker compose down -v`, ingest again.