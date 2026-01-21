import os
import shutil
from fastapi import APIRouter, Header, HTTPException
from ..core import config

from fastapi import Depends
from ..core.auth import require_admin
router = APIRouter(prefix="/admin", tags=["admin"])
dependencies = [Depends(require_admin)] 


@router.post("/reset")
def reset_db(x_admin_token: str = Header(default="")):
    # Optional protection: if ADMIN_TOKEN is set, require it.
    if config.ADMIN_TOKEN and x_admin_token != config.ADMIN_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid admin token")

    index_dir = config.INDEX_DIR

    if os.path.exists(index_dir):
        shutil.rmtree(index_dir)

    os.makedirs(index_dir, exist_ok=True)
    return {"status": "ok", "message": "Index reset. Re-ingest documents now."}
