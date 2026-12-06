-- Run after the explicit-column site reader is live. Keep the invoker
-- publication evidence RPC and service-role batch/read operations intact.
revoke all privileges on table public.papers_external_reviews from public, anon, authenticated;
grant select (id, paper_slug, source, reviewer_label, received_at,
  recommendation, major_count, minor_count, paper_version_reviewed)
  on table public.papers_external_reviews to anon, authenticated;

alter policy public_read_papers_external_reviews on public.papers_external_reviews
  using (source = 'internal-stage3');
