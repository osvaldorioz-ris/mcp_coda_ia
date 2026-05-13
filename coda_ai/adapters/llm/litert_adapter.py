"""
adapters/llm/litert_adapter.py — adaptador LiteRT-LM para Gemma 4.

Gemma 4 genera tool calls en varios formatos:
  1. <|tool_call>call:nombre{args}<tool_call|>
  2. <tool_call>{"name":"...","arguments":{...}}</tool_call>
  3. <tool_call>{"name":"...","arguments":"SELECT ..."}</tool_call>
  4. {"name":"...","arguments":{...}}  standalone
  5. [TOOL_CALL] nombre {args}
"""
import json
import re
import logging
from typing import Optional

import litert_lm

from coda_ai.application.ports.outbound import LLMPort
from coda_ai.config import MODEL_PATH, LLM_CACHE_DIR

logger = logging.getLogger(__name__)


def _normalize_args(args, tool_name: str) -> dict:
    if isinstance(args, dict):
        return args
    if isinstance(args, str):
        stripped = args.strip().rstrip(";")
        if stripped.upper().startswith("SELECT") and tool_name == "read_query":
            return {"query": stripped}
        try:
            parsed = json.loads(stripped)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            return {"query": stripped} if tool_name == "read_query" else {}
    return {}


def _parse_tool_calls(text: str, tool_names: set) -> list:
    """Parsea tool calls del texto generado por Gemma 4. 5 patrones."""
    if not text or not tool_names:
        return []

    results = []

    # Patrón 1: <|tool_call>call:nombre{args}<tool_call|>
    p1 = re.compile(r'<\|tool_call\s*>call:(\w+)\s*(\{.*?\})\s*<tool_call\|>', re.DOTALL)
    for m in p1.finditer(text):
        name = m.group(1)
        if name not in tool_names:
            continue
        try:
            args = json.loads(m.group(2))
        except json.JSONDecodeError:
            args = {}
        results.append((name, _normalize_args(args, name)))

    if results:
        return _build_tool_calls(results)

    # Patrón 2+3: <tool_call>JSON</tool_call>
    p2 = re.compile(r'<tool_call>\s*(.+?)\s*</tool_call>', re.DOTALL)
    for m in p2.finditer(text):
        raw = m.group(1).strip()
        try:
            obj  = json.loads(raw)
            name = obj.get("name", "")
            if name not in tool_names:
                continue
            args = obj.get("arguments", {})
            results.append((name, _normalize_args(args, name)))
        except json.JSONDecodeError:
            continue

    if results:
        return _build_tool_calls(results)

    # Patrón 4: {"name": "...", "arguments": {...}} standalone
    p4 = re.compile(r'\{\s*"name"\s*:\s*"(\w+)"\s*,\s*"arguments"\s*:\s*([\s\S]*?)\}(?=\s*$|\s*[,\]])', re.DOTALL)
    for m in p4.finditer(text):
        name = m.group(1)
        if name not in tool_names:
            continue
        try:
            args = json.loads(m.group(2).strip())
        except json.JSONDecodeError:
            args = {}
        results.append((name, _normalize_args(args, name)))

    if results:
        return _build_tool_calls(results)

    # Patrón 5: [TOOL_CALL] nombre {args}
    p5 = re.compile(r'\[TOOL_CALL\]\s*(\w+)\s*(\{.*?\})', re.DOTALL)
    for m in p5.finditer(text):
        name = m.group(1)
        if name not in tool_names:
            continue
        try:
            args = json.loads(m.group(2))
        except json.JSONDecodeError:
            args = {}
        results.append((name, _normalize_args(args, name)))

    return _build_tool_calls(results)


def _build_tool_calls(pairs: list) -> list:
    return [
        {
            "id":   f"call_{name}_{i}",
            "type": "function",
            "function": {
                "name":      name,
                "arguments": json.dumps(args),
            },
        }
        for i, (name, args) in enumerate(pairs)
    ]


def _build_tools_prompt_text(tools: list) -> str:
    """
    Genera descripción de tools para el system prompt.
    Exportada como función libre para ser reutilizada por otros adaptadores.
    """
    lines = [
        "## Herramientas disponibles",
        "Para usar una herramienta responde EXACTAMENTE con este formato:",
        '<tool_call>{"name": "nombre_tool", "arguments": {"param": "valor"}}</tool_call>',
        "Para read_query el argumento es 'query' con el SQL:",
        '<tool_call>{"name": "read_query", "arguments": {"query": "SELECT ..."}}</tool_call>',
        "Para get_coda_schema no se necesitan argumentos:",
        '<tool_call>{"name": "get_coda_schema", "arguments": {}}</tool_call>',
        "",
        "### Tools disponibles:",
    ]
    for t in tools:
        f    = t.get("function", {})
        name = f.get("name", "")
        desc = f.get("description", "")
        lines.append(f"- **{name}**: {desc}")
    return "\n".join(lines)


class LiteRTAdapter(LLMPort):

    def __init__(self):
        litert_lm.set_min_log_severity(litert_lm.LogSeverity.ERROR)
        self._engine = litert_lm.Engine(
            MODEL_PATH,
            backend=litert_lm.Backend.CPU,
            cache_dir=LLM_CACHE_DIR,
        )
        self._engine.__enter__()
        logger.info(f"LiteRT-LM cargado: {MODEL_PATH}")

    def chat(
        self,
        messages: list,
        tools: Optional[list] = None,
    ) -> dict:
        tool_names = {
            t["function"]["name"]
            for t in (tools or [])
            if "function" in t
        }

        system_msgs = [m for m in messages if m["role"] == "system"]
        other_msgs  = [m for m in messages if m["role"] != "system"]

        if tools and system_msgs:
            tools_desc = _build_tools_prompt_text(tools)
            system_msgs = [{
                **system_msgs[0],
                "content": system_msgs[0]["content"] + "\n\n" + tools_desc,
            }] + system_msgs[1:]

        history  = system_msgs + other_msgs[:-1]
        last_msg = other_msgs[-1]["content"] if other_msgs else ""

        try:
            with self._engine.create_conversation(messages=history) as conv:
                tokens = []
                for chunk in conv.send_message_async(last_msg):
                    for item in chunk.get("content", []):
                        if item.get("type") == "text":
                            tokens.append(item["text"])

            full_text = "".join(tokens)
            logger.debug(f"LLM output: {repr(full_text[:300])}")

            if tool_names:
                tool_calls = _parse_tool_calls(full_text, tool_names)
                if tool_calls:
                    logger.info(f"Tool calls: {[tc['function']['name'] for tc in tool_calls]}")
                    return {
                        "role":       "assistant",
                        "content":    None,
                        "tool_calls": tool_calls,
                    }

            return {"role": "assistant", "content": full_text}

        except Exception as e:
            logger.exception("Error en LiteRTAdapter.chat")
            return {"role": "assistant", "content": f"Error LLM: {e}"}

    def _build_tools_prompt(self, tools: list) -> str:
        return _build_tools_prompt_text(tools)

    def close(self) -> None:
        try:
            self._engine.__exit__(None, None, None)
        except Exception:
            pass