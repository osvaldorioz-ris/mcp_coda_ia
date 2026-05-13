"""
application/ports/outbound.py — interfaces que la aplicación espera
de la infraestructura (driven ports).
"""
from abc import ABC, abstractmethod
from typing import Any, Callable, Optional

from coda_ai.domain.models import (
    CodaSchema, OperationResult, ToolResult,
)


class LLMPort(ABC):
    """Genera texto con un LLM."""

    @abstractmethod
    def chat(
        self,
        messages: list[dict],
        tools: Optional[list[dict]] = None,
    ) -> dict:
        """
        Envía mensajes al LLM y devuelve el mensaje de respuesta.
        Formato de retorno: {"role": "assistant", "content": ..., "tool_calls": [...]}
        """


class MCPClientPort(ABC):
    """Cliente que se comunica con el servidor MCP."""

    @abstractmethod
    async def call_tool(self, tool_name: str, arguments: dict) -> ToolResult:
        """Llama a una herramienta del servidor MCP."""

    @abstractmethod
    async def list_tools(self) -> list[dict]:
        """Lista las herramientas disponibles en el servidor MCP."""


class DatabasePort(ABC):
    """Acceso directo a PostgreSQL para operaciones de escritura."""

    @abstractmethod
    async def execute(self, sql: str, *args) -> list[dict[str, Any]]:
        """Ejecuta SQL con parámetros y devuelve filas."""

    @abstractmethod
    async def execute_many(self, sql: str, args_list: list) -> int:
        """Ejecuta SQL múltiples veces. Devuelve filas afectadas."""

    @abstractmethod
    async def fetch_one(self, sql: str, *args) -> Optional[dict[str, Any]]:
        """Ejecuta SQL y devuelve una sola fila."""