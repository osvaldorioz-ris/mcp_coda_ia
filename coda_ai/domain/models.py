"""
domain/models.py — entidades del dominio CODA.
Sin dependencias externas. Solo dataclasses y stdlib.
"""
from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum


# ── Enums del dominio ──────────────────────────────────────────────────────────

class ProjectStatus(str, Enum):
    NOT_STARTED = "No Iniciado"
    IN_PROGRESS = "En Proceso"
    HOLD        = "Hold"
    COMPLETED   = "Terminado"
    DISCARDED   = "Descartado"


class ProjectPriority(str, Enum):
    HIGH   = "Alta"
    MEDIUM = "Media"
    LOW    = "Baja"


class AgreementStatus(str, Enum):
    PENDING_REVIEW = "pending_review"
    CONFIRMED      = "confirmed"
    IN_PROGRESS    = "in_progress"
    DONE           = "done"          # completado — DDL usa 'done' no 'completed'
    OVERDUE        = "overdue"       # vencido
    CANCELLED      = "cancelled"
    RENEGOTIATED   = "renegotiated"


# ── Consultas / Agente ─────────────────────────────────────────────────────────

@dataclass
class AgentQuery:
    """Consulta en lenguaje natural enviada por CODA."""
    question: str
    context:  Optional[str] = None    # contexto adicional (proyecto activo, usuario, etc.)
    max_loops: int = 12


@dataclass
class AgentResponse:
    """Respuesta del agente LLM."""
    answer:     str
    tool_calls: list[str] = field(default_factory=list)   # tools usadas
    sql_executed: list[str] = field(default_factory=list) # queries ejecutadas
    success:    bool = True
    error:      Optional[str] = None


@dataclass
class DashboardRequest:
    """Solicitud de dashboard por CODA."""
    question: str
    context:  Optional[str] = None


@dataclass
class DashboardResponse:
    """Respuesta HTML del dashboard."""
    html:    str
    success: bool = True
    error:   Optional[str] = None


# ── Tool Calling ───────────────────────────────────────────────────────────────

@dataclass
class ToolCall:
    """Llamada a herramienta del LLM."""
    id:        str
    name:      str
    arguments: dict[str, Any] = field(default_factory=dict)


@dataclass
class ToolResult:
    """Resultado de una herramienta."""
    tool_call_id: str
    name:         str
    content:      str
    success:      bool = True


# ── Operaciones CODA (upserts sin LLM) ────────────────────────────────────────

@dataclass
class AgreementReassign:
    agreement_id:    str
    new_assignee_id: str
    changed_by_id:   str
    reason:          Optional[str] = None


@dataclass
class AgreementStatusUpdate:
    agreement_id:    str
    new_status:      AgreementStatus
    changed_by_id:   Optional[str] = None
    reason:          Optional[str] = None


@dataclass
class KpiValueUpdate:
    kpi_id:          int
    valor:           float
    periodo:         Optional[str] = None
    fuente:          str = "manual"
    updated_by_id:   Optional[str] = None


@dataclass
class ProjectStatusUpdate:
    project_id: int
    new_status: ProjectStatus
    updated_by: Optional[str] = None


@dataclass
class ProjectProgressUpdate:
    project_id:       int
    avance_porcentaje: float
    gasto_ejercido:   Optional[float] = None


@dataclass
class MeetingAttendance:
    meeting_id:        str
    user_id:           str
    attendance_status: str    # "attended" | "absent" | "late"
    joined_at:         Optional[str] = None
    left_at:           Optional[str] = None


@dataclass
class OperationResult:
    """Resultado de una operación de escritura."""
    success:        bool
    affected_rows:  int = 0
    returning:      list[dict[str, Any]] = field(default_factory=list)
    error:          Optional[str] = None


# ── Schema ─────────────────────────────────────────────────────────────────────

@dataclass
class TableColumn:
    name:      str
    data_type: str
    nullable:  bool = True


@dataclass
class TableSchema:
    name:        str
    columns:     list[TableColumn] = field(default_factory=list)
    description: str = ""


@dataclass
class CodaSchema:
    """Schema curado de CODA para el LLM."""
    tables:     list[TableSchema] = field(default_factory=list)
    cached_at:  Optional[float] = None