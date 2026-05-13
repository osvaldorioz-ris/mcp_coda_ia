-- DROP SCHEMA public;

CREATE SCHEMA public AUTHORIZATION azure_pg_admin;

-- DROP TYPE public."ProjectPriority";

CREATE TYPE public."ProjectPriority" AS ENUM (
	'Alta',
	'Media',
	'Baja');

-- DROP TYPE public."ProjectStatus";

CREATE TYPE public."ProjectStatus" AS ENUM (
	'No Iniciado',
	'En Proceso',
	'Hold',
	'Terminado',
	'Descartado');

-- DROP SEQUENCE public.kpi_catalogo_dimension_tobe_kpi_catalogo_dimension_tobe_id_seq;

CREATE SEQUENCE public.kpi_catalogo_dimension_tobe_kpi_catalogo_dimension_tobe_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_frecuencia_kpi_catalogo_frecuencia_id_seq;

CREATE SEQUENCE public.kpi_catalogo_frecuencia_kpi_catalogo_frecuencia_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_fuente_kpi_catalogo_fuente_id_seq;

CREATE SEQUENCE public.kpi_catalogo_fuente_kpi_catalogo_fuente_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_nivel_kpi_catalogo_nivel_id_seq;

CREATE SEQUENCE public.kpi_catalogo_nivel_kpi_catalogo_nivel_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_responsable_kpi_catalogo_responsable_id_seq;

CREATE SEQUENCE public.kpi_catalogo_responsable_kpi_catalogo_responsable_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_tipo_clasificaci_kpi_catalogo_tipo_clasificaci_seq;

CREATE SEQUENCE public.kpi_catalogo_tipo_clasificaci_kpi_catalogo_tipo_clasificaci_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_tipo_kpi_catalogo_tipo_id_seq;

CREATE SEQUENCE public.kpi_catalogo_tipo_kpi_catalogo_tipo_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_catalogo_unidad_kpi_catalogo_unidad_id_seq;

CREATE SEQUENCE public.kpi_catalogo_unidad_kpi_catalogo_unidad_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpi_value_history_kpi_value_history_id_seq;

CREATE SEQUENCE public.kpi_value_history_kpi_value_history_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.kpis_kpi_id_seq;

CREATE SEQUENCE public.kpis_kpi_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;
-- DROP SEQUENCE public.projects_project_id_seq;

CREATE SEQUENCE public.projects_project_id_seq
	INCREMENT BY 1
	MINVALUE 1
	MAXVALUE 2147483647
	START 1
	CACHE 1
	NO CYCLE;-- public._prisma_migrations definition

-- Drop table

-- DROP TABLE public._prisma_migrations;

CREATE TABLE public._prisma_migrations (
	id varchar(36) NOT NULL,
	checksum varchar(64) NOT NULL,
	finished_at timestamptz NULL,
	migration_name varchar(255) NOT NULL,
	logs text NULL,
	rolled_back_at timestamptz NULL,
	started_at timestamptz DEFAULT now() NOT NULL,
	applied_steps_count int4 DEFAULT 0 NOT NULL,
	CONSTRAINT _prisma_migrations_pkey PRIMARY KEY (id)
);


-- public.cat_dimtobe_objetivo definition

-- Drop table

-- DROP TABLE public.cat_dimtobe_objetivo;

CREATE TABLE public.cat_dimtobe_objetivo (
	cat_dimtobe_objetivo_id int4 NOT NULL,
	"name" varchar(100) NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT cat_dimtobe_objetivo_pkey PRIMARY KEY (cat_dimtobe_objetivo_id)
);


-- public.cat_empresa definition

-- Drop table

-- DROP TABLE public.cat_empresa;

CREATE TABLE public.cat_empresa (
	cat_empresa_id int4 NOT NULL,
	"name" varchar(100) NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT cat_empresa_pkey PRIMARY KEY (cat_empresa_id)
);


-- public.cat_fuente_objetivo definition

-- Drop table

-- DROP TABLE public.cat_fuente_objetivo;

CREATE TABLE public.cat_fuente_objetivo (
	cat_fuente_objetivo_id int4 NOT NULL,
	"name" varchar(100) NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT cat_fuente_objetivo_pkey PRIMARY KEY (cat_fuente_objetivo_id)
);


-- public.cat_nivel_objetivo definition

-- Drop table

-- DROP TABLE public.cat_nivel_objetivo;

CREATE TABLE public.cat_nivel_objetivo (
	cat_nivel_objetivo_id int4 NOT NULL,
	"name" varchar(100) NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT cat_nivel_objetivo_pkey PRIMARY KEY (cat_nivel_objetivo_id)
);


-- public.cat_tipo_objetivo definition

-- Drop table

-- DROP TABLE public.cat_tipo_objetivo;

CREATE TABLE public.cat_tipo_objetivo (
	cat_tipo_objetivo_id int4 NOT NULL,
	"name" varchar(100) NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT cat_tipo_objetivo_pkey PRIMARY KEY (cat_tipo_objetivo_id)
);


-- public.kpi_catalogo_dimension_tobe definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_dimension_tobe;

CREATE TABLE public.kpi_catalogo_dimension_tobe (
	kpi_catalogo_dimension_tobe_id serial4 NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_dimension_tobe_pkey PRIMARY KEY (kpi_catalogo_dimension_tobe_id)
);
CREATE UNIQUE INDEX kpi_catalogo_dimension_tobe_codigo_key ON public.kpi_catalogo_dimension_tobe USING btree (codigo);


-- public.kpi_catalogo_frecuencia definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_frecuencia;

CREATE TABLE public.kpi_catalogo_frecuencia (
	kpi_catalogo_frecuencia_id serial4 NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_frecuencia_pkey PRIMARY KEY (kpi_catalogo_frecuencia_id)
);
CREATE UNIQUE INDEX kpi_catalogo_frecuencia_codigo_key ON public.kpi_catalogo_frecuencia USING btree (codigo);


-- public.kpi_catalogo_fuente definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_fuente;

CREATE TABLE public.kpi_catalogo_fuente (
	kpi_catalogo_fuente_id serial4 NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_fuente_pkey PRIMARY KEY (kpi_catalogo_fuente_id)
);
CREATE UNIQUE INDEX kpi_catalogo_fuente_codigo_key ON public.kpi_catalogo_fuente USING btree (codigo);


-- public.kpi_catalogo_nivel definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_nivel;

CREATE TABLE public.kpi_catalogo_nivel (
	kpi_catalogo_nivel_id serial4 NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_nivel_pkey PRIMARY KEY (kpi_catalogo_nivel_id)
);
CREATE UNIQUE INDEX kpi_catalogo_nivel_codigo_key ON public.kpi_catalogo_nivel USING btree (codigo);


-- public.kpi_catalogo_responsable definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_responsable;

CREATE TABLE public.kpi_catalogo_responsable (
	kpi_catalogo_responsable_id serial4 NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_responsable_pkey PRIMARY KEY (kpi_catalogo_responsable_id)
);
CREATE UNIQUE INDEX kpi_catalogo_responsable_codigo_key ON public.kpi_catalogo_responsable USING btree (codigo);


-- public.kpi_catalogo_tipo definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_tipo;

CREATE TABLE public.kpi_catalogo_tipo (
	kpi_catalogo_tipo_id serial4 NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_tipo_pkey PRIMARY KEY (kpi_catalogo_tipo_id)
);
CREATE UNIQUE INDEX kpi_catalogo_tipo_codigo_key ON public.kpi_catalogo_tipo USING btree (codigo);


-- public.kpi_catalogo_tipo_clasificacion definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_tipo_clasificacion;

CREATE TABLE public.kpi_catalogo_tipo_clasificacion (
	kpi_catalogo_tipo_clasificacion_id int4 DEFAULT nextval('kpi_catalogo_tipo_clasificaci_kpi_catalogo_tipo_clasificaci_seq'::regclass) NOT NULL,
	codigo text NOT NULL,
	etiqueta text NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_tipo_clasificacion_pkey PRIMARY KEY (kpi_catalogo_tipo_clasificacion_id)
);
CREATE UNIQUE INDEX kpi_catalogo_tipo_clasificacion_codigo_key ON public.kpi_catalogo_tipo_clasificacion USING btree (codigo);


-- public.kpi_catalogo_unidad definition

-- Drop table

-- DROP TABLE public.kpi_catalogo_unidad;

CREATE TABLE public.kpi_catalogo_unidad (
	kpi_catalogo_unidad_id serial4 NOT NULL,
	codigo text NOT NULL,
	simbolo text NOT NULL,
	etiqueta text NOT NULL,
	prefijo bool DEFAULT false NOT NULL,
	activo bool DEFAULT true NOT NULL,
	orden int4 DEFAULT 0 NOT NULL,
	CONSTRAINT kpi_catalogo_unidad_pkey PRIMARY KEY (kpi_catalogo_unidad_id)
);
CREATE UNIQUE INDEX kpi_catalogo_unidad_codigo_key ON public.kpi_catalogo_unidad USING btree (codigo);


-- public.meeting_roles definition

-- Drop table

-- DROP TABLE public.meeting_roles;

CREATE TABLE public.meeting_roles (
	id text NOT NULL,
	code varchar(20) NOT NULL,
	description text NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	CONSTRAINT meeting_roles_pkey PRIMARY KEY (id)
);
CREATE UNIQUE INDEX meeting_roles_code_key ON public.meeting_roles USING btree (code);


-- public.meeting_status definition

-- Drop table

-- DROP TABLE public.meeting_status;

CREATE TABLE public.meeting_status (
	id int4 NOT NULL,
	status varchar(50) NOT NULL,
	description varchar(255) NOT NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	CONSTRAINT meeting_status_pkey PRIMARY KEY (id)
);


-- public.platform_roles definition

-- Drop table

-- DROP TABLE public.platform_roles;

CREATE TABLE public.platform_roles (
	id text NOT NULL,
	code varchar(20) NOT NULL,
	description text NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	CONSTRAINT platform_roles_pkey PRIMARY KEY (id)
);
CREATE UNIQUE INDEX platform_roles_code_key ON public.platform_roles USING btree (code);


-- public.kpis definition

-- Drop table

-- DROP TABLE public.kpis;

CREATE TABLE public.kpis (
	kpi_id serial4 NOT NULL,
	nombre text NOT NULL,
	tipo_indicador_id int4 NULL,
	descripcion text NULL,
	formula text NULL,
	linea_base text NULL,
	meta text NULL,
	valor_actual float8 NULL,
	frecuencia_id int4 NULL,
	nivel_id int4 NULL,
	tipo_clasificacion_id int4 NULL,
	dimension_tobe_id int4 NULL,
	fuente_id int4 NULL,
	responsable_id int4 NULL,
	status text DEFAULT 'active'::text NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	id_cat_empresa int4 NULL,
	meta_valor float8 NULL,
	direccion text NULL,
	unidad_id int4 NULL,
	CONSTRAINT kpis_direccion_check CHECK (((direccion IS NULL) OR (direccion = ANY (ARRAY['>'::text, '<'::text, '='::text, '>='::text, '<='::text, '<>'::text])))),
	CONSTRAINT kpis_pkey PRIMARY KEY (kpi_id),
	CONSTRAINT kpis_dimension_tobe_id_fkey FOREIGN KEY (dimension_tobe_id) REFERENCES public.kpi_catalogo_dimension_tobe(kpi_catalogo_dimension_tobe_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_frecuencia_id_fkey FOREIGN KEY (frecuencia_id) REFERENCES public.kpi_catalogo_frecuencia(kpi_catalogo_frecuencia_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_fuente_id_fkey FOREIGN KEY (fuente_id) REFERENCES public.kpi_catalogo_fuente(kpi_catalogo_fuente_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_id_cat_empresa_fkey FOREIGN KEY (id_cat_empresa) REFERENCES public.cat_empresa(cat_empresa_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_nivel_id_fkey FOREIGN KEY (nivel_id) REFERENCES public.kpi_catalogo_nivel(kpi_catalogo_nivel_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_responsable_id_fkey FOREIGN KEY (responsable_id) REFERENCES public.kpi_catalogo_responsable(kpi_catalogo_responsable_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_tipo_clasificacion_id_fkey FOREIGN KEY (tipo_clasificacion_id) REFERENCES public.kpi_catalogo_tipo_clasificacion(kpi_catalogo_tipo_clasificacion_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_tipo_indicador_id_fkey FOREIGN KEY (tipo_indicador_id) REFERENCES public.kpi_catalogo_tipo(kpi_catalogo_tipo_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT kpis_unidad_id_fkey FOREIGN KEY (unidad_id) REFERENCES public.kpi_catalogo_unidad(kpi_catalogo_unidad_id) ON DELETE SET NULL ON UPDATE CASCADE
);


-- public.objectives definition

-- Drop table

-- DROP TABLE public.objectives;

CREATE TABLE public.objectives (
	objective_id int4 NOT NULL,
	"name" varchar(255) NOT NULL,
	description text NOT NULL,
	id_cat_nivel_objetivo int4 NOT NULL,
	id_cat_tipo_objetivo int4 NOT NULL,
	id_cat_dimtobe_objetivo int4 NOT NULL,
	id_cat_fuente_objetivo int4 NOT NULL,
	id_cat_empresa int4 NOT NULL,
	porcentaje_avance float8 DEFAULT 0 NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT objectives_pkey PRIMARY KEY (objective_id),
	CONSTRAINT objectives_id_cat_dimtobe_objetivo_fkey FOREIGN KEY (id_cat_dimtobe_objetivo) REFERENCES public.cat_dimtobe_objetivo(cat_dimtobe_objetivo_id) ON DELETE RESTRICT ON UPDATE CASCADE,
	CONSTRAINT objectives_id_cat_empresa_fkey FOREIGN KEY (id_cat_empresa) REFERENCES public.cat_empresa(cat_empresa_id) ON DELETE RESTRICT ON UPDATE CASCADE,
	CONSTRAINT objectives_id_cat_fuente_objetivo_fkey FOREIGN KEY (id_cat_fuente_objetivo) REFERENCES public.cat_fuente_objetivo(cat_fuente_objetivo_id) ON DELETE RESTRICT ON UPDATE CASCADE,
	CONSTRAINT objectives_id_cat_nivel_objetivo_fkey FOREIGN KEY (id_cat_nivel_objetivo) REFERENCES public.cat_nivel_objetivo(cat_nivel_objetivo_id) ON DELETE RESTRICT ON UPDATE CASCADE,
	CONSTRAINT objectives_id_cat_tipo_objetivo_fkey FOREIGN KEY (id_cat_tipo_objetivo) REFERENCES public.cat_tipo_objetivo(cat_tipo_objetivo_id) ON DELETE RESTRICT ON UPDATE CASCADE
);


-- public.users definition

-- Drop table

-- DROP TABLE public.users;

CREATE TABLE public.users (
	id text NOT NULL,
	email varchar(255) NOT NULL,
	platform_role_id text NOT NULL,
	display_name varchar(150) NOT NULL,
	"name" varchar(150) NULL,
	given_name varchar(100) NULL,
	family_name varchar(100) NULL,
	picture text NULL,
	locale varchar(20) NULL,
	hd varchar(255) NULL,
	status varchar(20) DEFAULT 'active'::character varying NOT NULL,
	timezone varchar(64) DEFAULT 'America/Mexico_City'::character varying NOT NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	deactivated_at timestamptz NULL,
	CONSTRAINT users_pkey PRIMARY KEY (id),
	CONSTRAINT fk_users_platform_role FOREIGN KEY (platform_role_id) REFERENCES public.platform_roles(id)
);
CREATE INDEX idx_users_platform_role_id ON public.users USING btree (platform_role_id);
CREATE INDEX idx_users_status ON public.users USING btree (status);
CREATE UNIQUE INDEX users_email_key ON public.users USING btree (email);


-- public.google_integrations definition

-- Drop table

-- DROP TABLE public.google_integrations;

CREATE TABLE public.google_integrations (
	id text NOT NULL,
	user_id text NOT NULL,
	provider varchar(30) NOT NULL,
	google_account_email varchar(255) NOT NULL,
	google_account_sub varchar(255) NULL,
	scopes _text DEFAULT ARRAY[]::text[] NOT NULL,
	status varchar(20) DEFAULT 'active'::character varying NOT NULL,
	last_sync_at timestamptz NULL,
	last_error text NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	CONSTRAINT google_integrations_pkey PRIMARY KEY (id),
	CONSTRAINT uq_user_provider_integration UNIQUE (user_id, provider),
	CONSTRAINT google_integrations_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE
);
CREATE INDEX idx_google_integrations_status ON public.google_integrations USING btree (status);
CREATE INDEX idx_google_integrations_user ON public.google_integrations USING btree (user_id);


-- public.kpi_value_history definition

-- Drop table

-- DROP TABLE public.kpi_value_history;

CREATE TABLE public.kpi_value_history (
	kpi_value_history_id serial4 NOT NULL,
	kpi_id int4 NOT NULL,
	valor float8 NOT NULL,
	fuente text DEFAULT 'manual'::text NOT NULL,
	updated_by_user_id text NULL,
	periodo text NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	CONSTRAINT kpi_value_history_pkey PRIMARY KEY (kpi_value_history_id),
	CONSTRAINT kpi_value_history_kpi_id_fkey FOREIGN KEY (kpi_id) REFERENCES public.kpis(kpi_id) ON DELETE CASCADE ON UPDATE CASCADE,
	CONSTRAINT kpi_value_history_updated_by_user_id_fkey FOREIGN KEY (updated_by_user_id) REFERENCES public.users(id) ON DELETE SET NULL ON UPDATE CASCADE
);


-- public.notifications definition

-- Drop table

-- DROP TABLE public.notifications;

CREATE TABLE public.notifications (
	id text DEFAULT gen_random_uuid()::text NOT NULL,
	user_id text NOT NULL,
	title varchar(200) NOT NULL,
	message text NOT NULL,
	"type" varchar(50) NOT NULL,
	is_read bool DEFAULT false NOT NULL,
	created_at timestamptz(6) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	CONSTRAINT notifications_pkey PRIMARY KEY (id),
	CONSTRAINT notifications_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id) ON DELETE CASCADE ON UPDATE CASCADE
);
CREATE INDEX notifications_user_id_is_read_idx ON public.notifications USING btree (user_id, is_read);


-- public.objective_kpi definition

-- Drop table

-- DROP TABLE public.objective_kpi;

CREATE TABLE public.objective_kpi (
	objective_id int4 NOT NULL,
	kpi_id int4 NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	CONSTRAINT objective_kpi_pkey PRIMARY KEY (objective_id, kpi_id),
	CONSTRAINT objective_kpi_kpi_id_fkey FOREIGN KEY (kpi_id) REFERENCES public.kpis(kpi_id) ON DELETE CASCADE ON UPDATE CASCADE,
	CONSTRAINT objective_kpi_objective_id_fkey FOREIGN KEY (objective_id) REFERENCES public.objectives(objective_id) ON DELETE CASCADE ON UPDATE CASCADE
);


-- public.projects definition

-- Drop table

-- DROP TABLE public.projects;

CREATE TABLE public.projects (
	project_id serial4 NOT NULL,
	nombre varchar(255) NOT NULL,
	descripcion text NULL,
	riesgos_identificados text NULL,
	fecha_inicio date NOT NULL,
	fecha_fin date NOT NULL,
	fecha_fin_real date NULL,
	status public."ProjectStatus" DEFAULT 'No Iniciado'::"ProjectStatus" NOT NULL,
	prioridad public."ProjectPriority" DEFAULT 'Media'::"ProjectPriority" NOT NULL,
	avance_porcentaje float8 DEFAULT 0 NOT NULL,
	presupuesto_asignado float8 NULL,
	gasto_ejercido float8 DEFAULT 0 NULL,
	objetivo_id int4 NOT NULL,
	director_responsable_id text NOT NULL,
	created_at timestamp(3) DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamp(3) NOT NULL,
	CONSTRAINT projects_pkey PRIMARY KEY (project_id),
	CONSTRAINT projects_director_responsable_id_fkey FOREIGN KEY (director_responsable_id) REFERENCES public.users(id) ON DELETE RESTRICT ON UPDATE CASCADE,
	CONSTRAINT projects_objetivo_id_fkey FOREIGN KEY (objetivo_id) REFERENCES public.objectives(objective_id) ON DELETE RESTRICT ON UPDATE CASCADE
);


-- public.google_integration_tokens definition

-- Drop table

-- DROP TABLE public.google_integration_tokens;

CREATE TABLE public.google_integration_tokens (
	id text NOT NULL,
	integration_id text NOT NULL,
	access_token_encrypted text NOT NULL,
	refresh_token_encrypted text NULL,
	token_type varchar(20) DEFAULT 'Bearer'::character varying NOT NULL,
	expires_at timestamptz NOT NULL,
	refreshed_at timestamptz NULL,
	kms_key_ref varchar(255) NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	CONSTRAINT google_integration_tokens_pkey PRIMARY KEY (id),
	CONSTRAINT uq_google_tokens_single_record_per_integration UNIQUE (integration_id),
	CONSTRAINT google_integration_tokens_integration_id_fkey FOREIGN KEY (integration_id) REFERENCES public.google_integrations(id) ON DELETE CASCADE
);
CREATE INDEX idx_google_tokens_expires_at ON public.google_integration_tokens USING btree (expires_at);


-- public.meetings definition

-- Drop table

-- DROP TABLE public.meetings;

CREATE TABLE public.meetings (
	id text NOT NULL,
	title varchar(200) NOT NULL,
	description text NULL,
	organizer_user_id text NOT NULL,
	google_calendar_id varchar(200) NULL,
	external_calendar_event_id varchar(200) NULL,
	google_ical_uid varchar(255) NULL,
	google_event_status varchar(30) NULL,
	google_event_type varchar(50) NULL,
	google_html_link text NULL,
	external_meet_id varchar(200) NULL,
	google_meet_url text NULL,
	google_organizer_email varchar(255) NULL,
	google_creator_email varchar(255) NULL,
	google_sequence int4 NULL,
	google_is_recurring bool DEFAULT false NOT NULL,
	google_recurring_event_id varchar(200) NULL,
	google_original_start_at timestamptz NULL,
	google_attendees_count int4 NULL,
	google_created_at timestamptz NULL,
	google_updated_at timestamptz NULL,
	google_raw_payload jsonb DEFAULT '{}'::jsonb NOT NULL,
	scheduled_start_at timestamptz NOT NULL,
	scheduled_end_at timestamptz NOT NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	status_id int4 DEFAULT 1 NOT NULL,
	project_id int4 NULL,
	CONSTRAINT chk_meeting_time_window CHECK ((scheduled_end_at > scheduled_start_at)),
	CONSTRAINT meetings_pkey PRIMARY KEY (id),
	CONSTRAINT meetings_organizer_user_id_fkey FOREIGN KEY (organizer_user_id) REFERENCES public.users(id),
	CONSTRAINT meetings_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.projects(project_id) ON DELETE SET NULL ON UPDATE CASCADE,
	CONSTRAINT meetings_status_id_fkey FOREIGN KEY (status_id) REFERENCES public.meeting_status(id) ON DELETE RESTRICT ON UPDATE CASCADE
);
CREATE INDEX idx_meetings_external_event ON public.meetings USING btree (external_calendar_event_id);
CREATE INDEX idx_meetings_google_ical_uid ON public.meetings USING btree (google_ical_uid);
CREATE INDEX idx_meetings_organizer ON public.meetings USING btree (organizer_user_id);
CREATE INDEX idx_meetings_start_at ON public.meetings USING btree (scheduled_start_at);
CREATE INDEX idx_meetings_title_lower ON public.meetings USING btree (lower((title)::text));
CREATE UNIQUE INDEX uq_meetings_calendar_event ON public.meetings USING btree (google_calendar_id, external_calendar_event_id) WHERE (external_calendar_event_id IS NOT NULL);


-- public.meeting_participants definition

-- Drop table

-- DROP TABLE public.meeting_participants;

CREATE TABLE public.meeting_participants (
	id text NOT NULL,
	meeting_id text NOT NULL,
	user_id text NOT NULL,
	meeting_role_id text NOT NULL,
	attendance_status varchar(20) DEFAULT 'invited'::character varying NOT NULL,
	is_required bool DEFAULT false NOT NULL,
	joined_at timestamptz NULL,
	left_at timestamptz NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz NOT NULL,
	CONSTRAINT chk_join_leave CHECK (((left_at IS NULL) OR (joined_at IS NULL) OR (left_at >= joined_at))),
	CONSTRAINT meeting_participants_pkey PRIMARY KEY (id),
	CONSTRAINT uq_meeting_user UNIQUE (meeting_id, user_id),
	CONSTRAINT meeting_participants_meeting_id_fkey FOREIGN KEY (meeting_id) REFERENCES public.meetings(id) ON DELETE CASCADE,
	CONSTRAINT meeting_participants_meeting_role_id_fkey FOREIGN KEY (meeting_role_id) REFERENCES public.meeting_roles(id),
	CONSTRAINT meeting_participants_user_id_fkey FOREIGN KEY (user_id) REFERENCES public.users(id)
);
CREATE INDEX idx_meeting_participants_meeting ON public.meeting_participants USING btree (meeting_id);
CREATE INDEX idx_meeting_participants_user ON public.meeting_participants USING btree (user_id);


-- public.meeting_transcript_sources definition

-- Drop table

-- DROP TABLE public.meeting_transcript_sources;

CREATE TABLE public.meeting_transcript_sources (
	id text NOT NULL,
	meeting_id text NOT NULL,
	source_user_id text NOT NULL,
	source_provider varchar(30) DEFAULT 'google_meet'::character varying NOT NULL,
	source_type varchar(30) NOT NULL,
	google_file_id varchar(255) NOT NULL,
	google_file_name text NULL,
	google_mime_type varchar(120) NULL,
	google_drive_url text NULL,
	google_created_at timestamptz NULL,
	google_modified_at timestamptz NULL,
	google_raw_payload jsonb DEFAULT '{}'::jsonb NOT NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	is_shared_with_participants bool DEFAULT false NOT NULL,
	shared_at timestamptz NULL,
	CONSTRAINT meeting_transcript_sources_pkey PRIMARY KEY (id),
	CONSTRAINT meeting_transcript_sources_meeting_id_fkey FOREIGN KEY (meeting_id) REFERENCES public.meetings(id) ON DELETE CASCADE ON UPDATE CASCADE,
	CONSTRAINT meeting_transcript_sources_source_user_id_fkey FOREIGN KEY (source_user_id) REFERENCES public.users(id) ON DELETE RESTRICT ON UPDATE CASCADE
);
CREATE INDEX idx_transcript_sources_meeting_id ON public.meeting_transcript_sources USING btree (meeting_id);
CREATE INDEX idx_transcript_sources_source_user_id ON public.meeting_transcript_sources USING btree (source_user_id);
CREATE UNIQUE INDEX meeting_transcript_sources_google_file_id_meeting_id_key ON public.meeting_transcript_sources USING btree (google_file_id, meeting_id);


-- public.meeting_transcripts definition

-- Drop table

-- DROP TABLE public.meeting_transcripts;

CREATE TABLE public.meeting_transcripts (
	id text NOT NULL,
	meeting_id text NOT NULL,
	transcript_source_id text NOT NULL,
	version_no int4 NOT NULL,
	language_code varchar(20) NULL,
	transcript_text text NOT NULL,
	transcript_text_preview text NULL,
	content_hash varchar(128) NOT NULL,
	word_count int4 DEFAULT 0 NOT NULL,
	is_current bool DEFAULT true NOT NULL,
	extracted_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	created_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	updated_at timestamptz DEFAULT CURRENT_TIMESTAMP NOT NULL,
	CONSTRAINT meeting_transcripts_pkey PRIMARY KEY (id),
	CONSTRAINT uq_meeting_transcript_version UNIQUE (transcript_source_id, version_no),
	CONSTRAINT meeting_transcripts_meeting_id_fkey FOREIGN KEY (meeting_id) REFERENCES public.meetings(id) ON DELETE CASCADE ON UPDATE CASCADE,
	CONSTRAINT meeting_transcripts_transcript_source_id_fkey FOREIGN KEY (transcript_source_id) REFERENCES public.meeting_transcript_sources(id) ON DELETE CASCADE ON UPDATE CASCADE
);
CREATE INDEX idx_meeting_transcripts_current ON public.meeting_transcripts USING btree (meeting_id, is_current);
CREATE INDEX idx_meeting_transcripts_hash ON public.meeting_transcripts USING btree (content_hash);
CREATE INDEX idx_meeting_transcripts_meeting_id ON public.meeting_transcripts USING btree (meeting_id);


-- public.agreements definition

-- Drop table

-- DROP TABLE public.agreements;

CREATE TABLE public.agreements (
	id text DEFAULT gen_random_uuid()::text NOT NULL,
	meeting_id text NOT NULL,
	transcript_id text NOT NULL,
	title varchar(300) NOT NULL,
	description text NULL,
	due_date timestamptz NULL,
	due_date_raw varchar(200) NULL,
	assignee_user_id text NULL,
	assignee_name_raw varchar(300) NULL,
	resolution_confidence varchar(20) NULL,
	status varchar(30) DEFAULT 'pending_review'::character varying NOT NULL,
	previous_agreement_id text NULL,
	ai_suggested bool DEFAULT false NOT NULL,
	confirmed_by_user_id text NULL,
	confirmed_at timestamptz NULL,
	created_by_user_id text NOT NULL,
	created_at timestamptz DEFAULT now() NOT NULL,
	updated_at timestamptz DEFAULT now() NOT NULL,
	last_notified_at timestamptz(6) NULL,
	CONSTRAINT agreements_pkey PRIMARY KEY (id),
	CONSTRAINT agreements_resolution_confidence_check CHECK (((resolution_confidence)::text = ANY ((ARRAY['exact'::character varying, 'partial'::character varying, 'unresolved'::character varying, 'group'::character varying])::text[]))),
	CONSTRAINT agreements_status_check CHECK (((status)::text = ANY ((ARRAY['pending_review'::character varying, 'confirmed'::character varying, 'in_progress'::character varying, 'done'::character varying, 'overdue'::character varying, 'cancelled'::character varying, 'renegotiated'::character varying])::text[]))),
	CONSTRAINT agreements_assignee_user_id_fkey FOREIGN KEY (assignee_user_id) REFERENCES public.users(id),
	CONSTRAINT agreements_confirmed_by_user_id_fkey FOREIGN KEY (confirmed_by_user_id) REFERENCES public.users(id),
	CONSTRAINT agreements_created_by_user_id_fkey FOREIGN KEY (created_by_user_id) REFERENCES public.users(id),
	CONSTRAINT agreements_meeting_id_fkey FOREIGN KEY (meeting_id) REFERENCES public.meetings(id) ON DELETE CASCADE,
	CONSTRAINT agreements_previous_agreement_id_fkey FOREIGN KEY (previous_agreement_id) REFERENCES public.agreements(id),
	CONSTRAINT agreements_transcript_id_fkey FOREIGN KEY (transcript_id) REFERENCES public.meeting_transcripts(id) ON DELETE CASCADE
);
CREATE INDEX idx_agreements_assignee_user_id ON public.agreements USING btree (assignee_user_id);
CREATE INDEX idx_agreements_due_date ON public.agreements USING btree (due_date);
CREATE INDEX idx_agreements_meeting_id ON public.agreements USING btree (meeting_id);
CREATE INDEX idx_agreements_status ON public.agreements USING btree (status);
CREATE INDEX idx_agreements_transcript_id ON public.agreements USING btree (transcript_id);


-- public.agreement_status_log definition

-- Drop table

-- DROP TABLE public.agreement_status_log;

CREATE TABLE public.agreement_status_log (
	id text DEFAULT gen_random_uuid()::text NOT NULL,
	agreement_id text NOT NULL,
	previous_status varchar(30) NULL,
	new_status varchar(30) NOT NULL,
	changed_by_user_id text NULL,
	changed_at timestamptz DEFAULT now() NOT NULL,
	reason text NULL,
	CONSTRAINT agreement_status_log_pkey PRIMARY KEY (id),
	CONSTRAINT agreement_status_log_agreement_id_fkey FOREIGN KEY (agreement_id) REFERENCES public.agreements(id) ON DELETE CASCADE,
	CONSTRAINT agreement_status_log_changed_by_user_id_fkey FOREIGN KEY (changed_by_user_id) REFERENCES public.users(id)
);
CREATE INDEX idx_agreement_status_log_agreement_id ON public.agreement_status_log USING btree (agreement_id);
CREATE INDEX idx_agreement_status_log_changed_at ON public.agreement_status_log USING btree (changed_at);