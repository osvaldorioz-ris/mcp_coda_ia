"""
adapters/mcp/server.py — servidor MCP con FastMCP + Streamable HTTP.
host y port se pasan al constructor de FastMCP, no a run().
"""
import json
import logging
import time
from typing import Optional

from mcp.server.fastmcp import FastMCP

from coda_ai.adapters.database.pg_repository import AsyncpgRepository
from coda_ai.domain.services import SchemaFormatter
from coda_ai.config import (
    SCHEMA_CACHE_TTL, MCP_SERVER_HOST, MCP_SERVER_PORT,
)

logger = logging.getLogger(__name__)

# Estado global del servidor
_db: Optional[AsyncpgRepository] = None
_formatter = SchemaFormatter()
_schema_cache: Optional[str] = None
_schema_cached_at: float = 0.0


async def get_db() -> AsyncpgRepository:
    global _db
    if _db is None:
        _db = AsyncpgRepository()
        await _db.connect()
        logger.info("MCP Server: pool PostgreSQL conectado")
    return _db


def build_mcp_server() -> FastMCP:
    """
    Construye y devuelve la instancia FastMCP con host y port
    configurados en el constructor — compatible con mcp >= 1.0.
    """
    mcp = FastMCP(
        "coda-sql-server",
        host=MCP_SERVER_HOST,
        port=MCP_SERVER_PORT,
        instructions=(
            "Servidor MCP de CODA. Provee acceso de solo lectura a PostgreSQL. "
            "Usa get_coda_schema primero para conocer las tablas disponibles."
        ),
    )

    @mcp.tool()
    async def get_coda_schema() -> str:
        """
        Obtiene el schema curado de la base de datos CODA.
        Incluye tablas de reuniones, acuerdos, proyectos, KPIs,
        objetivos y usuarios. Llama esta herramienta primero.
        """
        global _schema_cache, _schema_cached_at
        now = time.time()
        if _schema_cache and (now - _schema_cached_at) < SCHEMA_CACHE_TTL:
            logger.debug("MCP: schema servido desde cache")
            return _schema_cache
        try:
            import asyncio
            db = await get_db()

            # Obtener columnas y relaciones FK en paralelo
            raw, relations = await asyncio.gather(
                db.get_schema_raw(),
                db.get_schema_relations(),
            )

            schema      = _formatter.filter_relevant(raw)
            schema_text = _formatter.format_for_llm(schema)

            # Agregar relaciones FK al contexto
            rel_text = _formatter.format_relations(relations, schema)
            if rel_text:
                schema_text += "\n" + rel_text

            _schema_cache     = schema_text
            _schema_cached_at = now
            logger.info(
                f"MCP: schema cargado — {len(schema.tables)} tablas, "
                f"{len(relations)} relaciones FK"
            )
            return _schema_cache
        except Exception as e:
            logger.exception("MCP: error obteniendo schema")
            return json.dumps({"error": f"Error al obtener schema: {e}"})

    @mcp.tool()
    async def read_query(query: str) -> str:
        """
        Ejecuta una consulta SELECT en PostgreSQL y devuelve
        los resultados como JSON. Solo permite SELECT.

        Args:
            query: Consulta SQL SELECT válida a ejecutar.
        """
        if not query.strip():
            return json.dumps({"error": "La query no puede estar vacía"})
        try:
            db   = await get_db()
            rows = await db.read_query(query)
            logger.info(f"MCP: query ejecutada — {len(rows)} filas")
            return json.dumps(rows, default=str, ensure_ascii=False)
        except ValueError as e:
            logger.warning(f"MCP: query rechazada — {e}")
            return json.dumps({"error": str(e)})
        except Exception as e:
            logger.exception(f"MCP: error en query: {query[:100]}")
            return json.dumps({"error": f"Error en query: {e}"})

    return mcp