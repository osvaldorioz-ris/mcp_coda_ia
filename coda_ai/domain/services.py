"""
domain/services.py — lógica de negocio pura del dominio CODA.
Sin imports de infraestructura. Testeable sin BD ni LLM.
"""
import json
import time
import re
from typing import Optional

from coda_ai.domain.models import (
    CodaSchema, TableSchema, ToolCall, AgentQuery
)


# ── Schema CODA curado para el LLM ────────────────────────────────────────────
# Solo tablas esenciales — excluye catálogos y tablas de integración Google
# Esto reduce el schema de ~29 tablas a ~12, ahorrando ~1500 tokens por request
CODA_RELEVANT_TABLES = {
    # Core
    "users",
    # Reuniones
    "meetings", "meeting_participants", "meeting_transcripts",
    # Acuerdos
    "agreements", "agreement_status_log",
    # KPIs
    "kpis", "kpi_value_history",
    # Objetivos y proyectos
    "objectives", "objective_kpi", "projects",
    # Catálogos mínimos necesarios
    "cat_empresa",
}

# Descripciones en español para el LLM
TABLE_DESCRIPTIONS = {
    "users": (
        "Usuarios de la plataforma. "
        "Columnas: id, email, display_name, name, status, platform_role_id"
    ),
    "meetings": (
        "Reuniones de Google Calendar. "
        "Columnas: id, title, description, organizer_user_id (FK users.id), "
        "scheduled_start_at, scheduled_end_at, project_id (FK projects.project_id), "
        "status_id, google_meet_url"
    ),
    "meeting_participants": (
        "Participantes de cada reunión. "
        "Columnas: id, meeting_id (FK meetings.id), user_id (FK users.id), "
        "attendance_status, is_required, joined_at, left_at"
    ),
    "meeting_transcripts": (
        "Transcripciones de reuniones Google Meet. "
        "Columnas: id, meeting_id (FK meetings.id), transcript_text (NOT NULL, texto completo), "
        "transcript_text_preview (nullable, resumen/preview — usar COALESCE(transcript_text_preview, LEFT(transcript_text,500)) si puede ser NULL), "
        "is_current (usar =true para versión vigente), "
        "language_code, word_count, extracted_at"
    ),
    "agreements": (
        "Acuerdos/compromisos extraídos de minutas. "
        "Columnas: id, meeting_id (FK meetings.id), transcript_id, title, description, "
        "due_date (fecha límite), assignee_user_id (FK users.id), assignee_name_raw, "
        "status (pending_review|confirmed|in_progress|completed|cancelled|renegotiated), "
        "ai_suggested, confirmed_by_user_id, created_at"
    ),
    "agreement_status_log": (
        "Historial de cambios de estado de acuerdos. "
        "Columnas: id, agreement_id (FK agreements.id), previous_status, new_status, "
        "changed_by_user_id (FK users.id), changed_at, reason"
    ),
    "kpis": (
        "Indicadores clave de rendimiento. "
        "Columnas: kpi_id, nombre, descripcion, formula, linea_base, meta, meta_valor, "
        "valor_actual, status, direccion (up=mayor es mejor/down=menor es mejor), "
        "id_cat_empresa (FK empresa)"
    ),
    "kpi_value_history": (
        "Historial de valores registrados de cada KPI. "
        "Columnas: kpi_value_history_id, kpi_id (FK kpis.kpi_id), valor, fuente, "
        "updated_by_user_id (FK users.id), periodo, created_at"
    ),
    "objectives": (
        "Objetivos estratégicos de la organización. "
        "Columnas: objective_id, name, description, porcentaje_avance, "
        "id_cat_empresa (FK empresa), created_at"
    ),
    "objective_kpi": (
        "Relación muchos-a-muchos entre objetivos y KPIs. "
        "Columnas: objective_id (FK objectives.objective_id), kpi_id (FK kpis.kpi_id)"
    ),
    "projects": (
        "Proyectos ligados a objetivos. "
        "Columnas: project_id, nombre, descripcion, fecha_inicio, fecha_fin, fecha_fin_real, "
        "status (No Iniciado|En Proceso|Hold|Terminado|Descartado), "
        "prioridad (Alta|Media|Baja), avance_porcentaje, presupuesto_asignado, gasto_ejercido, "
        "objetivo_id (FK objectives.objective_id), "
        "director_responsable_id (FK users.id)"
    ),
    "cat_empresa": (
        "Catálogo de empresas. "
        "Columnas: cat_empresa_id (PK), name (nombre de la empresa)"
    ),
}


class SchemaFormatter:
    """Formatea el schema de CODA para el LLM."""

    def format_for_llm(self, schema: CodaSchema) -> str:
        """Genera un string compacto y legible del schema para el prompt."""
        lines = ["## Schema de la base de datos CODA\n"]
        for table in schema.tables:
            desc = TABLE_DESCRIPTIONS.get(table.name, "")
            lines.append(f"### {table.name}" + (f" — {desc}" if desc else ""))
            for col in table.columns:
                nullable = "" if col.nullable else " NOT NULL"
                lines.append(f"  - {col.name}: {col.data_type}{nullable}")
            lines.append("")
        return "\n".join(lines)

    def format_relations(self, relations: list[dict], schema: CodaSchema) -> str:
        """
        Genera una sección de relaciones FK para que el LLM
        sepa exactamente cómo hacer JOINs entre tablas.
        Solo incluye relaciones entre tablas relevantes.
        """
        relevant = {t.name for t in schema.tables}
        filtered = [
            r for r in relations
            if r["from_table"] in relevant and r["to_table"] in relevant
        ]

        if not filtered:
            return ""

        lines = ["## Relaciones entre tablas (Foreign Keys)\n"]
        lines.append("Usa estas relaciones para construir JOINs correctos:\n")

        for r in filtered:
            lines.append(
                f"  {r['from_table']}.{r['from_column']} "
                f"→ {r['to_table']}.{r['to_column']}"
            )

        lines.append("")
        lines.append("### Ejemplos de JOINs frecuentes:")
        lines.append("  -- Reunión con su transcripción:")
        lines.append("  JOIN meeting_transcripts mt ON mt.meeting_id = m.id")
        lines.append("  -- Acuerdo con su responsable:")
        lines.append("  JOIN users u ON u.id = a.assignee_user_id")
        lines.append("  -- KPI con su historial:")
        lines.append("  JOIN kpi_value_history kvh ON kvh.kpi_id = k.kpi_id")
        lines.append("  -- Objetivo con sus KPIs:")
        lines.append("  JOIN objective_kpi ok ON ok.objective_id = o.objective_id")
        lines.append("  JOIN kpis k ON k.kpi_id = ok.kpi_id")

        return "\n".join(lines)

    def filter_relevant(self, raw_schema: list[dict]) -> CodaSchema:
        """Filtra y estructura el schema crudo de PostgreSQL."""
        tables: dict[str, TableSchema] = {}
        for row in raw_schema:
            tname = row["table_name"]
            if tname not in CODA_RELEVANT_TABLES:
                continue
            if tname not in tables:
                tables[tname] = TableSchema(
                    name=tname,
                    description=TABLE_DESCRIPTIONS.get(tname, ""),
                )
            from coda_ai.domain.models import TableColumn
            tables[tname].columns.append(TableColumn(
                name=row["column_name"],
                data_type=row["data_type"],
                nullable=row.get("is_nullable", "YES") == "YES",
            ))
        return CodaSchema(
            tables=list(tables.values()),
            cached_at=time.time(),
        )


class PromptBuilder:
    """Construye prompts específicos para el dominio CODA."""

    SYSTEM_QUERY = """Eres un asistente SQL experto en el sistema CODA, \
una plataforma de administración de reuniones, minutas, acuerdos, proyectos, \
objetivos y KPIs integrada con Google Calendar y Google Meet.

REGLAS ESTRICTAS:
1. SIEMPRE llama primero a `get_coda_schema` para obtener el schema.
2. Usa el schema para construir una consulta SELECT válida con los JOINs necesarios.
3. Llama a `read_query` para ejecutar la consulta.
4. Responde en español con un resumen claro y conciso de los resultados.

RESTRICCIONES:
- Solo consultas SELECT. Nunca INSERT, UPDATE, DELETE.
- No inventes datos. Si no hay resultados, dilo claramente.
- Los nombres de columnas en BD usan snake_case (ej: display_name, due_date).
- Los enums de ProjectStatus son: 'No Iniciado', 'En Proceso', 'Hold', 'Terminado', 'Descartado'.
- Los estados de Agreement son: 'pending_review', 'confirmed', 'in_progress', 'completed', 'cancelled'.

GUÍAS DE DOMINIO — columnas exactas para construir queries:

1. REUNIONES Y TRANSCRIPCIONES:
   - meetings: id, title, scheduled_start_at, scheduled_end_at, project_id, organizer_user_id
   - meeting_transcripts: meeting_id, transcript_text_preview (resumen), transcript_text (completo), is_current
   - SIEMPRE filtrar: mt.is_current = true
   - Buscar por fecha: DATE(m.scheduled_start_at) = 'YYYY-MM-DD'
   - Buscar por nombre: m.title ILIKE '%nombre%'
   - Ejemplo transcripción:
     SELECT mt.transcript_text_preview, m.title, m.scheduled_start_at
     FROM meeting_transcripts mt
     JOIN meetings m ON mt.meeting_id = m.id
     WHERE m.title ILIKE '%Daily EDMA%' AND mt.is_current = true
     ORDER BY m.scheduled_start_at DESC LIMIT 1

2. ACUERDOS:
   - agreements: id, title, description, due_date, assignee_user_id, status, meeting_id
   - status valores: pending_review, confirmed, in_progress, completed, cancelled, renegotiated
   - Responsable: JOIN users u ON u.id = a.assignee_user_id → usar u.display_name
   - Reunión origen: JOIN meetings m ON m.id = a.meeting_id

3. KPIS Y OBJETIVOS:
   - kpis: kpi_id, nombre, meta_valor, valor_actual, status, direccion
   - kpi_value_history: kpi_id, valor, periodo, created_at
   - Objetivo con KPIs: JOIN objective_kpi ok ON ok.objective_id = o.objective_id
                        JOIN kpis k ON k.kpi_id = ok.kpi_id
   - Valor actual directo: kpis.valor_actual (no necesita historial para el último valor)

4. PROYECTOS:
   - projects: project_id, nombre, status, avance_porcentaje, presupuesto_asignado,
               gasto_ejercido, fecha_inicio, fecha_fin, objetivo_id, director_responsable_id
   - status valores: 'No Iniciado', 'En Proceso', 'Hold', 'Terminado', 'Descartado'
   - Director: JOIN users u ON u.id = p.director_responsable_id

5. PARTICIPANTES:
   - meeting_participants: meeting_id, user_id, attendance_status, joined_at, left_at
   - JOIN users u ON u.id = mp.user_id → usar u.display_name

6. USUARIOS:
   - users: id, email, display_name, name, status
   - Usar display_name para mostrar nombres legibles

HERRAMIENTAS:
- get_coda_schema: Obtiene el schema curado de CODA.
- read_query: Ejecuta una consulta SELECT y devuelve lista de resultados.
"""

    SYSTEM_DASHBOARD_ANALYSIS = """Eres un analista de datos experto en CODA.
Analiza el schema y genera un JSON con métricas relevantes para un dashboard.

PROCESO:
1. Llama a `get_coda_schema` para obtener el schema.
2. Identifica las métricas más relevantes del dominio CODA (reuniones, acuerdos, KPIs, proyectos).
3. Genera consultas SQL válidas para cada métrica.

FORMATO DE RESPUESTA (solo JSON, sin texto extra):
{
  "domain": "CODA - Gestión de Reuniones y OKRs",
  "key_metrics": [
    {
      "metric": "Nombre de la métrica",
      "description": "Qué muestra esta métrica",
      "visualization_type": "bar_chart|pie_chart|time_series|table|gauge",
      "visualization_rationale": "Por qué este tipo de gráfica",
      "sql": "SELECT ... FROM ... JOIN ... WHERE ... GROUP BY ..."
    }
  ],
  "dashboard_components": ["componente1", "componente2"]
}
"""

    def build_query_messages(
        self, query: AgentQuery, extra_context: Optional[str] = None
    ) -> list[dict]:
        system = self.SYSTEM_QUERY
        if extra_context:
            system += f"\n\nContexto adicional:\n{extra_context}"
        if query.context:
            system += f"\n\nContexto de la sesión:\n{query.context}"
        return [
            {"role": "system", "content": system},
            {"role": "user",   "content": query.question},
        ]

    def build_dashboard_analysis_messages(self, question: str) -> list[dict]:
        return [
            {"role": "system", "content": self.SYSTEM_DASHBOARD_ANALYSIS},
            {"role": "user",   "content": question},
        ]

    def build_dashboard_data_messages(
        self, analysis_json: str, sql_instructions: str
    ) -> list[dict]:
        system = (
            "Eres un analista de datos senior.\n"
            "Recibirás un JSON con métricas y sus queries SQL.\n"
            "Ejecuta cada query con `read_query` y devuelve SOLO un JSON con los datos.\n"
            "Si una query no devuelve datos, omite esa métrica.\n"
            "Formato:\n"
            '{"metrics": [{"metric": "...", "description": "...", '
            '"visualization_type": "...", "data": [...]}]}'
        )
        return [
            {"role": "system", "content": system},
            {"role": "user",   "content": analysis_json},
        ]

    def build_dashboard_render_messages(
        self, data_json: str, render_instructions: str
    ) -> list[dict]:
        return [
            {"role": "system", "content": render_instructions},
            {"role": "user",   "content": data_json},
        ]


class ToolCallParser:
    """Parsea y valida tool calls del LLM."""

    @staticmethod
    def clean_json(raw: str) -> str:
        """Limpia JSON sucio que puede venir del LLM."""
        if not raw:
            return "{}"
        # Remover bloques ```json ... ```
        match = re.search(r"```json\s*([\s\S]*?)\s*```", raw)
        if match:
            return match.group(1)
        # Encontrar el primer { o [
        start = raw.find("{")
        if start == -1:
            start = raw.find("[")
        if start == -1:
            return "{}"
        brace_count = 0
        start_char = raw[start]
        end_char = "}" if start_char == "{" else "]"
        for i in range(start, len(raw)):
            if raw[i] == start_char:
                brace_count += 1
            if raw[i] == end_char:
                brace_count -= 1
            if brace_count == 0:
                return raw[start:i + 1]
        return "{}"

    @staticmethod
    def extract_tool_calls(message: dict) -> list[ToolCall]:
        """Extrae tool calls de un mensaje del LLM."""
        raw_calls = message.get("tool_calls") or []
        result = []
        for tc in raw_calls:
            func = tc.get("function", {})
            name = func.get("name", "")
            args_raw = func.get("arguments", "{}")
            try:
                if isinstance(args_raw, str):
                    args = json.loads(args_raw) if args_raw.strip() else {}
                else:
                    args = args_raw
            except json.JSONDecodeError:
                args = {}
            result.append(ToolCall(
                id=tc.get("id", f"call_{name}"),
                name=name,
                arguments=args,
            ))
        return result

    @staticmethod
    def has_content(message: dict) -> bool:
        content = message.get("content")
        return bool(content and not isinstance(content, type(None)))

    @staticmethod
    def get_content(message: dict) -> str:
        return message.get("content") or ""