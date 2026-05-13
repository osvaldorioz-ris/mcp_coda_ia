"""
application/ports/inbound.py — interfaces que expone la aplicación
hacia afuera (driving ports). La API llama a estos métodos.
"""
from abc import ABC, abstractmethod

from coda_ai.domain.models import (
    AgentQuery, AgentResponse,
    DashboardRequest, DashboardResponse,
    AgreementReassign, AgreementStatusUpdate,
    KpiValueUpdate, ProjectStatusUpdate,
    ProjectProgressUpdate, MeetingAttendance,
    OperationResult,
)


class QueryAgentPort(ABC):
    """Contrato del agente de consultas en lenguaje natural."""

    @abstractmethod
    async def query(self, request: AgentQuery) -> AgentResponse:
        """Responde una pregunta en lenguaje natural sobre los datos de CODA."""

    @abstractmethod
    async def dashboard(self, request: DashboardRequest) -> DashboardResponse:
        """Genera un dashboard HTML basado en una pregunta."""


class CodaOperationsPort(ABC):
    """Contrato para operaciones de escritura en CODA (sin LLM)."""

    @abstractmethod
    async def reassign_agreement(self, op: AgreementReassign) -> OperationResult:
        """Reasigna un acuerdo a otro usuario."""

    @abstractmethod
    async def update_agreement_status(self, op: AgreementStatusUpdate) -> OperationResult:
        """Cambia el estado de un acuerdo y registra en el log."""

    @abstractmethod
    async def update_kpi_value(self, op: KpiValueUpdate) -> OperationResult:
        """Registra un nuevo valor en el historial del KPI."""

    @abstractmethod
    async def update_project_status(self, op: ProjectStatusUpdate) -> OperationResult:
        """Cambia el estado de un proyecto."""

    @abstractmethod
    async def update_project_progress(self, op: ProjectProgressUpdate) -> OperationResult:
        """Actualiza el porcentaje de avance y gasto de un proyecto."""

    @abstractmethod
    async def update_meeting_attendance(self, op: MeetingAttendance) -> OperationResult:
        """Registra la asistencia de un usuario a una reunión."""