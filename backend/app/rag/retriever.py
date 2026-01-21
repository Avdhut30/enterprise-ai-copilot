from typing import List, Dict, Any
from .embeddings import Embedder
from .vector_store import FaissStore

class Retriever:
    def __init__(self, embedder: Embedder, store: FaissStore, top_k: int):
        self.embedder = embedder
        self.store = store
        self.top_k = top_k

    def retrieve(self, query: str) -> List[Dict[str, Any]]:
        qvec = self.embedder.embed([query])[0]
        hits = self.store.search(qvec, self.top_k)

        results = []
        for score, meta in hits:
            results.append({
                "score": score,
                "doc_id": meta.get("doc_id"),
                "source": meta.get("source"),
                "page": meta.get("page"),
                "chunk_id": meta.get("chunk_id"),
                "chunk_uid": meta.get("chunk_uid"),
                "text": meta.get("text", ""),
            })
        return results
