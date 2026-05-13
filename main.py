"""
main.py — entry point del microservicio FastAPI CODA AI.
Composición de raíz: ensambla adaptadores → use cases → API.

Requiere que el servidor MCP esté corriendo:
    python mcp_server.py   (en terminal separada o proceso separado)
"""
import logging
import os
import uvicorn
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from coda_ai.config import API_HOST, API_PORT, API_RELOAD, LLM_BACKEND, MCP_SERVER_HOST, MCP_SERVER_PORT
from coda_ai.adapters.database.pg_repository  import AsyncpgRepository
from coda_ai.adapters.mcp.client              import StreamableHTTPMCPClient


def _build_llm():
    """Instancia el adaptador LLM según LLM_BACKEND."""
    if LLM_BACKEND == "llamacpp_server":
        from coda_ai.adapters.llm.llamacpp_server_adapter import LlamaCppServerAdapter
        return LlamaCppServerAdapter()
    elif LLM_BACKEND == "litert_gpu":
        from coda_ai.adapters.llm.litert_gpu_adapter import LiteRTGPUAdapter
        return LiteRTGPUAdapter()
    elif LLM_BACKEND == "llamacpp":
        from coda_ai.adapters.llm.llamacpp_adapter import LlamaCppAdapter
        return LlamaCppAdapter()
    else:  # litert (default)
        from coda_ai.adapters.llm.litert_adapter import LiteRTAdapter
        return LiteRTAdapter()
from coda_ai.application.use_cases.query_agent     import QueryAgentService
from coda_ai.application.use_cases.coda_operations import CodaOperationsService
from coda_ai.adapters.api.router_query       import router as query_router
from coda_ai.adapters.api.router_operations  import router as ops_router
from coda_ai.adapters.api.router_health      import router as health_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # ── Arranque ──────────────────────────────────────────────────────────────
    logger.info("Iniciando CODA AI microservicio (FastAPI)...")

    # 1. Base de datos (para operaciones de escritura directas)
    logger.info("Conectando a PostgreSQL...")
    db = AsyncpgRepository()
    await db.connect()
    app.state.db = db

    # 2. MCP Client — conecta al servidor MCP en proceso separado
    mcp_url = f"http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}/mcp"
    logger.info(f"Conectando a MCP Server: {mcp_url}")
    mcp_client = StreamableHTTPMCPClient(server_url=mcp_url)
    app.state.mcp_client = mcp_client

    # Verificar que el MCP server está disponible
    tools = await mcp_client.list_tools()
    if tools:
        logger.info(f"MCP Server conectado — tools disponibles: {[t['name'] for t in tools]}")
    else:
        logger.warning("MCP Server no respondió — asegúrate de que mcp_server.py esté corriendo")

    # 3. LLM
    logger.info(f"Cargando LLM: {LLM_BACKEND}...")
    llm = _build_llm()
    app.state.llm = llm

    # 4. Use cases
    app.state.query_agent     = QueryAgentService(llm=llm, mcp=mcp_client)
    app.state.coda_operations = CodaOperationsService(db=db)

    logger.info("✓ CODA AI listo")
    yield

    # ── Shutdown ──────────────────────────────────────────────────────────────
    logger.info("Cerrando conexiones...")
    llm.close()
    await db.close()
    logger.info("✓ Shutdown completo")


# ── FastAPI app ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="CODA AI — SQL Agent + MCP",
    description=(
        "Microservicio de inteligencia artificial para CODA. "
        "Consultas en lenguaje natural, dashboards y operaciones "
        "sobre reuniones, acuerdos, proyectos, KPIs y objetivos.\n\n"
        "**Requiere:** servidor MCP corriendo en puerto 8001 (`python mcp_server.py`)"
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # En producción: restringir al dominio de CODA
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(query_router)
app.include_router(ops_router)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=API_RELOAD,
        workers=1,      # 1 worker — LiteRT-LM no es thread-safe
        log_level="info",
    )