/** Publish one reviewed paper figure pool through the server-only transactional RPC. */

export function figurePublicationArgs(argv) {
  const expected = argv.indexOf("--expected-revision");
  const paper = argv.indexOf("--paper");
  const revision = argv[expected + 1];
  const slug = argv[paper + 1];
  if (expected < 0 || paper < 0 || !/^\d+$/.test(revision ?? "")
      || !Number.isSafeInteger(Number(revision)) || !/^paper-[a-z0-9]+$/.test(slug ?? "")) {
    throw new Error("Supabase figure publication requires --paper <slug> and --expected-revision <integer>.");
  }
  return { paperSlug: slug, expectedRevision: Number(revision) };
}

export async function publishFigurePool({ paperSlug, pool, expectedRevision, rows }, env = process.env, request = fetch) {
  const key = env.BIGBOUNCE_FIGURES_SUPABASE_PUBLISHER_KEY;
  if (!key || !(key.startsWith("sb_secret_") || key.startsWith("eyJ"))) {
    throw new Error("A server-side Supabase publisher key is required.");
  }
  const origin = new URL(env.BIGBOUNCE_FIGURES_SUPABASE_URL);
  if (origin.protocol !== "https:" || origin.username || origin.password || origin.pathname !== "/" || origin.search || origin.hash) {
    throw new Error("Provide only the approved HTTPS Supabase project origin.");
  }
  if (rows.length === 0) throw new Error("Empty publish refused. Use an explicitly approved withdrawal.");
  const headers = { apikey: key, "Content-Type": "application/json" };
  if (key.startsWith("eyJ")) headers.Authorization = `Bearer ${key}`;
  const response = await request(new URL("/rest/v1/rpc/publish_paper_figure_pool", origin), {
    method: "POST", headers, redirect: "error", signal: AbortSignal.timeout(15_000),
    body: JSON.stringify({
      p_paper_slug: paperSlug, p_pool: pool, p_expected_revision: expectedRevision,
      p_rows: rows.map(({ ordinal, src, alt, title, desc, paperVersion, citationLabel }) => ({
        ordinal, src, alt, title, desc, paper_version: paperVersion, citation_label: citationLabel ?? null,
      })),
    }),
  });
  if (!response.ok) throw new Error(`Figure publication failed with HTTP ${response.status}.`);
  const revision = await response.json();
  if (!Number.isSafeInteger(revision) || revision < 1) throw new Error("The figure publisher returned no valid revision.");
  return revision;
}
