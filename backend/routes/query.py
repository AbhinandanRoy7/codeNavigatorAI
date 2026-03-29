from fastapi import APIRouter, Query
from pydantic import BaseModel
from backend.services.embedding import get_embedding_model
from backend.db.vector_store import VectorStore
from backend.services.llm import answer_with_llm

router = APIRouter()


class QueryRequest(BaseModel):
    query: str
    top_k: int = 5


@router.post("/")
def query(req: QueryRequest):
    model = get_embedding_model()
    q_emb = model.encode(req.query)
    vs = VectorStore.get_instance()
    hits = vs.search(q_emb, top_k=req.top_k)
    if not hits:
        return {"answer": "No relevant code found", "hits": []}
    context = "\n\n".join([f'File: {h["metadata"].get("file", "unknown")}\n{h["content"]}' for h in hits])
    answer = answer_with_llm(req.query, context)
    return {"answer": answer, "hits": hits}


@router.get('/file')
def get_file(path: str = Query(..., description='File path as returned in chunk metadata')):
    """Return concatenated chunks for a given file path from the in-memory vector store."""
    vs = VectorStore.get_instance()
    parts = []
    for meta, content in zip(vs.metadatas, vs.contents):
        if meta.get('file') == path:
            start = meta.get('start_line') or 0
            parts.append((start, content))
    if not parts:
        return {"file": path, "content": "", "chunks": 0}
    parts.sort(key=lambda x: x[0])
    content = "\n\n".join(p[1] for p in parts)
    return {"file": path, "content": content, "chunks": len(parts)}
