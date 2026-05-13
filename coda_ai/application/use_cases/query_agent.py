"""
application/use_cases/query_agent.py — orquesta LLM + MCP para consultas.
No conoce FastAPI, asyncpg, ni LiteRT-LM directamente.
"""
import json
import logging
from typing import Optional

from coda_ai.application.ports.inbound import QueryAgentPort
from coda_ai.application.ports.outbound import LLMPort, MCPClientPort
from coda_ai.domain.models import (
    AgentQuery, AgentResponse,
    DashboardRequest, DashboardResponse,
    ToolCall,
)
from coda_ai.domain.services import PromptBuilder, ToolCallParser

logger = logging.getLogger(__name__)


# Definición de tools MCP para el LLM
CODA_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_coda_schema",
            "description": (
                "Obtiene el schema curado de la base de datos CODA con todas "
                "las tablas relevantes: reuniones, acuerdos, proyectos, KPIs, "
                "objetivos y usuarios."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_query",
            "description": (
                "Ejecuta una consulta SELECT en la base de datos CODA y devuelve "
                "los resultados como lista de diccionarios."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Consulta SQL SELECT válida a ejecutar.",
                    }
                },
                "required": ["query"],
            },
        },
    },
]

DASHBOARD_QUERY_TOOLS = [
    CODA_TOOLS[0],  # get_coda_schema
    CODA_TOOLS[1],  # read_query
]

SCHEMA_ONLY_TOOLS = [CODA_TOOLS[0]]
QUERY_ONLY_TOOLS  = [CODA_TOOLS[1]]


class QueryAgentService(QueryAgentPort):
    """
    Caso de uso: consulta en lenguaje natural sobre datos CODA.
    Orquesta el loop de tool calling entre el LLM y el servidor MCP.
    """

    def __init__(
        self,
        llm: LLMPort,
        mcp: MCPClientPort,
        prompt_builder: Optional[PromptBuilder] = None,
        tool_parser:    Optional[ToolCallParser] = None,
        max_loops:      int = 12,
    ):
        self._llm     = llm
        self._mcp     = mcp
        self._prompt  = prompt_builder or PromptBuilder()
        self._parser  = tool_parser    or ToolCallParser()
        self._max_loops = max_loops

    # ── QueryAgentPort ────────────────────────────────────────────────────────

    async def query(self, request: AgentQuery) -> AgentResponse:
        messages = self._prompt.build_query_messages(request)
        tools_used:   list[str] = []
        sql_executed: list[str] = []

        try:
            messages, tools_used, sql_executed = await self._run_tool_loop(
                messages=messages,
                tools=CODA_TOOLS,
                tools_used=tools_used,
                sql_executed=sql_executed,
                max_loops=request.max_loops or self._max_loops,
            )

            # Extraer respuesta final
            last = messages[-1]
            if self._parser.has_content(last):
                return AgentResponse(
                    answer=self._parser.get_content(last),
                    tool_calls=tools_used,
                    sql_executed=sql_executed,
                )
            return AgentResponse(
                answer="No se pudo generar una respuesta válida.",
                tool_calls=tools_used,
                sql_executed=sql_executed,
                success=False,
            )

        except Exception as e:
            logger.exception("Error en QueryAgentService.query")
            return AgentResponse(
                answer=f"Error al procesar la consulta: {e}",
                success=False,
                error=str(e),
            )

    async def dashboard(self, request: DashboardRequest) -> DashboardResponse:
        from coda_ai.config import load_prompts
        try:
            prompts = load_prompts()
        except FileNotFoundError:
            return DashboardResponse(
                html="<html><body><h1>Error</h1><p>config.json no encontrado</p></body></html>",
                success=False,
                error="config.json no encontrado",
            )

        try:
            # Fase 1: análisis y generación de queries
            messages_1 = self._prompt.build_dashboard_analysis_messages(request.question)
            messages_1, _, _ = await self._run_tool_loop(
                messages=messages_1,
                tools=SCHEMA_ONLY_TOOLS,
                max_loops=4,
            )
            analysis_json = self._parser.get_content(messages_1[-1])

            # Fase 2: ejecutar queries y obtener datos
            sql_instructions = prompts.get("INSTRUCTIONS_SQL_METRIC_DATA_JSON_ONLY", "")
            messages_2 = self._prompt.build_dashboard_data_messages(
                analysis_json, sql_instructions
            )
            messages_2, _, _ = await self._run_tool_loop(
                messages=messages_2,
                tools=QUERY_ONLY_TOOLS,
                max_loops=8,
            )
            data_json = self._parser.get_content(messages_2[-1])

            # Fase 3: generar HTML
            render_instructions = prompts.get("INSTRUCTIONS_RENDER_DASHBOARD_FROM_DATA", "")
            messages_3 = self._prompt.build_dashboard_render_messages(
                data_json, render_instructions
            )
            msg = self._llm.chat(messages_3, tools=None)
            html = self._parser.get_content(msg)

            # Limpiar bloque ```html ... ```
            import re
            match = re.search(r"```html\s*([\s\S]*?)\s*```", html)
            if match:
                html = match.group(1)

            return DashboardResponse(html=html)

        except Exception as e:
            logger.exception("Error en QueryAgentService.dashboard")
            return DashboardResponse(
                html=f"<html><body><h1>Error</h1><p>{e}</p></body></html>",
                success=False,
                error=str(e),
            )

    # ── Tool loop ─────────────────────────────────────────────────────────────

    async def _run_tool_loop(
        self,
        messages:     list[dict],
        tools:        list[dict],
        tools_used:   list[str] = None,
        sql_executed: list[str] = None,
        max_loops:    int = 6,
    ) -> tuple[list[dict], list[str], list[str]]:
        """
        Ejecuta el loop de tool calling.
        El LLM corre en un thread separado para no bloquear el event loop.
        """
        import asyncio
        import time
        import inspect

        async def _llm_chat(msgs, tls):
            """Llama al LLM — soporta tanto sync como async."""
            if inspect.iscoroutinefunction(self._llm.chat):
                return await self._llm.chat(msgs, tls)
            else:
                return await asyncio.to_thread(self._llm.chat, msgs, tls)

        if tools_used is None:
            tools_used = []
        if sql_executed is None:
            sql_executed = []

        # Primera llamada al LLM
        t0 = time.time()
        msg = await _llm_chat(messages, tools)
        msg["role"] = "assistant"
        messages.append(msg)
        logger.info(f"LLM call 0: {time.time()-t0:.1f}s")

        loops = 0
        while (
            self._parser.extract_tool_calls(msg)
            and loops < max_loops
        ):
            tool_calls = self._parser.extract_tool_calls(msg)
            logger.info(f"Loop {loops+1}: ejecutando {len(tool_calls)} tool(s)")

            for tc in tool_calls:
                tools_used.append(tc.name)
                if tc.name == "read_query":
                    sql_executed.append(tc.arguments.get("query", ""))

                t1 = time.time()
                tool_result = await self._mcp.call_tool(tc.name, tc.arguments)
                logger.info(f"  Tool '{tc.name}': {time.time()-t1:.1f}s")

                messages.append({
                    "role":         "tool",
                    "tool_call_id": tc.id,
                    "name":         tc.name,
                    "content":      tool_result.content,
                })

            t2 = time.time()
            msg = await _llm_chat(messages, tools)
            msg["role"] = "assistant"
            messages.append(msg)
            logger.info(f"LLM call {loops+1}: {time.time()-t2:.1f}s")
            loops += 1

        return messages, tools_used, sql_executed