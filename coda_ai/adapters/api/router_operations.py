"""
adapters/api/router_operations.py — endpoints de operaciones de escritura CODA.
Sin LLM — SQL parametrizado directo.
"""
from fastapi import APIRouter, Depends, Request

from coda_ai.adapters.api.schemas import (
    AgreementReassignRequest, AgreementStatusRequest,
    KpiValueRequest, ProjectStatusRequest,
    ProjectProgressRequest, MeetingAttendanceRequest,
    OperationResponse,
)
from coda_ai.application.ports.inbound import CodaOperationsPort
from coda_ai.domain.models import (
    AgreementReassign, AgreementStatusUpdate, AgreementStatus,
    KpiValueUpdate, ProjectStatusUpdate, ProjectStatus,
    ProjectProgressUpdate, MeetingAttendance,
)

router = APIRouter(prefix="/api/v1/operations", tags=["Operaciones CODA"])


def get_operations(request: Request) -> CodaOperationsPort:
    return request.app.state.coda_operations


# ── Acuerdos ──────────────────────────────────────────────────────────────────

@router.post(
    "/agreements/{agreement_id}/reassign",
    response_model=OperationResponse,
    summary="Reasignar acuerdo",
)
async def reassign_agreement(
    agreement_id: str,
    body:         AgreementReassignRequest,
    ops:          CodaOperationsPort = Depends(get_operations),
) -> OperationResponse:
    result = await ops.reassign_agreement(AgreementReassign(
        agreement_id=agreement_id,
        new_assignee_id=body.new_assignee_id,
        changed_by_id=body.changed_by_id,
        reason=body.reason,
    ))
    return OperationResponse(**result.__dict__)


@router.post(
    "/agreements/{agreement_id}/status",
    response_model=OperationResponse,
    summary="Cambiar estado de acuerdo",
)
async def update_agreement_status(
    agreement_id: str,
    body:         AgreementStatusRequest,
    ops:          CodaOperationsPort = Depends(get_operations),
) -> OperationResponse:
    result = await ops.update_agreement_status(AgreementStatusUpdate(
        agreement_id=agreement_id,
        new_status=AgreementStatus(body.new_status.value),
        changed_by_id=body.changed_by_id,
        reason=body.reason,
    ))
    return OperationResponse(**result.__dict__)


# ── KPIs ──────────────────────────────────────────────────────────────────────

@router.post(
    "/kpis/{kpi_id}/value",
    response_model=OperationResponse,
    summary="Registrar valor de KPI",
)
async def update_kpi_value(
    kpi_id: int,
    body:   KpiValueRequest,
    ops:    CodaOperationsPort = Depends(get_operations),
) -> OperationResponse:
    result = await ops.update_kpi_value(KpiValueUpdate(
        kpi_id=kpi_id,
        valor=body.valor,
        periodo=body.periodo,
        fuente=body.fuente,
        updated_by_id=body.updated_by_id,
    ))
    return OperationResponse(**result.__dict__)


# ── Proyectos ─────────────────────────────────────────────────────────────────

@router.post(
    "/projects/{project_id}/status",
    response_model=OperationResponse,
    summary="Cambiar estado de proyecto",
)
async def update_project_status(
    project_id: int,
    body:       ProjectStatusRequest,
    ops:        CodaOperationsPort = Depends(get_operations),
) -> OperationResponse:
    result = await ops.update_project_status(ProjectStatusUpdate(
        project_id=project_id,
        new_status=ProjectStatus(body.new_status.value),
        updated_by=body.updated_by,
    ))
    return OperationResponse(**result.__dict__)


@router.post(
    "/projects/{project_id}/progress",
    response_model=OperationResponse,
    summary="Actualizar avance de proyecto",
)
async def update_project_progress(
    project_id: int,
    body:       ProjectProgressRequest,
    ops:        CodaOperationsPort = Depends(get_operations),
) -> OperationResponse:
    result = await ops.update_project_progress(ProjectProgressUpdate(
        project_id=project_id,
        avance_porcentaje=body.avance_porcentaje,
        gasto_ejercido=body.gasto_ejercido,
    ))
    return OperationResponse(**result.__dict__)


# ── Reuniones ─────────────────────────────────────────────────────────────────

@router.post(
    "/meetings/{meeting_id}/attendance",
    response_model=OperationResponse,
    summary="Registrar asistencia a reunión",
)
async def update_meeting_attendance(
    meeting_id: str,
    body:       MeetingAttendanceRequest,
    ops:        CodaOperationsPort = Depends(get_operations),
) -> OperationResponse:
    result = await ops.update_meeting_attendance(MeetingAttendance(
        meeting_id=meeting_id,
        user_id=body.user_id,
        attendance_status=body.attendance_status,
        joined_at=body.joined_at,
        left_at=body.left_at,
    ))
    return OperationResponse(**result.__dict__)