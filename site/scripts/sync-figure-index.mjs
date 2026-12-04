import { readFileSync, renameSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const site = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const labels = new Map([
  ["paper-1a", "Paper 1A — ECH Channel-Level Closure (4 Dark-Energy Routes)"],
  [
    "paper-1b",
    "Paper 1B — namaster-proof Software Verification (Exact pseudo-Cℓ Windows)",
  ],
  ["paper-2", "Paper 2 — Matter-Bounce f_NL SPHEREx Forecast"],
  ["paper-3", "Paper 3 — Supporting Data Release · DESI Public-ID Recovery"],
  [
    "paper-4",
    "Paper 4 — Galaxy Chirality Catalog (8.47M Galaxies, 890,069 High-Confidence)",
  ],
  ["paper-5", "Paper 5 — DESI Chirality × Cosmic-Web Environment"],
]);
const select =
  "_id:convex_id,addedAt:added_at,paperSlug:paper_slug,ordinal,src,alt,title,desc,paperVersion:paper_version,citationLabel:citation_label,status";

export async function supabaseRows(rest, anon, request = fetch, { publishedOnly = false, figureId } = {}) {
  const url = new URL(rest.replace(/\/$/, "") + "/paper_figures");
  url.searchParams.set("select", select);
  url.searchParams.set("order", "paper_slug.asc,ordinal.asc,id.asc");
  if (publishedOnly) {
    url.searchParams.set("paper_slug", `in.(${[...labels.keys()].join(",")})`);
    url.searchParams.set("or", "(status.is.null,status.in.(in-paper,candidate))");
  }
  if (figureId !== undefined) {
    if (!publishedOnly || typeof figureId !== "string" || !figureId.length)
      throw new Error("Expected a nonempty public figure ID");
    url.searchParams.set("convex_id", "eq." + figureId);
  }
  const rows = [];
  let total;
  do {
    const start = rows.length;
    const response = await request(url, {
      headers: {
        ...(anon ? { apikey: anon } : {}),
        Range: `${start}-${start + 499}`,
        Prefer: "count=exact",
      },
      signal: AbortSignal.timeout(20000),
    });
    if (!response.ok) throw new Error(`PostgREST HTTP ${response.status}`);
    const range = response.headers.get("content-range");
    const page = await response.json();
    if (
      range === "*/0" &&
      start === 0 &&
      Array.isArray(page) &&
      page.length === 0
    )
      return [];
    const match = /^(\d+)-(\d+)\/(\d+)$/.exec(range || "");
    if (
      !Array.isArray(page) ||
      !match ||
      Number(match[1]) !== start ||
      Number(match[2]) !== start + page.length - 1 ||
      !page.length ||
      (total !== undefined && Number(match[3]) !== total)
    )
      throw new Error("Incomplete figure range");
    total = Number(match[3]);
    if (publishedOnly && page.some(row => !labels.has(row.paperSlug) ||
        ![null, "in-paper", "candidate"].includes(row.status)))
      throw new Error("Unexpected record in public figure page");
    rows.push(...page);
  } while (rows.length < total);
  if (rows.length !== total) throw new Error("Inconsistent figure count");
  if (figureId !== undefined && (rows.length > 1 || rows.some(row => row._id !== figureId)))
    throw new Error("Ambiguous or incorrect figure identity");
  return rows;
}

export function sectionsFromRows(rows) {
  const groups = new Map();
  for (const row of rows) {
    if (row.status === "retracted") continue;
    if (
      !Number.isFinite(row.ordinal) ||
      ["paperSlug", "src", "alt", "title", "desc", "paperVersion"].some(
        (k) => typeof row[k] !== "string",
      )
    )
      throw new Error("Invalid figure record");
    if (!groups.has(row.paperSlug)) groups.set(row.paperSlug, []);
    groups.get(row.paperSlug).push(row);
  }
  const sections = [];
  for (const [slug, title] of labels) {
    const data = groups.get(slug) || [];
    if (!data.length) continue;
    const items = data
      .sort((a, b) => a.ordinal - b.ordinal)
      .map((row) => ({
        src: row.src,
        alt: row.alt,
        number:
          row.status === "candidate"
            ? `Candidate #${row.ordinal - 100}`
            : row.citationLabel
              ? `Figure ${row.ordinal} (${row.citationLabel})`
              : `Figure ${row.ordinal}`,
        title: row.title,
        desc: row.desc,
        source: `${title.split("—")[0].trim()} · ${row.status === "candidate" ? "candidate pool" : row.paperVersion}`,
      }));
    sections.push({
      title,
      count: `${items.length} figure${items.length === 1 ? "" : "s"}`,
      items,
    });
  }
  return sections;
}

export function supabaseEndpoint(env) {
  return (
    env.SUPABASE_REST_URL ||
    (env.NEXT_PUBLIC_SUPABASE_URL &&
      env.NEXT_PUBLIC_SUPABASE_URL.replace(/\/$/, "") + "/rest/v1")
  );
}

export async function legacyRows(env, request = fetch) {
  const origin =
    env.CONVEX_URL ||
    env.NEXT_PUBLIC_CONVEX_URL ||
    "https://brilliant-panther-471.convex.cloud";
  const resp = await request(origin.replace(/\/$/, "") + "/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ path: "figures:listAll", args: {}, format: "json" }),
    signal: AbortSignal.timeout(20000),
  });
  if (!resp.ok) throw new Error(`Convex HTTP ${resp.status}`);
  const result = await resp.json();
  if (
    result.status !== "success" ||
    typeof result.value !== "object" ||
    !result.value ||
    Array.isArray(result.value) ||
    Object.values(result.value).some((group) => !Array.isArray(group))
  )
    throw new Error("Invalid Convex response");
  return Object.values(result.value).flat();
}

export async function readFigureIndex(env = process.env, request = fetch) {
  const authority = env.FIGURE_AUTHORITY || "convex";
  if (!["convex", "supabase"].includes(authority)) throw new Error("Invalid FIGURE_AUTHORITY");
  if (authority === "supabase") {
    if (env.FIGURE_INDEX_SOURCE && env.FIGURE_INDEX_SOURCE !== "supabase")
      throw new Error("Figure reader conflicts with Supabase authority");
    const rest = supabaseEndpoint(env);
    if (!rest) throw new Error("Missing authoritative PostgREST endpoint");
    // Fail the build on an incomplete authoritative read; the deployed static release stays available.
    const rows = await supabaseRows(rest, env.NEXT_PUBLIC_SUPABASE_ANON_KEY, request, { publishedOnly: true });
    const { indexFigureRows } = await import("./plan-figure-sync.mjs");
    indexFigureRows(rows);
    return { source: "supabase", readMode: "supabase-primary", sections: sectionsFromRows(rows) };
  }
  // Production serves the SQL projection only after the current writer agrees
  // on every row. Local builds, explicit snapshots and rollback overrides retain their modes.
  const productionBuild = env.VERCEL_ENV === "production";
  const defaultSource = env.DATA_SOURCE === "snapshot" ? "snapshot"
    : productionBuild ? "supabase" : "convex";
  let source = env.FIGURE_INDEX_SOURCE || defaultSource;
  const requireLiveWriter = productionBuild && source === "supabase";
  if (!["snapshot", "convex", "supabase"].includes(source))
    throw new Error("Invalid FIGURE_INDEX_SOURCE");
  let sections;
  let readMode = source === "snapshot" ? "snapshot-selected" : "convex-primary";
  try {
    if (source !== "snapshot") {
      const legacy = await legacyRows(env, request);
      sections = sectionsFromRows(legacy);
      if (source === "supabase") {
        // The existing figure seeders still publish to Convex. A mismatch keeps the legacy projection.
        try {
          const rest = supabaseEndpoint(env);
          if (!rest) throw new Error("Missing PostgREST endpoint");
          const mirror = await supabaseRows(
            rest,
            env.NEXT_PUBLIC_SUPABASE_ANON_KEY,
            request,
          );
          const { planFigureSync } = await import("./plan-figure-sync.mjs");
          if (planFigureSync(legacy, mirror).matches) {
            sections = sectionsFromRows(mirror);
            readMode = "supabase-verified-mirror";
          } else {
            console.warn("[figure-index] Figure mirror differs from active writer; using verified legacy read");
            source = "convex";
            readMode = "convex-after-mirror-drift";
          }
        } catch (error) {
          console.warn(
            `[figure-index] ${error.message}; using verified legacy read`,
          );
          source = "convex";
          readMode = "convex-after-mirror-error";
        }
      }
    }
  } catch (error) {
    if (requireLiveWriter) throw new Error("Live authoritative figure read unavailable", {cause:error});
    console.warn(
      `[figure-index] ${source} unavailable (${error.message}); using committed snapshot`,
    );
    source = "snapshot";
    readMode = "snapshot-after-legacy-error";
  }
  if (source === "snapshot")
    sections = sectionsFromRows(
      JSON.parse(
        readFileSync(
          resolve(site, "scripts/supabase/snapshot/paper_figures.json"),
          "utf8",
        ),
      ),
    );
  return { source, readMode, sections };
}

export async function syncFigureIndex(env = process.env) {
  const { source, readMode, sections } = await readFigureIndex(env);
  const output = resolve(site, "src/data/figures.ts");
  const header =
    "// Generated by scripts/sync-figure-index.mjs.\n" +
    "export interface Figure { src: string; alt: string; number: string; title: string; desc: string; source: string }\n" +
    "export interface FigureSection { title: string; count: string; items: Figure[] }\n";
  const temp = output + "." + process.pid + ".tmp";
  writeFileSync(
    temp,
    header +
      `export const figureIndexSource = ${JSON.stringify(source)};\nexport const figureIndexReadMode = ${JSON.stringify(readMode)};\nexport const figureSections: FigureSection[] = ${JSON.stringify(sections, null, 2)};\n`,
  );
  renameSync(temp, output);
  console.log(
    `[figure-index] ${source}: ${sections.reduce((n, s) => n + s.items.length, 0)} public figures`,
  );
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(resolve(process.argv[1])).href
)
  await syncFigureIndex();
