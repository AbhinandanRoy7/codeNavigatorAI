import os
import numpy as np

_genai_client = None


class LocalEmbedder:
    def __init__(self, dim: int = 512):
        self.dim = dim

    def encode(self, texts):
        single = False
        if isinstance(texts, str):
            texts = [texts]
            single = True
        out = []
        import re
        for t in texts:
            arr = np.zeros(self.dim, dtype=float)
            tokens = re.findall(r"\w+", t.lower())
            for tk in tokens:
                idx = abs(hash(tk)) % self.dim
                arr[idx] += 1.0
            norm = np.linalg.norm(arr)
            if norm > 0:
                arr = arr / norm
            out.append(arr)
        if single:
            return out[0]
        return out


class GenAIEmbedder:
    def __init__(self):
        from google import genai
        self.client = genai.Client()

    def encode(self, texts):
        single = False
        if isinstance(texts, str):
            texts = [texts]
            single = True

        # Try Gemini first, but fall back to LocalEmbedder on error (quota, etc.)
        embeddings = []
        batch_size = 100
        try:
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                result = self.client.models.embed_content(
                    model="gemini-embedding-001",
                    contents=batch,
                )
                for emb in result.embeddings:
                    vals = getattr(emb, 'values', None)
                    if vals is None and isinstance(emb, dict):
                        vals = emb.get('values')
                    embeddings.append(np.array(vals, dtype=float))
        except Exception:
            # fallback to local embeddings
            local = LocalEmbedder()
            return local.encode(texts)

        if single:
            return embeddings[0]
        return embeddings


def get_embedding_model():
    global _genai_client
    if os.getenv('GEMINI_API_KEY'):
        try:
            if _genai_client is None:
                _genai_client = GenAIEmbedder()
            return _genai_client
        except Exception:
            # If genai client cannot be initialized, fall back to local
            return LocalEmbedder()
    # Fallback to sentence-transformers if available, otherwise use local
    try:
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer('all-MiniLM-L6-v2')
        return model
    except Exception:
        return LocalEmbedder()
