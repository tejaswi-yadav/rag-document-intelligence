import httpx
from openai import OpenAI

from app.config import (
    EMBEDDING_MODEL,
    EMBEDDING_PROVIDER,
    OLLAMA_HOST,
    OPENAI_API_KEY,
)


def _embed_ollama(texts: list[str]) -> list[list[float]]:
    out: list[list[float]] = []
    with httpx.Client(timeout=120.0) as client:
        for text in texts:
            resp = client.post(
                f"{OLLAMA_HOST.rstrip('/')}/api/embed",
                json={"model": EMBEDDING_MODEL, "input": text},
            )
            resp.raise_for_status()
            data = resp.json()
            if "embeddings" in data and data["embeddings"]:
                out.append(data["embeddings"][0])
            elif "embedding" in data:
                out.append(data["embedding"])
            else:
                raise RuntimeError(f"Unexpected Ollama embed response: {list(data.keys())}")
    return out


def _embed_openai(texts: list[str]) -> list[list[float]]:
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set")
    client = OpenAI(api_key=OPENAI_API_KEY)
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [item.embedding for item in resp.data]


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    if EMBEDDING_PROVIDER == "openai":
        return _embed_openai(texts)
    if EMBEDDING_PROVIDER == "ollama":
        return _embed_ollama(texts)
    raise ValueError(f"Unknown EMBEDDING_PROVIDER: {EMBEDDING_PROVIDER}")