import { readSqlActivity } from "./sqlActivity";

/** Public paper and compute activity from the configured research backend. */
export type ActivityEvent = {
  id: string;
  kind: string;
  paperSlug: string | null;
  headline: string;
  detail: string;
  timestamp: number;
  colorHint: string;
};

export type ActivitySummary = {
  paperVersions: number;
  rRounds: number;
  findings: { total: number; closed: number; open: number };
  caveats: { total: number; closed: number; open: number };
  pods: { total: number; running: number };
};

// Convex is legacy: only read when DATA_SOURCE=convex (Supabase is the default source).
const CONVEX_URL =
  process.env.DATA_SOURCE === "convex"
    ? process.env.NEXT_PUBLIC_CONVEX_URL || process.env.CONVEX_URL || ""
    : "";

export async function getRecentActivity(limit = 200): Promise<{
  events: ActivityEvent[];
  summary: ActivitySummary | null;
  source: "supabase" | "convex" | "static-fallback";
  /** Epoch ms when the feed was fetched — used to clamp future-skewed event rows. */
  fetchedAt: number;
}> {
  const fetchedAt = Date.now();
  if (!["convex", "snapshot"].includes(process.env.DATA_SOURCE ?? "")) {
    const origin = process.env.NEXT_PUBLIC_SUPABASE_URL;
    const rest = process.env.SUPABASE_REST_URL || (origin && origin.replace(/\/$/, "") + "/rest/v1");
    const anon = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
    if (rest && anon) {
      try {
        const { events, summary } = await readSqlActivity(rest, anon, limit);
        return { events, summary, source: "supabase", fetchedAt };
      } catch (error) {
        console.warn("[liveActivity] Public SQL activity read failed:", error);
      }
    }
  }
  if (!CONVEX_URL) {
    return { events: [], summary: null, source: "static-fallback", fetchedAt };
  }
  try {
    const { ConvexHttpClient } = await import("convex/browser");
    const client = new ConvexHttpClient(CONVEX_URL);
    const events = (await client.query(
      "activityRollup:recent" as unknown as Parameters<typeof client.query>[0],
      { limit }
    )) as ActivityEvent[];
    const summary = (await client.query(
      "activityRollup:summary" as unknown as Parameters<typeof client.query>[0],
      {}
    )) as ActivitySummary;
    return { events, summary, source: "convex", fetchedAt };
  } catch (err) {
    console.warn("[liveActivity] Convex fetch failed:", err);
    return { events: [], summary: null, source: "static-fallback", fetchedAt };
  }
}
