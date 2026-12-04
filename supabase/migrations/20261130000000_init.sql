-- BigBounce: Postgres translation of convex/schema.ts (2026-11-30).
-- Conventions: snake_case names; every table has id (identity pk), convex_id
-- (legacy Convex _id, nullable unique), inserted_at. v.id(...) -> text,
-- v.any/object/array -> jsonb, epoch-ms numbers -> double precision.
-- Convex-index mirrors are btree indexes named idx_<table>_<convex index>.

-- Roles (no-ops on hosted Supabase where they already exist).
do $$
begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role nologin bypassrls; end if;
end $$;

-- ── Review system ──
create table reviews (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  pipeline_id text not null,
  object_id text not null,
  label text not null,
  ai_label text not null,
  ai_reason text not null,
  human_notes text not null,
  reviewer_name text not null,
  reviewed_at double precision not null,
  metadata jsonb
);
create index idx_reviews_by_pipeline on reviews (pipeline_id);
create index idx_reviews_by_pipeline_object on reviews (pipeline_id, object_id);

create table checklist_items (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  pipeline_id text not null,
  category text not null,
  text text not null,
  status text not null,
  updated_at double precision not null
);
create index idx_checklist_items_by_pipeline on checklist_items (pipeline_id);

create table pipeline_state (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  pipeline_id text not null,
  name text not null,
  status text not null,
  gates_passed double precision not null,
  total_gates double precision not null,
  last_updated double precision not null,
  summary text not null
);
create index idx_pipeline_state_by_pipeline on pipeline_state (pipeline_id);

create table models (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  pipeline_id text not null,
  model_name text not null,
  version text not null,
  huggingface_url text not null,
  training_samples double precision not null,
  metrics jsonb,
  created_at double precision not null
);
create index idx_models_by_pipeline on models (pipeline_id);

-- ── Chat logging (PRIVATE: no anon access) ──
create table chat_messages (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  session_id text not null,
  role text not null,
  content text not null,
  page_context jsonb,           -- {title?, path?}
  ip_hash text,
  timestamp double precision not null
);
create index idx_chat_messages_by_session on chat_messages (session_id, timestamp);
create index idx_chat_messages_by_timestamp on chat_messages (timestamp);

-- ── Activity feed ──
create table activity_feed (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  type text not null,
  date text not null,
  title text not null,
  body text not null,
  tags jsonb not null,          -- [{label, kind}]
  created_at double precision not null
);
create index idx_activity_feed_by_date on activity_feed (created_at);

-- ── MCMC convergence ──
create table mcmc_status (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  dataset text not null,
  rhat jsonb,
  ess jsonb,
  drift jsonb,
  parameter_means jsonb,
  converged boolean not null,
  timestamp double precision not null
);
create index idx_mcmc_status_by_dataset on mcmc_status (dataset, timestamp);

-- ── Spectral pipeline results ──
create table spectral_results (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  pipeline_id text not null,
  target_id text not null,
  ra double precision not null,
  dec double precision not null,
  anomaly_score double precision not null,
  anomaly_type text not null,
  worst_region text not null,
  region_b double precision not null,
  region_r double precision not null,
  region_z double precision not null,
  simbad_status text not null,
  batch_id text not null,
  processed_at double precision not null
);
create index idx_spectral_results_by_pipeline on spectral_results (pipeline_id);
create index idx_spectral_results_by_score on spectral_results (pipeline_id, anomaly_score);
create index idx_spectral_results_by_batch on spectral_results (batch_id);

-- ── Page analytics (PRIVATE: no anon access) ──
create table page_views (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  path text not null,
  referrer text,
  session_hash text,
  timestamp double precision not null
);
create index idx_page_views_by_path on page_views (path, timestamp);
create index idx_page_views_by_timestamp on page_views (timestamp);

-- ── Galaxy chirality catalog (bulk; not snapshotted) ──
create table galaxies (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  dr8_id text not null,
  p_cw double precision not null,
  p_ccw double precision not null,
  p_ns double precision not null,
  classification text not null,  -- CW | CCW | NOT_SPIRAL
  confidence double precision not null
);
create index idx_galaxies_by_classification on galaxies (classification);
create index idx_galaxies_by_confidence on galaxies (confidence);
create index idx_galaxies_by_dr8_id on galaxies (dr8_id);

-- ── Paper-level orchestration ──
create table papers (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  slug text not null,
  number text not null,
  title text not null,
  short_title text not null,
  target_journal text not null check (target_journal in ('PRD','MNRAS','JCAP','ApJ','other')),
  status text not null check (status in ('active-drive-to-100','paused-houston-external','submitted-arxiv','in-revision','accepted')),
  tex_path text not null,
  site_pdf_path text not null,
  focus_areas jsonb not null,    -- string[]
  houston_sign_off text,
  houston_sign_off_note text,
  novelty text check (novelty in ('N1','N2','N3')),
  readiness_cap double precision
);
create index idx_papers_by_slug on papers (slug);
create index idx_papers_by_status on papers (status);

create table paper_versions (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  version text not null,
  datestamp text not null,
  tex_commit text not null,
  pdf_md5 text not null,
  pdf_pages double precision not null,
  pdf_size_bytes double precision not null,
  changelog text not null,
  arxiv_tarball_path text,
  arxiv_tarball_size_bytes double precision,
  created_at double precision not null
);
create index idx_paper_versions_by_paper on paper_versions (paper_slug, datestamp);

create table r_rounds (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  paper_version_reviewed text not null,
  round_label text not null,
  source text not null check (source in ('openrouter','direct','subagent','houston-external')),
  vendors jsonb not null,        -- string[]
  dispatched_at double precision not null,
  completed_at double precision,
  prompt_text text
);
create index idx_r_rounds_by_paper on r_rounds (paper_slug, dispatched_at);
create index idx_r_rounds_by_label on r_rounds (round_label);

create table findings (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  round_id text not null,        -- r_rounds convex id
  paper_slug text not null,
  reviewer_name text not null,
  finding_id text not null,
  classification text not null check (classification in ('BLOCKER','MAJOR','MINOR','NIT')),
  location text not null,
  claim text not null,
  proposed_fix text not null,
  truth_audit_verdict text check (truth_audit_verdict in ('VERIFIED','FALSIFIED','STALE','OUT-OF-SCOPE','OPINION')),
  truth_audit_evidence text,
  closure_status text not null check (closure_status in ('open','in-progress','closed-by-real-action','closed-by-truth-audit-falsification','closed-by-artifact-verification','deferred-genuine')),
  closure_commit text,
  closure_artifact text,
  closure_note text,
  closed_at double precision
);
create index idx_findings_by_round on findings (round_id);
create index idx_findings_by_paper on findings (paper_slug, closure_status);
create index idx_findings_by_status on findings (closure_status);

create table pathc_caveats (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  label text not null,
  description text not null,
  status text not null check (status in ('open','deferred','closed')),
  closure_method text check (closure_method in ('real-computation','artifact-verification','truth-audit-falsification','text-only-no-real-action')),
  closure_artifact text,
  closure_commit text,
  closure_note text,
  closed_at double precision
);
create index idx_pathc_caveats_by_paper on pathc_caveats (paper_slug, status);

create table pods (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  pod_id text not null,
  name text not null,
  status text not null check (status in ('running','exited','terminated')),
  gpu text not null,
  volume_gb double precision not null,
  container_gb double precision not null,
  hourly_cost_usd double precision not null,
  started_at double precision not null,
  stopped_at double precision,
  total_cost_usd double precision not null,
  purpose text not null,
  artifacts_backed_up boolean not null,
  backup_locations jsonb not null,  -- string[]
  last_synced_at double precision not null,
  jobs jsonb                        -- [{name, paper, tmuxSession, status, etaNote, outputPath?}]
);
create index idx_pods_by_pod_id on pods (pod_id);
create index idx_pods_by_status on pods (status);

create table papers_notables (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  ordinal double precision not null,
  bullet text not null,
  citation_key text,
  created_at double precision not null
);
create index idx_papers_notables_by_paper on papers_notables (paper_slug, ordinal);

create table paper_figures (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  ordinal double precision not null,
  src text not null,
  alt text not null,
  title text not null,
  "desc" text not null,
  paper_version text not null,
  citation_label text,
  status text check (status in ('in-paper','candidate','retracted')),
  added_at double precision not null
);
create index idx_paper_figures_by_paper on paper_figures (paper_slug);
create index idx_paper_figures_by_paper_ordinal on paper_figures (paper_slug, ordinal);
create index idx_paper_figures_by_paper_status on paper_figures (paper_slug, status);

create table papers_external_reviews (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  source text not null check (source in ('journal','arxiv','houston-paste','colleague-private','internal-stage3')),
  reviewer_label text not null,
  received_at text not null,
  blocker_count double precision not null,
  major_count double precision not null,
  minor_count double precision not null,
  recommendation text not null check (recommendation in ('accept','minor-revisions','major-revisions','reject','pending')),
  r_round_id text,
  pdf_url text,
  notes text,
  paper_version_reviewed text
);
create index idx_papers_external_reviews_by_paper on papers_external_reviews (paper_slug, received_at);
create index idx_papers_external_reviews_by_source on papers_external_reviews (source, received_at);

create table tasks (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text,
  title text not null,
  description text not null,
  priority text not null check (priority in ('P0','P1','P2')),
  owner text not null check (owner in ('agent','houston')),
  status text not null check (status in ('pending','in-progress','blocked','done')),
  blocked_by jsonb,                 -- tasks convex ids
  created_at double precision not null,
  closed_at double precision,
  closure_commit text
);
create index idx_tasks_by_status on tasks (status, priority);
create index idx_tasks_by_paper on tasks (paper_slug, status);
create index idx_tasks_by_owner on tasks (owner, status);

create table readiness_metrics (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  paper_slug text not null,
  paper_id text not null,
  wave_label text not null,
  date_iso text not null,
  seq double precision not null,
  genuinely_new_count double precision not null,
  clean_wave_streak double precision not null,
  open_compute_count double precision not null,
  open_venue_count double precision not null,
  verdicts jsonb not null,          -- [{reviewer, channel INT|EXT, verdict}]
  note text,
  created_at double precision not null
);
create index idx_readiness_metrics_by_paper on readiness_metrics (paper_slug, seq);
create index idx_readiness_metrics_by_wave on readiness_metrics (wave_label);
create index idx_readiness_metrics_by_seq on readiness_metrics (seq);

create table rigor_events (
  id bigint generated always as identity primary key,
  convex_id text unique,
  inserted_at timestamptz not null default now(),
  label text not null,
  date_iso text not null,
  description text not null,
  source text not null,
  created_at double precision not null
);
create index idx_rigor_events_by_date on rigor_events (date_iso);

-- ── New: approved publication lineup (2026-11-30) ──
create table paper_lineup (
  slug text primary key,
  rank int,
  role text,
  venue text,
  verdict text,
  next_step text,
  decided_at date,
  decision_source text,
  updated_at timestamptz not null default now()
);

-- ── Row level security + grants ──
grant usage on schema public to anon, authenticated, service_role;
grant all on all tables in schema public to service_role;
grant usage, select on all sequences in schema public to service_role;

do $$
declare
  t text;
  private_tables text[] := array['chat_messages','page_views'];
begin
  for t in select tablename from pg_tables where schemaname = 'public' loop
    execute format('alter table public.%I enable row level security', t);
    if t = any (private_tables) then
      continue;  -- no anon/authenticated grant, no policy: service_role only
    end if;
    execute format('grant select on public.%I to anon, authenticated', t);
    execute format('create policy %I on public.%I for select to anon, authenticated using (true)', 'public_read_' || t, t);
  end loop;
end $$;

-- service_role bypasses RLS on hosted Supabase (bypassrls); the local role is
-- created with bypassrls above, but keep an explicit policy for plain Postgres.
do $$
declare t text;
begin
  for t in select tablename from pg_tables where schemaname = 'public' loop
    execute format('create policy %I on public.%I for all to service_role using (true) with check (true)', 'service_all_' || t, t);
  end loop;
end $$;
