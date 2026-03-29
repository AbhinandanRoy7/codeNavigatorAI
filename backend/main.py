from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routes.ingest import router as ingest_router
from backend.routes.query import router as query_router
from backend.db.vector_store import VectorStore

app = FastAPI(title="CodeNavigator AI - Backend")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(ingest_router, prefix="/ingest")
app.include_router(query_router, prefix="/query")


@app.on_event("startup")
def startup_event():
    VectorStore.get_instance()
