#!/usr/bin/env node
// Export public Convex query results to site/scripts/supabase/snapshot/<table>.json
// Raw rows (keeps _id / _creationTime). Tolerates per-table failure.
// Skipped bulk/private tables: galaxies, spectral_results, chat_messages, page_views.
import { mkdir, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const URL_BASE = process.env.CONVEX_URL || "https://brilliant-panther-471.convex.cloud";
const OUT = join(dirname(fileURLToPath(import.meta.url)), "snapshot");

async function q(path, args = {}) {
  const r = await fetch(`${URL_BASE}/api/query`, {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify({ path, args, format: "json" }),
  });
  const j = await r.json();
  if (j.status !== "success") throw new Error(`${path}: ${j.errorMessage || JSON.stringify(j).slice(0, 200)}`);
  return j.value;
}
// Grouped results ({slug: rows[]}) are flattened to a single row list.
const arr = (v) => {
  if (Array.isArray(v)) return v;
  if (v == null) return [];
  const vals = Object.values(v);
  if (vals.length && vals.every(Array.isArray)) return vals.flat();
  return [v];
};
const results = {};
const failures = [];
async function table(name, fn) {
  try {
    const rows = arr(await fn());
    results[name] = rows;
    await writeFile(join(OUT, `${name}.json`), JSON.stringify(rows));
    console.log(`${name}: ${rows.length}`);
  } catch (e) {
    failures.push(`${name}: ${e.message}`);
    console.error(`FAILED ${name}: ${e.message}`);
  }
}
const dedupe = (rows) => [...new Map(rows.map((r) => [r._id, r])).values()];
const perKey = async (path, argName, keys) => {
  const out = [];
  for (const k of keys) {
    try { out.push(...arr(await q(path, { [argName]: k }))); }
    catch (e) { failures.push(`${path}[${k}]: ${e.message}`); }
  }
  return dedupe(out);
};

await mkdir(OUT, { recursive: true });
await table("papers", () => q("papers:list"));
const slugs = (results.papers || []).map((p) => p.slug);
await table("paper_versions", () => perKey("paperVersions:listForPaper", "paperSlug", slugs));
await table("paper_figures", () => q("figures:listAll"));
await table("papers_external_reviews", () => q("externalReviews:listAll"));
await table("activity_feed", () => q("activityFeed:list", { limit: 5000 }));
await table("r_rounds", () => perKey("rRounds:listForPaper", "paperSlug", slugs));
await table("findings", () => perKey("findings:listForPaper", "paperSlug", slugs));
await table("papers_notables", () => q("notables:listAll"));
await table("pathc_caveats", () => perKey("pathcCaveats:listForPaper", "paperSlug", slugs));
await table("readiness_metrics", () => q("readinessMetrics:listWaves"));
await table("rigor_events", () => q("readinessMetrics:listRigorEvents"));
await table("pods", () => q("pods:list"));
await table("tasks", () => q("tasks:list"));
await table("pipeline_state", () => q("pipelineState:all"));
const pids = (results.pipeline_state || []).map((p) => p.pipelineId);
await table("checklist_items", () => perKey("checklist:byPipeline", "pipelineId", pids));
await table("reviews", () => perKey("reviews:byPipeline", "pipelineId", pids));
await table("models", () => perKey("models:byPipeline", "pipelineId", pids));
await table("mcmc_status", () => q("mcmcStatus:latest"));
// Computed (not a table) — kept for reference only.
try {
  await writeFile(join(OUT, "_publication_status.json"), JSON.stringify(await q("publicationStatus:get")));
} catch (e) { failures.push(`publicationStatus:get: ${e.message}`); }
console.log(failures.length ? `\nFailures:\n${failures.join("\n")}` : "\nNo failures");
