from pathlib import Path

from app.chunking import chunk_text
from app.extract import extract_pdf_pages

pdfs = list(Path("data/sample_docs").glob("*.pdf"))
if not pdfs:
    raise SystemExit("Put a PDF in data/sample_docs first")
pdf = pdfs[0]
pages = extract_pdf_pages(pdf)
chunks = chunk_text(pdf.name, pages)
print(f"File: {pdf.name}")
print(f"Pages with text: {len(pages)}")
print(f"Chunks: {len(chunks)}")
print(f"First chunk id: {chunks[0]['chunk_id']}")
print(f"First chunk preview: {chunks[0]['content'][:200]}")