"""
adapters/api/router_health.py — health check y schema summary.
"""
from fastapi import APIRouter, Request

from coda_ai.adapters.api.schemas import HealthResponse, SchemaResponse
from coda_ai.config import LLM_BACKEND

router = APIRouter(tags=["Sistema"])


@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health(request: Request) -> HealthResponse:
    app   = request.app
    db_ok = False
    try:
        await app.state.db.fetch_one("SELECT 1")
        db_ok = True
    except Exception:
        pass

    return HealthResponse(
        status="ok" if db_ok else "degraded",
        llm=LLM_BACKEND,
        db="connected" if db_ok else "error",
        mcp="in-process",
    )


@router.get(
    "/schema/summary",
    response_model=SchemaResponse,
    summary="Schema curado de CODA",
    description="Devuelve las tablas y columnas relevantes del schema de CODA.",
)
async def schema_summary(request: Request) -> SchemaResponse:
    raw = await request.app.state.db.get_schema_raw()
    from coda_ai.domain.services import SchemaFormatter
    formatter = SchemaFormatter()
    schema    = formatter.filter_relevant(raw)
    return SchemaResponse(
        tables=[
            {
                "name":        t.name,
                "description": t.description,
                "columns": [
                    {"name": c.name, "type": c.data_type}
                    for c in t.columns
                ],
            }
            for t in schema.tables
        ],
        cached=False,
    )