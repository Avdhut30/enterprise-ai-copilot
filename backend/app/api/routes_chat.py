from fastapi import APIRouter
from ..models.schemas import ChatRequest, ChatResponse, Citation
from ..rag import retriever
from ..rag.generator import local_llm_answer
from ..rag.injection_defense import filter_contexts
from ..core import config

router = APIRouter(prefix="/chat", tags=["chat"])

REFUSAL_MESSAGE = "I don't have enough information in the provided documents."


@router.post("", response_model=ChatResponse)
def chat(payload: ChatRequest):
    contexts = retriever.retrieve(payload.query)

    # ✅ Robust refusal logic:
    # refuse only if ALL retrieved chunks are below MIN_SCORE
    if not contexts or max(c["score"] for c in contexts) < config.MIN_SCORE:
        return ChatResponse(
            answer=REFUSAL_MESSAGE,
            citations=[
                Citation(
                    doc_id=c["doc_id"],
                    source=c["source"],
                    page=c.get("page"),
                    chunk_id=c["chunk_id"],
                    chunk_uid=c["chunk_uid"],
                    score=c["score"],
                )
                for c in contexts
            ],
        )

    # ✅ Prompt injection defense
    safe_contexts, flagged_contexts = filter_contexts(
        contexts,
        max_keep=config.TOP_K
    )

    # If everything got flagged → refuse safely
    if not safe_contexts:
        return ChatResponse(answer=REFUSAL_MESSAGE, citations=[])

    # ✅ Call local LLM (Ollama)
    answer = local_llm_answer(payload.query, safe_contexts)

    # If LLM failed / timed out → return graceful message WITHOUT citations
    if not answer or "LLM service" in answer or "taking too long" in answer:
        return ChatResponse(answer=answer, citations=[])

    # ✅ Return citations only for contexts actually used
    citations = [
        Citation(
            doc_id=c["doc_id"],
            source=c["source"],
            page=c.get("page"),
            chunk_id=c["chunk_id"],
            chunk_uid=c["chunk_uid"],
            score=c["score"],
        )
        for c in safe_contexts
    ]

    return ChatResponse(answer=answer, citations=citations)
