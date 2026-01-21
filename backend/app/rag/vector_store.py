import os
import json
import uuid
import threading
from typing import Any, Dict, List, Tuple

import numpy as np
import faiss

from ..core import config


class FaissStore:
    """
    FAISS vector store with metadata persistence.
    - Stores vectors in faiss.index
    - Stores metadata in meta.jsonl (one json per vector row)
    """

    def __init__(self, index_dir: str, dim: int):
        self.index_dir = index_dir
        self.index_path = os.path.join(index_dir, "faiss.index")
        self.meta_path = os.path.join(index_dir, "meta.jsonl")

        os.makedirs(index_dir, exist_ok=True)

        self.dim = dim
        self._lock = threading.Lock()

        self.index = self._load_or_create_index(dim)
        self._meta = self._load_meta()

        # ✅ Auto-repair + dev-mode ignore corrupted index
        if self.index.ntotal != len(self._meta):
            msg = (
                f"FAISS index/meta mismatch: index.ntotal={self.index.ntotal} "
                f"but meta={len(self._meta)}."
            )

            # DEV_MODE + AUTO_REPAIR_INDEX => delete broken files and start fresh
            if config.DEV_MODE and config.AUTO_REPAIR_INDEX:
                print(f"[WARN] {msg} Auto-repair enabled -> resetting index files. Re-ingest required.")
                self._reset_index_files()
                self.index = self._load_or_create_index(dim)
                self._meta = self._load_meta()
            else:
                # Prod strict behavior
                raise RuntimeError(msg + " Delete app/data/index and re-ingest.")

    def _reset_index_files(self):
        # Deletes ONLY index and meta (safe)
        if os.path.exists(self.index_path):
            os.remove(self.index_path)
        if os.path.exists(self.meta_path):
            os.remove(self.meta_path)

    def _load_or_create_index(self, dim: int):
        if os.path.exists(self.index_path):
            return faiss.read_index(self.index_path)

        # cosine similarity with normalized vectors => inner product
        return faiss.IndexFlatIP(dim)

    def _load_meta(self) -> List[Dict[str, Any]]:
        meta: List[Dict[str, Any]] = []
        if os.path.exists(self.meta_path):
            with open(self.meta_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    meta.append(json.loads(line))
        return meta

    def add(self, vectors: np.ndarray, metadatas: List[Dict[str, Any]]) -> int:
        """
        Add vectors + metadata.
        Returns number of added vectors.
        """
        if len(metadatas) == 0:
            return 0

        if vectors.ndim != 2 or vectors.shape[1] != self.dim:
            raise ValueError(f"vectors must be shape (N, {self.dim}), got {vectors.shape}")

        if vectors.shape[0] != len(metadatas):
            raise ValueError("vectors count and metadatas count must match")

        # Ensure float32 for FAISS
        vectors = np.asarray(vectors, dtype="float32")

        with self._lock:
            start_id = len(self._meta)

            self.index.add(vectors)

            with open(self.meta_path, "a", encoding="utf-8") as f:
                for i, m in enumerate(metadatas):
                    row_id = start_id + i
                    m2 = dict(m)
                    m2["row_id"] = row_id
                    m2["chunk_uid"] = m2.get("chunk_uid", str(uuid.uuid4()))
                    self._meta.append(m2)
                    f.write(json.dumps(m2, ensure_ascii=False) + "\n")

            faiss.write_index(self.index, self.index_path)

        return vectors.shape[0]

    def search(self, query_vec: np.ndarray, top_k: int) -> List[Tuple[float, Dict[str, Any]]]:
        """
        Returns list of (score, metadata) sorted by score desc (FAISS already does this).
        """
        if top_k <= 0:
            return []

        # If nothing indexed
        if self.index.ntotal == 0:
            return []

        q = np.asarray(query_vec, dtype="float32")
        if q.ndim == 1:
            q = q.reshape(1, -1)

        if q.shape[1] != self.dim:
            raise ValueError(f"query_vec dim must be {self.dim}, got {q.shape[1]}")

        with self._lock:
            scores, idxs = self.index.search(q, top_k)

        out: List[Tuple[float, Dict[str, Any]]] = []
        for score, idx in zip(scores[0].tolist(), idxs[0].tolist()):
            if idx == -1:
                continue
            # Guard: idx might exceed meta length if something is off
            if idx >= len(self._meta):
                continue
            out.append((float(score), self._meta[idx]))

        return out
