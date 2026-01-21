"""Global RAG singleton - shared across routes."""
from ..core import config
from ..rag.embeddings import Embedder
from ..rag.vector_store import FaissStore
from ..rag.retriever import Retriever

# Initialize once
embedder = Embedder(config.EMBED_MODEL)
_dim = embedder.embed(["hello"]).shape[1]
store = FaissStore(config.INDEX_DIR, _dim)
retriever = Retriever(embedder, store, config.TOP_K)
