type ArchiveWave = {
  paper_slug: string;
  date_iso: string;
  verdicts: { verdict: string }[];
};

type ArchiveEvent = {
  label: string;
  date_iso: string;
  description: string;
};

export type ReadinessArchive = {
  firstWaveDate: string;
  lastWaveDate: string;
  waveCount: number;
  papers: {
    slug: string;
    lastWaveDate: string;
    waveCount: number;
    recordedVerdicts: number;
    failedLegs: number;
  }[];
  events: ArchiveEvent[];
};

const verdicts = new Set(["reject", "major-revisions", "minor-revisions", "accept", "failed"]);

function record(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function date(value: unknown): value is string {
  return typeof value === "string" &&
    /^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))?$/.test(value) &&
    Number.isFinite(Date.parse(value));
}

const utcDay = (value: string) => new Date(value).toISOString().slice(0, 10);

function wave(value: unknown): value is ArchiveWave {
  return record(value) && typeof value.paper_slug === "string" &&
    /^paper-[a-z0-9-]+$/.test(value.paper_slug) && date(value.date_iso) &&
    Array.isArray(value.verdicts) && value.verdicts.every(leg =>
      record(leg) && typeof leg.verdict === "string" && verdicts.has(leg.verdict));
}

function event(value: unknown): value is ArchiveEvent {
  return record(value) && typeof value.label === "string" && date(value.date_iso) &&
    typeof value.description === "string";
}

export function summarizeReadinessArchive(waves: unknown, events: unknown): ReadinessArchive | null {
  if (!Array.isArray(waves) || !waves.length || !waves.every(wave) ||
      !Array.isArray(events) || !events.every(event)) return null;

  const papers = new Map<string, ReadinessArchive["papers"][number]>();
  const dates = waves.map(row => utcDay(row.date_iso)).sort();
  for (const row of waves) {
    const day = utcDay(row.date_iso);
    const summary = papers.get(row.paper_slug) ?? {
      slug: row.paper_slug, lastWaveDate: day, waveCount: 0,
      recordedVerdicts: 0, failedLegs: 0,
    };
    summary.waveCount++;
    summary.failedLegs += row.verdicts.filter(leg => leg.verdict === "failed").length;
    summary.recordedVerdicts += row.verdicts.filter(leg => leg.verdict !== "failed").length;
    if (day > summary.lastWaveDate) summary.lastWaveDate = day;
    papers.set(row.paper_slug, summary);
  }
  return {
    firstWaveDate: dates[0], lastWaveDate: dates[dates.length - 1], waveCount: waves.length,
    papers: [...papers.values()].sort((a, b) => a.slug.localeCompare(b.slug)), events,
  };
}

async function readComplete(rest: string, key: string, tableQuery: string): Promise<unknown[]> {
  const response = await fetch(`${rest.replace(/\/$/, "")}/${tableQuery}`, {
    headers: {
      apikey: key,
      ...(key.startsWith("sb_publishable_") ? {} : { Authorization: `Bearer ${key}` }),
      Prefer: "count=exact",
    },
    // This page is statically exported. Next fetches the archive at build time.
    redirect: "error",
    signal: AbortSignal.timeout(5000),
  });
  if (!response.ok) throw new Error(`Archive request failed with HTTP ${response.status}`);
  const rows: unknown = await response.json();
  const total = response.headers.get("content-range")?.split("/").at(-1);
  if (!Array.isArray(rows) || !total || Number(total) !== rows.length) {
    throw new Error("Incomplete archive response");
  }
  return rows;
}

export async function getReadinessArchive(): Promise<ReadinessArchive | null> {
  const origin = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const rest = process.env.SUPABASE_REST_URL || (origin && origin.replace(/\/$/, "") + "/rest/v1");
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
  if (!rest || !key || key.startsWith("sb_secret_") || process.env.DATA_SOURCE === "snapshot") return null;

  try {
    // Import id preserves Convex creation order inside equal (seq, paper_id) groups.
    const [waves, events] = await Promise.all([
      readComplete(rest, key, "readiness_metrics?select=paper_slug,date_iso,verdicts&order=seq.asc,paper_id.asc,id.asc"),
      readComplete(rest, key, "rigor_events?select=label,date_iso,description&order=date_iso.asc,id.asc"),
    ]);
    return summarizeReadinessArchive(waves, events);
  } catch {
    return null;
  }
}
