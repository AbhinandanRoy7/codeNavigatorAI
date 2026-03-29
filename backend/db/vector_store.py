import os
import pickle
from pathlib import Path

import numpy as np

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False


class VectorStore:
    _instance = None

    def __init__(self, storage_dir: str = None):
        if storage_dir is None:
            storage_dir = Path(__file__).resolve().parents[2] / 'data'
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = self.storage_dir / 'faiss.index'
        self.meta_path = self.storage_dir / 'metadatas.pkl'
        self.content_path = self.storage_dir / 'contents.pkl'
        self.dim = 0
        self.metadatas = []
        self.contents = []
        self.index = None
        self.vectors = []
        self._load_from_disk()

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = VectorStore()
        return cls._instance

    def _load_from_disk(self):
        if self.index_path.exists() and self.meta_path.exists() and self.content_path.exists():
            if FAISS_AVAILABLE:
                try:
                    self.index = faiss.read_index(str(self.index_path))
                    self.dim = self.index.d
                    with open(self.meta_path, 'rb') as f:
                        self.metadatas = pickle.load(f)
                    with open(self.content_path, 'rb') as f:
                        self.contents = pickle.load(f)
                except Exception:
                    self.index = None
                    self.metadatas = []
                    self.contents = []
                    self.dim = 0
            else:
                self.index = None
                self.metadatas = []
                self.contents = []
                self.dim = 0

    def add(self, chunks, embeddings):
        if not chunks or not embeddings:
            return

        vectors = []
        for e in embeddings:
            arr = np.array(e, dtype=float)
            if arr.ndim != 1:
                arr = arr.reshape(-1)
            norm = np.linalg.norm(arr)
            if norm > 0:
                arr = arr / norm
            vectors.append(arr)

        if self.index is None and FAISS_AVAILABLE:
            self.dim = vectors[0].shape[0]
            self.index = faiss.IndexFlatIP(self.dim)

        if self.index is not None:
            if any(v.shape[0] != self.dim for v in vectors):
                raise ValueError('Embedding dimensions do not match existing index')
            arr = np.vstack(vectors).astype('float32')
            self.index.add(arr)
        else:
            self.vectors.extend(vectors)

        for c in chunks:
            self.metadatas.append(c.get('metadata', {}))
            self.contents.append(c.get('content', ''))

    def save(self):
        if FAISS_AVAILABLE and self.index is not None:
            faiss.write_index(self.index, str(self.index_path))
        with open(self.meta_path, 'wb') as f:
            pickle.dump(self.metadatas, f)
        with open(self.content_path, 'wb') as f:
            pickle.dump(self.contents, f)

    def search(self, q_emb, top_k=5):
        q = np.array(q_emb, dtype=float)
        if q.ndim != 1:
            q = q.reshape(-1)
        qnorm = np.linalg.norm(q)
        if qnorm > 0:
            q = q / qnorm

        if self.index is not None:
            q_arr = np.expand_dims(q.astype('float32'), 0)
            D, I = self.index.search(q_arr, top_k)
            results = []
            for score, idx in zip(D[0], I[0]):
                if idx < len(self.metadatas):
                    results.append({
                        'score': float(score),
                        'metadata': self.metadatas[idx],
                        'content': self.contents[idx]
                    })
            return results

        if len(self.vectors) == 0:
            return []

        M = np.stack(self.vectors)
        scores = M.dot(q)
        idxs = np.argsort(-scores)[:top_k]
        results = []
        for idx in idxs:
            results.append({
                'score': float(scores[idx]),
                'metadata': self.metadatas[idx],
                'content': self.contents[idx]
            })
        return results
