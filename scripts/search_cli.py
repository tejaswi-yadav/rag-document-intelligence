import sys

from app.retrieve import search_chunks

if len(sys.argv) > 1:
    question = " ".join(sys.argv[1:])
else:
    question = input("Question: ")

hits = search_chunks(question, top_k=5)
if not hits:
    print("No chunks in database. Run ingest_cli first.")
    raise SystemExit(0)

for i, hit in enumerate(hits, 1):
    print(f"\n--- hit {i} score={hit['score']:.3f} ---")
    print(f"{hit['chunk_id']}  page {hit['page_number']}  ({hit['document_name']})")
    print(hit["text"][:500])