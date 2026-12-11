from fastapi import FastAPI, UploadFile, File
from pathlib import Path
import tempfile

from app.ask import ask as run_ask
from app.ingest import ingest_file
from app.schemas import AskRequest, AskResponse, SourceOut

app = FastAPI(title="rag-document-intelligence")


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ask", response_model=AskResponse)
def ask_endpoint(body: AskRequest):
    result = run_ask(body.question)
    return AskResponse(
        answer=result["answer"],
        refused=result["refused"],
        sources=[SourceOut(**s) for s in result["sources"]],
    )


@app.post("/ingest")
async def ingest_endpoint(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".txt"}:
        return {"error": "pdf or txt only"}
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await file.read())
        path = Path(tmp.name)
    try:
        n = ingest_file(path)
    finally:
        path.unlink(missing_ok=True)
    return {"chunks": n, "filename": file.filename}