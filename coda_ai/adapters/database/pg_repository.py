"""
adapters/database/pg_repository.py — repositorio PostgreSQL con asyncpg.
Implementa DatabasePort.
"""
import logging
from typing import Any, Optional

import asyncpg

from coda_ai.application.ports.outbound import DatabasePort
from coda_ai.config import DB_DSN, DB_POOL_MIN, DB_POOL_MAX

logger = logging.getLogger(__name__)


class AsyncpgRepository(DatabasePort):
    """Pool de conexiones asyncpg. Eficiente para FastAPI async."""

    def __init__(self):
        self._pool: Optional[asyncpg.Pool] = None

    async def connect(self) -> None:
        self._pool = await asyncpg.create_pool(
            dsn=DB_DSN,
            min_size=DB_POOL_MIN,
            max_size=DB_POOL_MAX,
            command_timeout=30,
        )
        logger.info(f"Pool asyncpg conectado: {DB_POOL_MIN}-{DB_POOL_MAX} conexiones")

    async def close(self) -> None:
        if self._pool:
            await self._pool.close()

    def _row_to_dict(self, row: asyncpg.Record) -> dict[str, Any]:
        return dict(row)

    async def execute(self, sql: str, *args) -> list[dict[str, Any]]:
        async with self._pool.acquire() as conn:
            rows = await conn.fetch(sql, *args)
            return [self._row_to_dict(r) for r in rows]

    async def execute_many(self, sql: str, args_list: list) -> int:
        async with self._pool.acquire() as conn:
            await conn.executemany(sql, args_list)
            return len(args_list)

    async def fetch_one(self, sql: str, *args) -> Optional[dict[str, Any]]:
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(sql, *args)
            return self._row_to_dict(row) if row else None

    # ── Métodos específicos para el servidor MCP ───────────────────────────────

    async def get_schema_raw(self) -> list[dict[str, Any]]:
        """Obtiene columnas de todas las tablas públicas."""
        return await self.execute(
            """
            SELECT
                c.table_name,
                c.column_name,
                c.data_type,
                c.is_nullable,
                c.column_default
            FROM information_schema.columns c
            WHERE c.table_schema = 'public'
            ORDER BY c.table_name, c.ordinal_position
            """
        )

    async def get_schema_relations(self) -> list[dict[str, Any]]:
        """
        Extrae todas las relaciones (foreign keys) entre tablas.
        Permite al LLM conocer cómo hacer JOINs correctamente.
        """
        return await self.execute(
            """
            SELECT
                tc.table_name        AS from_table,
                kcu.column_name      AS from_column,
                ccu.table_name       AS to_table,
                ccu.column_name      AS to_column,
                tc.constraint_name
            FROM information_schema.table_constraints   AS tc
            JOIN information_schema.key_column_usage    AS kcu
              ON tc.constraint_name = kcu.constraint_name
             AND tc.table_schema    = kcu.table_schema
            JOIN information_schema.constraint_column_usage AS ccu
              ON ccu.constraint_name = tc.constraint_name
             AND ccu.table_schema   = tc.table_schema
            WHERE tc.constraint_type = 'FOREIGN KEY'
              AND tc.table_schema    = 'public'
            ORDER BY tc.table_name, kcu.column_name
            """
        )

    async def read_query(self, sql: str) -> list[dict[str, Any]]:
        """Ejecuta un SELECT validado. Solo permite SELECT."""
        stripped = sql.strip().upper()
        if not stripped.startswith("SELECT"):
            raise ValueError("Solo se permiten consultas SELECT")
        # Protección adicional contra múltiples statements
        if ";" in sql.rstrip(";"):
            raise ValueError("No se permiten múltiples statements")
        return await self.execute(sql)