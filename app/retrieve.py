from app.db import get_conn
from app.embeddings import embed_texts


def search_chunks(question: str, top_k: int = 5) -> list[dict]:
    q_emb = embed_texts([question])[0]
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT d.filename, c.chunk_id, c.page_number, c.content,
                       1 - (c.embedding <=> %s::vector) AS score
                FROM chunks c
                JOIN documents d ON d.id = c.document_id
                ORDER BY c.embedding <=> %s::vector
                LIMIT %s
                """,
                (q_emb, q_emb, top_k),
            )
            rows = cur.fetchall()

    results = []
    for filename, chunk_id, page_number, content, score in rows:
        results.append(
            {
                "document_name": filename,
                "chunk_id": chunk_id,
                "page_number": page_number,
                "text": content,
                "score": float(score),
            }
        )
    return results