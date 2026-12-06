begin;

create table public.compute_observation (
  singleton boolean primary key default true check (singleton),
  observed_at timestamptz not null,
  running_pods integer not null check (running_pods >= 0),
  hourly_cost_usd numeric not null
    check (hourly_cost_usd between 0 and 1000000 and (running_pods > 0 or hourly_cost_usd = 0))
);

alter table public.compute_observation enable row level security;
revoke all on public.compute_observation from public, anon, authenticated, service_role;
grant select (observed_at, running_pods, hourly_cost_usd) on public.compute_observation to anon;
grant select, insert, update on public.compute_observation to service_role;

create policy public_recent_observation on public.compute_observation
  for select to anon
  using (observed_at between statement_timestamp() - interval '15 minutes' and statement_timestamp());

create function public.record_compute_observation(
  p_observed_at timestamptz,
  p_running_pods integer,
  p_hourly_cost_usd numeric
) returns boolean language plpgsql security invoker set search_path = '' as $$
begin
  if p_observed_at is null or
     p_observed_at not between statement_timestamp() - interval '15 minutes' and statement_timestamp() then
    raise exception 'compute observation timestamp is outside the freshness window';
  end if;

  insert into public.compute_observation as observation (observed_at, running_pods, hourly_cost_usd)
    values (p_observed_at, p_running_pods, p_hourly_cost_usd)
    on conflict (singleton) do update set
      observed_at = excluded.observed_at,
      running_pods = excluded.running_pods,
      hourly_cost_usd = excluded.hourly_cost_usd
    where observation.observed_at < excluded.observed_at;
  return found;
end;
$$;

revoke all on function public.record_compute_observation(timestamptz, integer, numeric)
  from public, anon, authenticated, service_role;
grant execute on function public.record_compute_observation(timestamptz, integer, numeric) to service_role;

commit;
