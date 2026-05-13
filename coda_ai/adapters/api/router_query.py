"""
adapters/api/router_query.py — endpoints de consulta LLM y dashboard.
"""
from fastapi import APIRouter, Depends, HTTPException, Request

from coda_ai.adapters.api.schemas import (
    QueryRequest, QueryResponse,
    DashboardRequest, DashboardResponse,
)
from coda_ai.application.ports.inbound import QueryAgentPort
from coda_ai.domain.models import (
    AgentQuery,
    DashboardRequest as DomainDashboardRequest,
)

router = APIRouter(prefix="/api/v1", tags=["Consultas"])


def get_query_agent(request: Request) -> QueryAgentPort:
    return request.app.state.query_agent


@router.post(
    "/query",
    response_model=QueryResponse,
    summary="Consulta en lenguaje natural",
    description=(
        "Recibe una pregunta en español sobre los datos de CODA y devuelve "
        "una respuesta en lenguaje natural generada por el LLM usando el schema "
        "y datos reales de PostgreSQL."
    ),
)
async def query(
    body:  QueryRequest,
    agent: QueryAgentPort = Depends(get_query_agent),
) -> QueryResponse:
    domain_req = AgentQuery(
        question=body.question,
        context=body.context,
    )
    result = await agent.query(domain_req)
    return QueryResponse(
        answer=result.answer,
        tool_calls=result.tool_calls,
        sql_executed=result.sql_executed,
        success=result.success,
        error=result.error,
    )


@router.post(
    "/dashboard",
    response_model=DashboardResponse,
    summary="Genera dashboard HTML",
    description=(
        "Analiza los datos de CODA y genera un dashboard HTML interactivo "
        "con Chart.js y Tailwind CSS basado en la pregunta."
    ),
)
async def dashboard(
    body:  DashboardRequest,
    agent: QueryAgentPort = Depends(get_query_agent),
) -> DashboardResponse:
    domain_req = DomainDashboardRequest(
        question=body.question,
        context=body.context,
    )
    result = await agent.dashboard(domain_req)
    return DashboardResponse(
        html=result.html,
        success=result.success,
        error=result.error,
    )