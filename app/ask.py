from app.config import MIN_RETRIEVAL_SCORE, REFUSAL_TEXT
from app.generate import answer_from_sources
from app.retrieve import search_chunks


def ask(question: str, top_k: int = 5) -> dict:
    hits = search_chunks(question, top_k=top_k)
    if not hits or hits[0]["score"] < MIN_RETRIEVAL_SCORE:
        return {
            "answer": REFUSAL_TEXT,
            "sources": [],
            "refused": True,
        }

    answer = answer_from_sources(question, hits)
    refused = REFUSAL_TEXT in answer or answer.strip() == REFUSAL_TEXT
    return {
        "answer": answer,
        "sources": hits,
        "refused": refused,
    }