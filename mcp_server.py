"""
mcp_server.py — entry point del servidor MCP CODA.
Proceso separado del microservicio FastAPI. Corre en el puerto 8001.

Arranque:
    python mcp_server.py
"""
import logging
from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

from coda_ai.config import MCP_SERVER_HOST, MCP_SERVER_PORT
from coda_ai.adapters.mcp.server import build_mcp_server

if __name__ == "__main__":
    logger.info(f"Iniciando MCP Server en {MCP_SERVER_HOST}:{MCP_SERVER_PORT}")
    mcp = build_mcp_server()
    mcp.run(transport="streamable-http")