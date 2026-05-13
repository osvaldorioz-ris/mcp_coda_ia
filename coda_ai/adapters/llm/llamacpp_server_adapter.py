"""
adapters/llm/llamacpp_server_adapter.py — cliente HTTP para servidor llama.cpp.

Conecta a un servidor llama.cpp ya corriendo (no carga el modelo en proceso).
El servidor expone /v1/chat/completions compatible con OpenAI — incluyendo
tool_calls estructuradas, sin necesidad de parsear texto.

Configurar en .env:
    LLM_BACKEND=llamacpp_server
    LLAMACPP_SERVER_URL=http://127.0.0.1:8081
    LLAMACPP_MAX_TOKENS=1024
    LLAMACPP_TEMPERATURE=0.0
"""
import json
import os
import logging
from typing import Optional

import httpx

from coda_ai.application.ports.outbound import LLMPort
from coda_ai.adapters.llm.litert_adapter import _parse_tool_calls, _build_tools_prompt_text

logger = logging.getLogger(__name__)

LLAMACPP_SERVER_URL  = os.environ.get("LLAMACPP_SERVER_URL",  "http://127.0.0.1:8081")
LLAMACPP_MAX_TOKENS  = int(os.environ.get("LLAMACPP_MAX_TOKENS",  "1024"))
LLAMACPP_TEMPERATURE = float(os.environ.get("LLAMACPP_TEMPERATURE", "0.0"))
LLAMACPP_TIMEOUT     = float(os.environ.get("LLAMACPP_TIMEOUT",     "120"))


class LlamaCppServerAdapter(LLMPort):
    """
    Adaptador para servidor llama.cpp corriendo en proceso separado.

    El servidor ya maneja:
    - Aceleración CUDA/GPU
    - Tool calls en formato OpenAI (si fue iniciado con --jinja)
    - Chat template de Gemma 4

    Este adaptador solo hace HTTP POST a /v1/chat/completions
    y normaliza la respuesta al formato interno.
    """

    def __init__(self, server_url: Optional[str] = None):
        self._url  = (server_url or LLAMACPP_SERVER_URL).rstrip("/")
        self._chat = f"{self._url}/v1/chat/completions"
        logger.info(f"LlamaCppServerAdapter → {self._url}")

    async def chat(
        self,
        messages: list,
        tools: Optional[list] = None,
    ) -> dict:
        tool_names = {
            t["function"]["name"]
            for t in (tools or [])
            if "function" in t
        }

        # Normalizar content de cada mensaje
        normalized = []
        for m in messages:
            role    = m["role"]
            content = m.get("content") or ""
            if isinstance(content, list):
                content = " ".join(
                    item.get("text", "") for item in content
                    if isinstance(item, dict)
                )
            if role in ("system", "user", "assistant", "tool") and (content or role == "tool"):
                msg: dict = {"role": role, "content": str(content)}
                # Preservar tool_call_id para mensajes tool
                if role == "tool" and m.get("tool_call_id"):
                    msg["tool_call_id"] = m["tool_call_id"]
                if role == "tool" and m.get("name"):
                    msg["name"] = m["name"]
                normalized.append(msg)

        payload: dict = {
            "messages":    normalized,
            "max_tokens":  LLAMACPP_MAX_TOKENS,
            "temperature": LLAMACPP_TEMPERATURE,
            "stream":      False,
        }

        # Pasar tools al servidor si soporta function calling nativo
        # El servidor llama.cpp con --jinja maneja tool calls directamente
        if tools:
            payload["tools"]       = tools
            payload["tool_choice"] = "auto"

        try:
            async with httpx.AsyncClient(timeout=LLAMACPP_TIMEOUT) as client:
                resp = await client.post(self._chat, json=payload)
                resp.raise_for_status()
                data = resp.json()

            message = data["choices"][0]["message"]
            logger.debug(f"llama.cpp response: {json.dumps(message)[:300]}")

            # Caso 1: el servidor devuelve tool_calls estructuradas (--jinja)
            raw_tool_calls = message.get("tool_calls") or []
            if raw_tool_calls:
                tool_calls = self._normalize_server_tool_calls(raw_tool_calls, tool_names)
                if tool_calls:
                    logger.info(
                        f"Tool calls (server): {[tc['function']['name'] for tc in tool_calls]}"
                    )
                    return {
                        "role":       "assistant",
                        "content":    None,
                        "tool_calls": tool_calls,
                    }

            # Caso 2: el servidor devolvió texto — intentar parsear tool calls del texto
            content = message.get("content") or ""
            if tool_names and content:
                tool_calls = _parse_tool_calls(content, tool_names)
                if tool_calls:
                    logger.info(
                        f"Tool calls (parsed): {[tc['function']['name'] for tc in tool_calls]}"
                    )
                    return {
                        "role":       "assistant",
                        "content":    None,
                        "tool_calls": tool_calls,
                    }

            return {"role": "assistant", "content": content}

        except httpx.ConnectError:
            msg = f"No se puede conectar al servidor llama.cpp en {self._url}. ¿Está corriendo?"
            logger.error(msg)
            return {"role": "assistant", "content": f"Error: {msg}"}
        except httpx.TimeoutException:
            msg = f"Timeout esperando respuesta del servidor llama.cpp ({LLAMACPP_TIMEOUT}s)"
            logger.error(msg)
            return {"role": "assistant", "content": f"Error: {msg}"}
        except Exception as e:
            logger.exception("Error en LlamaCppServerAdapter.chat")
            return {"role": "assistant", "content": f"Error LLM: {e}"}

    def _normalize_server_tool_calls(
        self,
        raw_calls: list,
        tool_names: set,
    ) -> list:
        """
        Normaliza tool_calls del servidor al formato interno.
        El servidor llama.cpp devuelve el mismo formato OpenAI.
        """
        result = []
        for tc in raw_calls:
            func = tc.get("function", {})
            name = func.get("name", "")
            if tool_names and name not in tool_names:
                continue

            args_raw = func.get("arguments", "{}")
            # arguments puede ser string JSON o dict
            if isinstance(args_raw, dict):
                args_str = json.dumps(args_raw)
            else:
                args_str = str(args_raw)

            # Limpiar argumentos sucios (Gemma a veces añade prefijos)
            args_str = args_str.strip()
            if args_str.startswith((":", ";")):
                args_str = args_str[1:].strip()

            result.append({
                "id":   tc.get("id", f"call_{name}"),
                "type": "function",
                "function": {
                    "name":      name,
                    "arguments": args_str,
                },
            })
        return result

    def health_check(self) -> bool:
        """Verifica que el servidor llama.cpp esté respondiendo."""
        try:
            with httpx.Client(timeout=5) as client:
                resp = client.get(f"{self._url}/health")
                return resp.status_code == 200
        except Exception:
            return False

    def close(self) -> None:
        pass  # Sin recursos propios que cerrar