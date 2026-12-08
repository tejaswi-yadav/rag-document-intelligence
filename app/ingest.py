from pathlib import Path

from app.chunking import chunk_text
from app.db import get_conn
from app.embeddings import embed_texts
from app.extract import extract_pdf_pages, extract_txt


def ingest_file(path: Path) -> int:
    path = path.resolve()
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        pages = extract_pdf_pages(path)
    elif suffix == ".txt":
        pages = extract_txt(path)
    else:
        raise ValueError(f"Unsupported file: {path}")

    if not pages:
        return 0

    chunks = chunk_text(path.name, pages)
    vectors = embed_texts([c["content"] for c in chunks])

    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO documents (filename)
                VALUES (%s)
                ON CONFLICT (filename) DO UPDATE SET filename = EXCLUDED.filename
                RETURNING id
                """,
                (path.name,),
            )
            document_id = cur.fetchone()[0]
            cur.execute("DELETE FROM chunks WHERE document_id = %s", (document_id,))

            for c, emb in zip(chunks, vectors):
                cur.execute(
                    """
                    INSERT INTO chunks (document_id, chunk_id, page_number, content, embedding)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (document_id, c["chunk_id"], c["page_number"], c["content"], emb),
                )
        conn.commit()

    return len(chunks)