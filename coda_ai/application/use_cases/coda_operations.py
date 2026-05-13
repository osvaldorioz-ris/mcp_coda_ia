"""
application/use_cases/coda_operations.py — operaciones de escritura CODA sin LLM.
Construye SQL parametrizado internamente. No pasa por el agente LLM.
"""
import logging
from datetime import datetime, timezone

from coda_ai.application.ports.inbound import CodaOperationsPort
from coda_ai.application.ports.outbound import DatabasePort
from coda_ai.domain.models import (
    AgreementReassign, AgreementStatusUpdate,
    KpiValueUpdate, ProjectStatusUpdate,
    ProjectProgressUpdate, MeetingAttendance,
    OperationResult,
)

logger = logging.getLogger(__name__)


class CodaOperationsService(CodaOperationsPort):
    """
    Implementa las operaciones de escritura de CODA.
    Usa SQL parametrizado — nunca construye SQL con f-strings de usuario.
    """

    def __init__(self, db: DatabasePort):
        self._db = db

    # ── Acuerdos ──────────────────────────────────────────────────────────────

    async def reassign_agreement(self, op: AgreementReassign) -> OperationResult:
        try:
            rows = await self._db.execute(
                """
                UPDATE agreements
                SET    assignee_user_id = $1,
                       updated_at       = NOW()
                WHERE  id = $2
                RETURNING id, title, assignee_user_id, status
                """,
                op.new_assignee_id,
                op.agreement_id,
            )
            if not rows:
                return OperationResult(
                    success=False,
                    error=f"Acuerdo {op.agreement_id} no encontrado",
                )

            # Registrar en el log de cambios
            await self._db.execute(
                """
                INSERT INTO agreement_status_log
                    (agreement_id, previous_status, new_status,
                     changed_by_user_id, changed_at, reason)
                VALUES ($1, $2, $3, $4, NOW(), $5)
                """,
                op.agreement_id,
                rows[0].get("status"),
                rows[0].get("status"),   # mismo status, cambió el asignado
                op.changed_by_id,
                op.reason or f"Reasignado a {op.new_assignee_id}",
            )

            return OperationResult(
                success=True,
                affected_rows=1,
                returning=rows,
            )
        except Exception as e:
            logger.exception("Error en reassign_agreement")
            return OperationResult(success=False, error=str(e))

    async def update_agreement_status(self, op: AgreementStatusUpdate) -> OperationResult:
        try:
            # Obtener estado anterior
            current = await self._db.fetch_one(
                "SELECT status FROM agreements WHERE id = $1",
                op.agreement_id,
            )
            if not current:
                return OperationResult(
                    success=False,
                    error=f"Acuerdo {op.agreement_id} no encontrado",
                )

            rows = await self._db.execute(
                """
                UPDATE agreements
                SET    status     = $1,
                       updated_at = NOW()
                WHERE  id = $2
                RETURNING id, title, status, assignee_user_id
                """,
                op.new_status.value,
                op.agreement_id,
            )

            # Log del cambio
            await self._db.execute(
                """
                INSERT INTO agreement_status_log
                    (agreement_id, previous_status, new_status,
                     changed_by_user_id, changed_at, reason)
                VALUES ($1, $2, $3, $4, NOW(), $5)
                """,
                op.agreement_id,
                current["status"],
                op.new_status.value,
                op.changed_by_id,
                op.reason,
            )

            return OperationResult(success=True, affected_rows=1, returning=rows)
        except Exception as e:
            logger.exception("Error en update_agreement_status")
            return OperationResult(success=False, error=str(e))

    # ── KPIs ──────────────────────────────────────────────────────────────────

    async def update_kpi_value(self, op: KpiValueUpdate) -> OperationResult:
        try:
            # Verificar que el KPI existe
            kpi = await self._db.fetch_one(
                "SELECT kpi_id, nombre FROM kpis WHERE kpi_id = $1 AND status = 'active'",
                op.kpi_id,
            )
            if not kpi:
                return OperationResult(
                    success=False,
                    error=f"KPI {op.kpi_id} no encontrado o inactivo",
                )

            # Insertar en historial
            rows = await self._db.execute(
                """
                INSERT INTO kpi_value_history
                    (kpi_id, valor, fuente, updated_by_user_id, periodo, created_at)
                VALUES ($1, $2, $3, $4, $5, NOW())
                RETURNING kpi_value_history_id, kpi_id, valor, periodo, created_at
                """,
                op.kpi_id,
                op.valor,
                op.fuente,
                op.updated_by_id,
                op.periodo,
            )

            # Actualizar valor actual en kpis
            await self._db.execute(
                """
                UPDATE kpis
                SET    valor_actual = $1,
                       updated_at   = NOW()
                WHERE  kpi_id = $2
                """,
                op.valor,
                op.kpi_id,
            )

            return OperationResult(success=True, affected_rows=1, returning=rows)
        except Exception as e:
            logger.exception("Error en update_kpi_value")
            return OperationResult(success=False, error=str(e))

    # ── Proyectos ─────────────────────────────────────────────────────────────

    async def update_project_status(self, op: ProjectStatusUpdate) -> OperationResult:
        try:
            rows = await self._db.execute(
                """
                UPDATE projects
                SET    status     = $1,
                       updated_at = NOW()
                WHERE  project_id = $2
                RETURNING project_id, nombre, status
                """,
                op.new_status.value,
                op.project_id,
            )
            if not rows:
                return OperationResult(
                    success=False,
                    error=f"Proyecto {op.project_id} no encontrado",
                )
            return OperationResult(success=True, affected_rows=1, returning=rows)
        except Exception as e:
            logger.exception("Error en update_project_status")
            return OperationResult(success=False, error=str(e))

    async def update_project_progress(self, op: ProjectProgressUpdate) -> OperationResult:
        try:
            # Construir SET dinámico solo con campos proporcionados
            sets = ["avance_porcentaje = $1", "updated_at = NOW()"]
            params: list = [op.avance_porcentaje]

            if op.gasto_ejercido is not None:
                params.append(op.gasto_ejercido)
                sets.append(f"gasto_ejercido = ${len(params)}")

            params.append(op.project_id)
            where_pos = len(params)

            sql = f"""
                UPDATE projects
                SET    {', '.join(sets)}
                WHERE  project_id = ${where_pos}
                RETURNING project_id, nombre, avance_porcentaje, gasto_ejercido
            """
            rows = await self._db.execute(sql, *params)
            if not rows:
                return OperationResult(
                    success=False,
                    error=f"Proyecto {op.project_id} no encontrado",
                )
            return OperationResult(success=True, affected_rows=1, returning=rows)
        except Exception as e:
            logger.exception("Error en update_project_progress")
            return OperationResult(success=False, error=str(e))

    # ── Reuniones ─────────────────────────────────────────────────────────────

    async def update_meeting_attendance(self, op: MeetingAttendance) -> OperationResult:
        try:
            rows = await self._db.execute(
                """
                UPDATE meeting_participants
                SET    attendance_status = $1,
                       joined_at        = $2,
                       left_at          = $3,
                       updated_at       = NOW()
                WHERE  meeting_id = $4
                AND    user_id    = $5
                RETURNING id, meeting_id, user_id, attendance_status
                """,
                op.attendance_status,
                op.joined_at,
                op.left_at,
                op.meeting_id,
                op.user_id,
            )
            if not rows:
                return OperationResult(
                    success=False,
                    error=f"Participante {op.user_id} no encontrado en reunión {op.meeting_id}",
                )
            return OperationResult(success=True, affected_rows=1, returning=rows)
        except Exception as e:
            logger.exception("Error en update_meeting_attendance")
            return OperationResult(success=False, error=str(e))