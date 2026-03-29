# CodeNavigator AI — MVP

A minimal code search assistant for GitHub repositories.

CodeNavigator AI ingests a public GitHub repo, breaks source files into searchable chunks, embeds them with a vector model, stores the vectors in FAISS, and answers developer questions using retrieval-augmented generation.

## Features
- Index public GitHub repositories by URL
- Chunk code files with syntax-aware splitting
- Generate embeddings using Google Gemini or a local fallback
- Persist embeddings with FAISS for fast restart recovery
- Query indexed repos with natural language
- Browse retrieved snippets and view full file contents in the browser
- Copy file source with a single click

## Repository structure
- `backend/` — API server, ingestion, query handling, vector store
- `backend/routes/ingest.py` — repo ingestion endpoint
- `backend/routes/query.py` — question answering endpoint
- `backend/services/` — GitHub loader, chunking, embeddings, LLM generation
- `backend/db/vector_store.py` — FAISS-backed vector store implementation
- `frontend/index.html` — static UI for repo indexing and chat-style queries
- `data/` — persisted FAISS index and metadata files
- `requirements.txt` — Python dependencies

## Requirements
- Python 3.11+
- Windows/macOS/Linux
- Network access for GitHub repo ingestion

## Setup
1. Create and activate a virtual environment.

Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the backend
```bash
uvicorn backend.main:app --reload
```

## Run the frontend
From the workspace root:
```bash
cd frontend
python -m http.server 3000
```
Open `http://localhost:3000` in the browser.

## Environment variables
- `GEMINI_API_KEY` — optional. Set this to a Google Gemini / AI Studio API key to enable embeddings and LLM responses.
- `GITHUB_TOKEN` — optional but recommended. Set this to a GitHub Personal Access Token to avoid rate limit issues when fetching repositories.

Example (PowerShell):
```powershell
$env:GEMINI_API_KEY = 'YOUR_GEMINI_KEY'
$env:GITHUB_TOKEN = 'ghp_...'
```

## How it works
1. POST `/ingest/` with `{"repo_url": "https://github.com/owner/repo"}`
2. The backend downloads the repo, extracts source files, chunks them, and creates embeddings
3. Vectors and metadata are saved to `data/faiss.index`, `data/metadatas.pkl`, and `data/contents.pkl`
4. POST `/query/` with `{"query": "Your question"}` to retrieve relevant code snippets and generate an answer
5. The frontend displays snippets and lets you open full files

## Notes
- This MVP is designed for public repositories.
- If no `GEMINI_API_KEY` is provided, the system can still index and search text, but LLM answer generation is limited.
- The current UI is a simple static page with a file viewer and copy button.

## TODO
- Add GitHub authentication and private repo support
- Improve chunking for more languages
- Add multi-repo indexing
- Add a richer frontend with conversation history
