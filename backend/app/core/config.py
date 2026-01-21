import os
from dotenv import load_dotenv

load_dotenv()

APP_NAME = os.getenv("APP_NAME", "Enterprise Knowledge Copilot")
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
DATA_DIR = os.getenv("DATA_DIR", "app/data")
INDEX_DIR = os.path.join(DATA_DIR, "index")
RAW_DIR = os.path.join(DATA_DIR, "raw")

TOP_K = int(os.getenv("TOP_K", "3"))
MAX_CHUNK_CHARS = int(os.getenv("MAX_CHUNK_CHARS", "900"))
CHUNK_OVERLAP_CHARS = int(os.getenv("CHUNK_OVERLAP_CHARS", "180"))

MIN_SCORE = float(os.getenv("MIN_SCORE", "0.25"))

# ✅ Dev/prod behavior + auto-repair
DEV_MODE = os.getenv("DEV_MODE", "true").lower() == "true"
AUTO_REPAIR_INDEX = os.getenv("AUTO_REPAIR_INDEX", "true").lower() == "true"
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "")  # optional legacy protection

# ✅ Admin credentials
ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS = os.getenv("ADMIN_PASS", "password")  # change in production

# ✅ JWT settings (support both JWT_SECRET_KEY and JWT_SECRET)
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or os.getenv("JWT_SECRET") or "change_me_super_secret"
JWT_SECRET = JWT_SECRET_KEY  # ✅ backward-compatible alias

JWT_ALG = os.getenv("JWT_ALG", "HS256")
JWT_EXPIRE_MIN = int(os.getenv("JWT_EXPIRE_MIN", "1440"))  # 1 day default
