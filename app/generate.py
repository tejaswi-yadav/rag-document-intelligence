import httpx

from app.config import CHAT_MODEL, CHAT_PROVIDER, OLLAMA_HOST, REFUSAL_TEXT


def _chat_ollama(system: str, user: str) -> str:
    resp = httpx.post(
        f"{OLLAMA_HOST.rstrip('/')}/api/chat",
        json={
            "model": CHAT_MODEL,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
        },
        timeout=180.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["message"]["content"].strip()


def build_context_block(sources: list[dict]) -> str:
    parts = []
    for s in sources:
        parts.append(
            f"[{s['chunk_id']} page {s['page_number']}]\n{s['text']}"
        )
    return "\n\n".join(parts)


def answer_from_sources(question: str, sources: list[dict]) -> str:
    if not sources:
        return REFUSAL_TEXT

    context = build_context_block(sources)
    system = (
        "Answer using ONLY the context below. "
        f"If the context does not contain the answer, reply with exactly: {REFUSAL_TEXT} "
        "When you state a fact, mention the chunk_id and page in parentheses."
    )
    user = f"Context:\n{context}\n\nQuestion: {question}"
    if CHAT_PROVIDER != "ollama":
        raise ValueError(f"Unsupported CHAT_PROVIDER: {CHAT_PROVIDER}")
    return _chat_ollama(system, user)