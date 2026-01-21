import os
import json
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from ..core.auth import require_admin
from ..core import config

router = APIRouter(prefix="/admin", tags=["admin-panel"], dependencies=[Depends(require_admin)])

def _safe_file_size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except Exception:
        return 0

@router.get("/stats")
def stats() -> Dict[str, Any]:
    """
    Lightweight stats for admin UI.
    """
    index_path = os.path.join(config.INDEX_DIR, "faiss.index")
    meta_path = os.path.join(config.INDEX_DIR, "meta.jsonl")

    meta_count = 0
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    meta_count += 1

    return {
        "index_dir": config.INDEX_DIR,
        "meta_rows": meta_count,
        "faiss_index_bytes": _safe_file_size(index_path),
        "meta_bytes": _safe_file_size(meta_path),
    }

@router.get("/eval/history", response_model=List[Dict[str, Any]])
def eval_history(limit: int = 50) -> List[Dict[str, Any]]:
    """
    Returns last N runs from eval/history.jsonl
    """
    path = "eval/history.jsonl"
    if not os.path.exists(path):
        return []

    items: List[Dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                items.append(json.loads(line))
            except Exception:
                continue

    return items[-limit:]

@router.get("/eval/report")
def eval_report():
    """
    Downloads eval/report.json if exists.
    """
    path = "eval/report.json"
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="eval/report.json not found. Run eval first.")
    return FileResponse(path, media_type="application/json", filename="report.json")
