from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import APP_NAME
from .core.logging import setup_logging

from .api.routes_ingest import router as ingest_router
from .api.routes_chat import router as chat_router
from .api.routes_admin import router as admin_router
from .api.routes_metrics import router as metrics_router
from .api.routes_auth import router as auth_router
from .api.routes_admin_panel import router as admin_panel_router

# --------------------------------------------------
# Logging
# --------------------------------------------------
setup_logging()

# --------------------------------------------------
# App
# --------------------------------------------------
app = FastAPI(title=APP_NAME)

# --------------------------------------------------
# CORS (MUST MATCH FRONTEND PORT)
# If your frontend is on http://localhost:5601, it MUST be here.
# --------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5601",
        "http://localhost:5601",
        "http://127.0.0.1:5600",
        "http://localhost:5600",
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Routers
# --------------------------------------------------
app.include_router(auth_router)
app.include_router(ingest_router)
app.include_router(chat_router)
app.include_router(admin_router)
app.include_router(metrics_router)
app.include_router(admin_panel_router)

# --------------------------------------------------
# Health & Debug
# --------------------------------------------------
@app.get("/")
def home():
    return {
        "message": "Enterprise Knowledge Copilot API is running",
        "docs": "/docs",
        "health": "/health",
        "auth_login": "/auth/login",
        "admin_reset": "/admin/reset",
    }

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/version")
def version():
    return {"app": APP_NAME, "status": "running"}
