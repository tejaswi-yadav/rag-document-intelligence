def chunk_text(
    filename: str,
    pages: list[tuple[int, str]],
    max_chars: int = 1200,
    overlap: int = 150,
) -> list[dict]:
    chunks: list[dict] = []
    for page_number, text in pages:
        start = 0
        index = 0
        while start < len(text):
            end = min(start + max_chars, len(text))
            piece = text[start:end].strip()
            if piece:
                chunk_id = f"{filename}_p{page_number}_c{index}"
                chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "page_number": page_number,
                        "content": piece,
                    }
                )
                index += 1
            if end >= len(text):
                break
            start = end - overlap
    return chunks