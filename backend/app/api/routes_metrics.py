import os
import json
from fastapi import APIRouter
from ..core import config

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/index")
def index_stats():
    index_dir = config.INDEX_DIR
    index_path = os.path.join(index_dir, "faiss.index")
    meta_path = os.path.join(index_dir, "meta.jsonl")

    meta_count = 0
    if os.path.exists(meta_path):
        with open(meta_path, "r", encoding="utf-8") as f:
            meta_count = sum(1 for _ in f)

    return {
        "index_dir": index_dir,
        "has_index_file": os.path.exists(index_path),
        "has_meta_file": os.path.exists(meta_path),
        "meta_rows": meta_count,
    }


@router.get("/eval/latest")
def eval_latest():
    path = "eval/history.jsonl"
    if not os.path.exists(path):
        return {"ok": False, "message": "No eval history found. Run eval first."}

    last = None
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                last = line

    if not last:
        return {"ok": False, "message": "Eval history file is empty."}

    return {"ok": True, "latest": json.loads(last)}
