import sys
from pathlib import Path

from app.ingest import ingest_file

if len(sys.argv) < 2:
    print("Usage: python scripts/ingest_cli.py path\\to\\file.pdf")
    raise SystemExit(1)

path = Path(sys.argv[1])
if not path.exists():
    raise SystemExit(f"File not found: {path}")

n = ingest_file(path)
print(f"Ingested {n} chunks from {path.name}")