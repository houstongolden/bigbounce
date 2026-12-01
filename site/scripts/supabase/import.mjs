#!/usr/bin/env node
// Import the Convex snapshot (./snapshot/*.json) into Postgres via PostgREST, and
// seed paper_lineup. Idempotent: upserts on convex_id (or slug for paper_lineup).
//
// Env:
//   SUPABASE_REST_URL            e.g. http://127.0.0.1:3001 (local) — or
//   SUPABASE_URL                 hosted project URL; '/rest/v1' is appended
//   SUPABASE_SERVICE_ROLE_KEY    bearer/apikey for writes (required for hosted)
//   IMPORT_ONLY=a,b              limit to these tables
import { readdir, readFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const REST = (process.env.SUPABASE_REST_URL ||
  (process.env.SUPABASE_URL ? `${process.env.SUPABASE_URL.replace(/\/$/, "")}/rest/v1` : "")).replace(/\/$/, "");
if (!REST) { console.error("Set SUPABASE_REST_URL or SUPABASE_URL"); process.exit(1); }
const KEY = process.env.SUPABASE_SERVICE_ROLE_KEY;
const H = { "content-type": "application/json", ...(KEY ? { apikey: KEY, authorization: `Bearer ${KEY}` } : {}) };
const SNAP = join(dirname(fileURLToPath(import.meta.url)), "snapshot");
const only = process.env.IMPORT_ONLY?.split(",");

const snake = (k) => k.replace(/([a-z0-9])([A-Z])/g, "$1_$2").toLowerCase();

// Real column sets from PostgREST's OpenAPI document (so unknown fields are dropped, not fatal).
const spec = await (await fetch(`${REST}/`, { headers: { ...H, accept: "application/openapi+json" } })).json();
const cols = (t) => new Set(Object.keys(spec.definitions?.[t]?.properties ?? {}));

async function upsert(table, rows, onConflict) {
  for (let i = 0; i < rows.length; i += 500) {
    const chunk = rows.slice(i, i + 500);
    const keys = [...new Set(chunk.flatMap((r) => Object.keys(r)))];
    const body = chunk.map((r) => Object.fromEntries(keys.map((k) => [k, r[k] ?? null])));
    const res = await fetch(`${REST}/${table}?on_conflict=${onConflict}`, {
      method: "POST",
      headers: { ...H, prefer: "resolution=merge-duplicates,return=minimal" },
      body: JSON.stringify(body),
    });
    if (!res.ok) throw new Error(`${table} [${i}]: ${res.status} ${(await res.text()).slice(0, 300)}`);
  }
}

const counts = {};
const files = (await readdir(SNAP)).filter((f) => f.endsWith(".json") && !f.startsWith("_"));
for (const f of files) {
  const table = f.replace(/\.json$/, "");
  if (only && !only.includes(table)) continue;
  const rows = JSON.parse(await readFile(join(SNAP, f), "utf8"));
  if (!rows.length) { counts[table] = 0; continue; }
  const allowed = cols(table);
  if (!allowed.size) { console.error(`SKIP ${table}: not in schema`); continue; }
  const dropped = new Set();
  const mapped = rows.map((r) => {
    const o = {};
    for (const [k, v] of Object.entries(r)) {
      if (k === "_creationTime") continue;
      const c = k === "_id" ? "convex_id" : snake(k);
      if (!allowed.has(c)) { dropped.add(k); continue; }
      o[c] = v;
    }
    return o;
  });
  try {
    await upsert(table, mapped, "convex_id");
    counts[table] = mapped.length;
    if (dropped.size) console.warn(`  ${table}: dropped unknown fields ${[...dropped].join(",")}`);
  } catch (e) { console.error(`FAILED ${e.message}`); counts[table] = `FAILED`; }
}

// ── paper_lineup seed (approved 2026-11-30) ──
const SRC = "Houston approved lineup 2026-11-30";
const D = "2026-11-30";
const lineup = [
  { slug: "paper-a3m", rank: 1, role: "lead", venue: "JCAP (alt: PRD); P2 folded in", verdict: "approved", next_step: "strengthen then submit" },
  { slug: "paper-4p", rank: 2, role: "second", venue: "MNRAS or OJAp", verdict: "approved", next_step: "prepare submission" },
  { slug: "paper-su", rank: 3, role: "conditional", venue: "JCAP", verdict: "conditional", next_step: "only if an independent numerical check reproduces -5 vs -35/16" },
  { slug: "paper-1n", rank: 4, role: "note", venue: "arXiv note", verdict: "approved", next_step: "post arXiv note" },
  { slug: "paper-1b", rank: 5, role: "software", venue: "software DOI (namaster-proof)", verdict: "approved", next_step: "mint software DOI" },
  { slug: "paper-af", rank: 6, role: "data release", venue: "data release", verdict: "approved", next_step: "prepare data release" },
  { slug: "paper-2", rank: null, role: "folded", venue: "folded into paper-a3m", verdict: "retired as standalone", next_step: "content lives in paper-a3m" },
  { slug: "paper-1a", rank: null, role: "retired", venue: null, verdict: "retired as standalone", next_step: "content lives in the lineup above" },
  { slug: "paper-4", rank: null, role: "retired", venue: null, verdict: "retired as standalone", next_step: "content lives in paper-4p" },
  { slug: "paper-5", rank: null, role: "retired", venue: null, verdict: "retired as standalone", next_step: "content lives in the lineup above" },
  { slug: "paper-3", rank: null, role: "retired", venue: null, verdict: "retired as standalone", next_step: "content lives in the lineup above" },
].map((r) => ({ decided_at: D, decision_source: SRC, updated_at: new Date().toISOString(), ...r }));
if (!only || only.includes("paper_lineup")) {
  try { await upsert("paper_lineup", lineup, "slug"); counts.paper_lineup = lineup.length; }
  catch (e) { console.error(`FAILED ${e.message}`); counts.paper_lineup = "FAILED"; }
}
console.log(counts);
