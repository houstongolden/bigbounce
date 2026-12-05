#!/usr/bin/env node
/**
 * Seed `paper_figures` rows with status="candidate" from the
 * project-context/figure-candidates.json manifest.
 *
 * Complements tools/seed_paper_figures.mjs which seeds status="in-paper"
 * by parsing each paper's current .tex \includegraphics blocks.
 *
 * Candidates are figures that exist on disk + are scientifically valid
 * (not retracted) but are NOT yet \includegraphics-ed in the .tex.
 * Houston uses these on the paper detail page gallery to pick which
 * to re-add.
 *
 * Idempotent — re-running upserts by (paperSlug, ordinal). Candidate
 * ordinals start at 100 to avoid colliding with in-paper figures (1..N).
 *
 * Usage:  node tools/seed_paper_figure_candidates.mjs
 */
import { readFileSync, existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { figureBackend, writeFigureBatch } from "./figure-batch-writer.mjs";
import { candidateVersions, assertFresh } from "./candidate-versions.mjs";


const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const REPO = resolve(__dirname, "..");

function loadEnv() {
  const path = resolve(REPO, ".env.local");
  if (!existsSync(path)) return {};
  const out = {};
  for (const line of readFileSync(path, "utf8").split("\n")) {
    const m = line.match(/^([A-Z_][A-Z0-9_]*)=(.*)$/);
    if (m) out[m[1]] = m[2].trim();
  }
  return out;
}

async function main() {
  const env = figureBackend === "convex" ? loadEnv() : {};
  const url =
    process.env.NEXT_PUBLIC_CONVEX_URL ||
    env.NEXT_PUBLIC_CONVEX_URL ||
    env.CONVEX_URL;
  if (figureBackend === "convex" && !url) {
    console.error("No NEXT_PUBLIC_CONVEX_URL in env or .env.local — abort");
    process.exit(1);
  }

  const manifestPath = resolve(
    REPO,
    "project-context/figure-candidates.json",
  );
  const manifest = JSON.parse(readFileSync(manifestPath, "utf8"));

  const args = process.argv.slice(2);
  if (args.length && (args.length !== 2 || args[0] !== "--paper" ||
      !Object.hasOwn(manifest.candidates, args[1]))) {
    throw new Error("Use --paper with a paper slug present in the candidate manifest");
  }
  const selected = args.length ? [[args[1], manifest.candidates[args[1]]]] : Object.entries(manifest.candidates);

  let client, api, comparison;
  let liveVersions = {};
  if (figureBackend === "supabase") {
    const result = await candidateVersions(selected.map(([slug]) => slug));
    liveVersions = result.versions;
    comparison = result.witness;
  } else {
    const { ConvexHttpClient } = await import("convex/browser");
    ({ api } = await import("../convex/_generated/api.js"));
    client = new ConvexHttpClient(url);
    try {
      const live = await client.query(api.papers.listAllPaperStates);
      for (const p of live || []) liveVersions[p.slug] = p.currentVersion || "live";
    } catch (e) {
      console.warn("[candidates] could not read live paper versions:", e.message);
    }
  }

  let total = 0;
  for (const [slug, candidates] of selected) {
    const batch = [];
    const version = liveVersions[slug] || "candidate-pool";
    console.log(`\n${slug} (${version}): ${candidates.length} candidates`);
    for (const c of candidates) {
      // Sanity: confirm the asset exists under site/public.
      const assetPath = resolve(
        REPO,
        "site/public" + c.src,
      );
      if (!existsSync(assetPath)) {
        if (figureBackend === "supabase") throw new Error("Missing asset: " + c.src);
        console.warn(`  SKIP #${c.ordinal} ${c.title} — missing asset ${c.src}`);
        continue;
      }
      try {
        const row = {
          paperSlug: slug,
          ordinal: c.ordinal,
          src: c.src,
          alt: c.alt,
          title: c.title,
          desc: c.desc,
          paperVersion: version,
          status: "candidate",
        };
        if (figureBackend === "supabase") batch.push(row);
        else await client.mutation(api.figures.upsertByOrdinal, row);
        if (figureBackend === "convex") console.log(`  OK   #${c.ordinal} ${c.title}`);
        total++;
      } catch (e) {
        console.error(`  FAIL #${c.ordinal} ${c.title}: ${e.message}`);
      }
    }
    if (figureBackend === "supabase") {
      assertFresh(comparison);
      await writeFigureBatch(slug, "candidate", batch);
    }
  }

  console.log(`\nProcessed ${total} candidate figures across ${selected.length} papers.`);
}

main().catch((e) => {
  console.error(e);
  process.exit(1);
});
