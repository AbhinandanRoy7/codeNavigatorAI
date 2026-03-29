from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from backend.services.github_loader import fetch_repo_files
from backend.services.chunking import chunk_code
from backend.services.embedding import get_embedding_model
from backend.db.vector_store import VectorStore

router = APIRouter()


class IngestRequest(BaseModel):
    repo_url: str
    max_chunks: int = 200


@router.post("/")
def ingest(req: IngestRequest):
    files = fetch_repo_files(req.repo_url)
    if not files:
        raise HTTPException(status_code=400, detail="Failed to fetch files from repo")
    chunks = []
    for path, content in files.items():
        chunks.extend(chunk_code(content, path))
    if not chunks:
        return {"status": "no_chunks_found", "chunks": 0}

    # Limit number of chunks for demo to control cost/time
    if req.max_chunks and len(chunks) > req.max_chunks:
        chunks = chunks[: req.max_chunks]

    model = get_embedding_model()
    # Batch embed texts
    texts = [c["content"] for c in chunks]
    embeddings = model.encode(texts)
    vs = VectorStore.get_instance()
    vs.add(chunks, embeddings)
    try:
        vs.save()
    except Exception:
        pass
    return {"status": "indexed", "chunks": len(chunks)}
