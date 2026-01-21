from pydantic import BaseModel
from typing import List, Optional

class IngestTextRequest(BaseModel):
    doc_id: str
    source: str
    text: str

class IngestResponse(BaseModel):
    doc_id: str
    chunks_added: int

class ChatRequest(BaseModel):
    query: str

class Citation(BaseModel):
    doc_id: str
    source: str
    page: Optional[int] = None
    chunk_id: int
    chunk_uid: str
    score: float

class ChatResponse(BaseModel):
    answer: str
    citations: List[Citation]
