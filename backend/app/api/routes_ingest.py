import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
import pdfplumber

from ..models.schemas import IngestTextRequest, IngestResponse
from ..core import config
from ..rag.chunking import chunk_text
from ..rag import embedder, store

router = APIRouter(prefix="/ingest", tags=["ingest"])

@router.post("/text", response_model=IngestResponse)
def ingest_text(payload: IngestTextRequest):
    chunks = chunk_text(payload.text, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
    if not chunks:
        raise HTTPException(status_code=400, detail="No text to ingest.")

    vecs = embedder.embed(chunks)

    metadatas = []
    for i, ch in enumerate(chunks):
        metadatas.append({
            "doc_id": payload.doc_id,
            "source": payload.source,
            "page": None,
            "chunk_id": i,
            "text": ch
        })

    store.add(vecs, metadatas)
    return IngestResponse(doc_id=payload.doc_id, chunks_added=len(chunks))


@router.post("/upload", response_model=IngestResponse)
async def ingest_upload(file: UploadFile = File(...), doc_id: str | None = None, source: str | None = None):
    """
    Upload a .pdf or .txt and ingest it.
    - For PDF: extracts per page and stores page-level metadata.
    - For TXT: ingests entire file.
    """
    filename = file.filename or "uploaded"
    ext = os.path.splitext(filename)[1].lower()
    if ext not in [".pdf", ".txt"]:
        raise HTTPException(status_code=400, detail="Only .pdf and .txt are supported for now.")

    os.makedirs(config.RAW_DIR, exist_ok=True)
    saved_name = f"{uuid.uuid4().hex}_{filename}"
    saved_path = os.path.join(config.RAW_DIR, saved_name)

    content = await file.read()
    with open(saved_path, "wb") as f:
        f.write(content)

    _doc_id = doc_id or os.path.splitext(filename)[0]
    _source = source or filename

    chunks_all = []
    metas_all = []

    if ext == ".txt":
        text = content.decode("utf-8", errors="ignore")
        chunks = chunk_text(text, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
        for i, ch in enumerate(chunks):
            chunks_all.append(ch)
            metas_all.append({
                "doc_id": _doc_id,
                "source": _source,
                "page": None,
                "chunk_id": i,
                "text": ch
            })

    if ext == ".pdf":
        # per-page extraction for real citations
        with pdfplumber.open(saved_path) as pdf:
            chunk_id = 0
            for page_idx, page in enumerate(pdf.pages, start=1):
                page_text = (page.extract_text() or "").strip()
                if not page_text:
                    continue
                chunks = chunk_text(page_text, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
                for ch in chunks:
                    chunks_all.append(ch)
                    metas_all.append({
                        "doc_id": _doc_id,
                        "source": _source,
                        "page": page_idx,
                        "chunk_id": chunk_id,
                        "text": ch
                    })
                    chunk_id += 1

    if not chunks_all:
        raise HTTPException(status_code=400, detail="No extractable text found in file.")

    vecs = embedder.embed(chunks_all)
    store.add(vecs, metas_all)

    return IngestResponse(doc_id=_doc_id, chunks_added=len(chunks_all))

@router.post("/text", response_model=IngestResponse)
def ingest_text(payload: IngestTextRequest):
    chunks = chunk_text(payload.text, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
    if not chunks:
        raise HTTPException(status_code=400, detail="No text to ingest.")

    vecs = embedder.embed(chunks)

    metadatas = []
    for i, ch in enumerate(chunks):
        metadatas.append({
            "doc_id": payload.doc_id,
            "source": payload.source,
            "page": None,
            "chunk_id": i,
            "text": ch
        })

    store.add(vecs, metadatas)
    return IngestResponse(doc_id=payload.doc_id, chunks_added=len(chunks))


@router.post("/upload", response_model=IngestResponse)
async def ingest_upload(file: UploadFile = File(...), doc_id: str | None = None, source: str | None = None):
    """
    Upload a .pdf or .txt and ingest it.
    - For PDF: extracts per page and stores page-level metadata.
    - For TXT: ingests entire file.
    """
    filename = file.filename or "uploaded"
    ext = os.path.splitext(filename)[1].lower()
    if ext not in [".pdf", ".txt"]:
        raise HTTPException(status_code=400, detail="Only .pdf and .txt are supported for now.")

    os.makedirs(config.RAW_DIR, exist_ok=True)
    saved_name = f"{uuid.uuid4().hex}_{filename}"
    saved_path = os.path.join(config.RAW_DIR, saved_name)

    content = await file.read()
    with open(saved_path, "wb") as f:
        f.write(content)

    _doc_id = doc_id or os.path.splitext(filename)[0]
    _source = source or filename

    chunks_all = []
    metas_all = []

    if ext == ".txt":
        text = content.decode("utf-8", errors="ignore")
        chunks = chunk_text(text, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
        for i, ch in enumerate(chunks):
            chunks_all.append(ch)
            metas_all.append({
                "doc_id": _doc_id,
                "source": _source,
                "page": None,
                "chunk_id": i,
                "text": ch
            })

    if ext == ".pdf":
        # per-page extraction for real citations
        with pdfplumber.open(saved_path) as pdf:
            chunk_id = 0
            for page_idx, page in enumerate(pdf.pages, start=1):
                page_text = (page.extract_text() or "").strip()
                if not page_text:
                    continue
                chunks = chunk_text(page_text, config.MAX_CHUNK_CHARS, config.CHUNK_OVERLAP_CHARS)
                for ch in chunks:
                    chunks_all.append(ch)
                    metas_all.append({
                        "doc_id": _doc_id,
                        "source": _source,
                        "page": page_idx,
                        "chunk_id": chunk_id,
                        "text": ch
                    })
                    chunk_id += 1

    if not chunks_all:
        raise HTTPException(status_code=400, detail="No extractable text found in file.")

    vecs = embedder.embed(chunks_all)
    store.add(vecs, metas_all)

    return IngestResponse(doc_id=_doc_id, chunks_added=len(chunks_all))
