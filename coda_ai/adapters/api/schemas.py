"""
adapters/api/schemas.py — modelos Pydantic para request/response de la API FastAPI.
"""
from typing import Any, Optional
from pydantic import BaseModel, Field
from enum import Enum


# ── Enums API ─────────────────────────────────────────────────────────────────

class AgreementStatusEnum(str, Enum):
    PENDING_REVIEW = "pending_review"
    CONFIRMED      = "confirmed"
    IN_PROGRESS    = "in_progress"
    DONE           = "done"
    OVERDUE        = "overdue"
    CANCELLED      = "cancelled"
    RENEGOTIATED   = "renegotiated"


class ProjectStatusEnum(str, Enum):
    NOT_STARTED = "No Iniciado"
    IN_PROGRESS = "En Proceso"
    HOLD        = "Hold"
    COMPLETED   = "Terminado"
    DISCARDED   = "Descartado"


# ── Query / Dashboard ─────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000,
                          description="Pregunta en lenguaje natural sobre los datos de CODA")
    context:  Optional[str] = Field(None, max_length=500,
                                    description="Contexto adicional (proyecto activo, usuario, etc.)")

    model_config = {"json_schema_extra": {
        "example": {
            "question": "¿Cuántos acuerdos pendientes tiene el proyecto PRY-001?",
            "context": "Usuario actual: juan@empresa.com",
        }
    }}


class QueryResponse(BaseModel):
    answer:       str
    tool_calls:   list[str] = []
    sql_executed: list[str] = []
    success:      bool      = True
    error:        Optional[str] = None


class DashboardRequest(BaseModel):
    question: str = Field(..., min_length=3, max_length=2000)
    context:  Optional[str] = None

    model_config = {"json_schema_extra": {
        "example": {
            "question": "Muestra el avance de KPIs por objetivo del trimestre actual"
        }
    }}


class DashboardResponse(BaseModel):
    html:    str
    success: bool           = True
    error:   Optional[str]  = None


# ── Operaciones CODA ──────────────────────────────────────────────────────────

class AgreementReassignRequest(BaseModel):
    agreement_id:    str = Field(..., description="UUID del acuerdo")
    new_assignee_id: str = Field(..., description="UUID del nuevo responsable")
    changed_by_id:   str = Field(..., description="UUID del usuario que hace el cambio")
    reason:          Optional[str] = None

    model_config = {"json_schema_extra": {
        "example": {
            "agreement_id":    "uuid-acuerdo",
            "new_assignee_id": "uuid-david",
            "changed_by_id":   "uuid-manager",
            "reason":          "Reasignado por cambio de equipo",
        }
    }}


class AgreementStatusRequest(BaseModel):
    agreement_id:  str                 = Field(..., description="UUID del acuerdo")
    new_status:    AgreementStatusEnum
    changed_by_id: Optional[str]       = None
    reason:        Optional[str]       = None


class KpiValueRequest(BaseModel):
    kpi_id:        int            = Field(..., description="ID del KPI")
    valor:         float          = Field(..., description="Nuevo valor del KPI")
    periodo:       Optional[str]  = Field(None, description="Periodo (ej: 2025-Q1)")
    fuente:        str            = Field("manual", description="Fuente del valor")
    updated_by_id: Optional[str]  = None

    model_config = {"json_schema_extra": {
        "example": {
            "kpi_id":  42,
            "valor":   85.5,
            "periodo": "2025-Q2",
            "fuente":  "manual",
        }
    }}


class ProjectStatusRequest(BaseModel):
    new_status:  ProjectStatusEnum
    updated_by:  Optional[str] = None


class ProjectProgressRequest(BaseModel):
    avance_porcentaje: float          = Field(..., ge=0, le=100)
    gasto_ejercido:    Optional[float] = Field(None, ge=0)


class MeetingAttendanceRequest(BaseModel):
    user_id:           str            = Field(..., description="UUID del participante")
    attendance_status: str            = Field(..., description="attended | absent | late")
    joined_at:         Optional[str]  = None
    left_at:           Optional[str]  = None


class OperationResponse(BaseModel):
    success:       bool
    affected_rows: int                    = 0
    returning:     list[dict[str, Any]]   = []
    error:         Optional[str]          = None


# ── Health / Schema ───────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status:  str
    llm:     str
    db:      str
    mcp:     str
    version: str = "1.0.0"


class SchemaResponse(BaseModel):
    tables: list[dict[str, Any]]
    cached: bool = False