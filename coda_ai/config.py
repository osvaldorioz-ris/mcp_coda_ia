"""
config.py — configuración central leída de variables de entorno.
"""
import os
import json
from pathlib import Path
from urllib.parse import quote_plus


# ── Base de datos ──────────────────────────────────────────────────────────────
DB_HOST:     str = os.environ.get("DB_HOST",     "psql-coda-dev-123.postgres.database.azure.com")
DB_PORT:     int = int(os.environ.get("DB_PORT", "5432"))
DB_USER:     str = os.environ.get("DB_USER",     "codaadmin")
DB_PASSWORD: str = os.environ.get("DB_PASSWORD", "0ByxzWh}Zw%eB81zWynNjJ7+qN5siH#n")
DB_NAME:     str = os.environ.get("DB_NAME",     "coda")
DB_POOL_MIN: int = int(os.environ.get("DB_POOL_MIN", "2"))
DB_POOL_MAX: int = int(os.environ.get("DB_POOL_MAX", "10"))


# DSN para asyncpg — password encodeado para soportar caracteres especiales
# como }, @, +, /, etc.
DB_DSN: str = (
    f"postgresql://{quote_plus(DB_USER)}:{quote_plus(DB_PASSWORD)}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# ── LLM ───────────────────────────────────────────────────────────────────────
LLM_BACKEND: str = os.environ.get("LLM_BACKEND", "litert")   # litert | azure_openai
MODEL_PATH:  str = os.environ.get(
    "GEMMA_MODEL_PATH",
    str(Path.home() / "models" / "gemma-4-E2B-it.litertlm"),
)
LLM_CACHE_DIR: str = "/tmp/litert-lm-cache"

# ── MCP ───────────────────────────────────────────────────────────────────────
MCP_TRANSPORT:     str = os.environ.get("MCP_TRANSPORT",     "stdio")  # stdio | sse
MCP_SERVER_HOST:   str = os.environ.get("MCP_SERVER_HOST",   "127.0.0.1")
MCP_SERVER_PORT:   int = int(os.environ.get("MCP_SERVER_PORT", "8001"))
SCHEMA_CACHE_TTL:  int = int(os.environ.get("SCHEMA_CACHE_TTL", "300"))  # segundos

# ── API ───────────────────────────────────────────────────────────────────────
API_HOST:    str = os.environ.get("API_HOST",  "0.0.0.0")
API_PORT:    int = int(os.environ.get("API_PORT", "8000"))
API_RELOAD:  bool = os.environ.get("API_RELOAD", "true").lower() == "true"
API_WORKERS: int = int(os.environ.get("API_WORKERS", "1"))

# ── Prompts desde config.json ──────────────────────────────────────────────────
_CONFIG_PATH = Path(__file__).parent.parent / "config.json"

def load_prompts() -> dict:
    if not _CONFIG_PATH.exists():
        raise FileNotFoundError(f"config.json no encontrado en {_CONFIG_PATH}")
    with open(_CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)

# ── Tablas permitidas para operaciones de escritura ────────────────────────────
WRITABLE_TABLES: set[str] = {
    "agreements",
    "agreement_status_log",
    "kpis",
    "kpi_value_history",
    "projects",
    "meeting_participants",
    "notifications",
    "objectives",
    "objective_kpi",
}