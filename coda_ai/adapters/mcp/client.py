"""
adapters/mcp/client.py — cliente MCP que se conecta al servidor via HTTP.

Para desarrollo local y Azure usa el mismo cliente HTTP —
la única diferencia es la URL (localhost:8001 vs URL de Azure).
"""
import json
import logging
from typing import Optional

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

from coda_ai.application.ports.outbound import MCPClientPort
from coda_ai.domain.models import ToolResult
from coda_ai.config import MCP_SERVER_HOST, MCP_SERVER_PORT

logger = logging.getLogger(__name__)


class StreamableHTTPMCPClient(MCPClientPort):
    """
    Cliente MCP oficial vía Streamable HTTP.
    Se conecta al CodaMCPServer corriendo en proceso separado.
    Funciona igual en desarrollo local y en Azure.
    """

    def __init__(self, server_url: Optional[str] = None):
        self._url = server_url or f"http://{MCP_SERVER_HOST}:{MCP_SERVER_PORT}/mcp"
        logger.info(f"MCP Client → {self._url}")

    async def call_tool(self, tool_name: str, arguments: dict) -> ToolResult:
        try:
            async with streamablehttp_client(self._url) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool(tool_name, arguments)

                    # Extraer texto del resultado MCP
                    content_text = ""
                    for item in result.content:
                        if hasattr(item, "text"):
                            content_text += item.text

                    return ToolResult(
                        tool_call_id=f"call_{tool_name}",
                        name=tool_name,
                        content=content_text or json.dumps({"error": "Sin contenido"}),
                        success=not result.isError,
                    )
        except Exception as e:
            logger.exception(f"MCP Client: error llamando {tool_name}")
            return ToolResult(
                tool_call_id=f"call_{tool_name}",
                name=tool_name,
                content=json.dumps({"error": str(e)}),
                success=False,
            )

    async def list_tools(self) -> list[dict]:
        try:
            async with streamablehttp_client(self._url) as (read, write, _):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    tools = await session.list_tools()
                    return [
                        {
                            "name":        t.name,
                            "description": t.description or "",
                        }
                        for t in tools.tools
                    ]
        except Exception as e:
            logger.exception("MCP Client: error listando tools")
            return []