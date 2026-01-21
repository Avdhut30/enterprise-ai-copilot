from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..core import config
from ..core.auth import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    if payload.username != config.ADMIN_USER or payload.password != config.ADMIN_PASS:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(sub=payload.username)
    return LoginResponse(access_token=token)
