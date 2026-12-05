import type { ActivityEvent, ActivitySummary } from "./liveActivity";

type ActivitySnapshot = { events: ActivityEvent[]; summary: ActivitySummary };

function isCount(value: unknown): value is number {
  return typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
}

function isEvent(row: unknown): row is ActivityEvent {
  if (!row || typeof row !== "object") return false;
  const event = row as Partial<ActivityEvent>;
  return typeof event.id === "string" && typeof event.kind === "string" &&
    (event.paperSlug === null || (typeof event.paperSlug === "string" && /^paper-[a-z0-9]+$/.test(event.paperSlug))) &&
    typeof event.headline === "string" && typeof event.detail === "string" &&
    typeof event.colorHint === "string" && isCount(event.timestamp) && event.timestamp < 8.64e15;
}

function isSummary(summary: Partial<ActivitySummary> | null | undefined): summary is ActivitySummary {
  return Boolean(summary && isCount(summary.paperVersions) && isCount(summary.rRounds) &&
    isCount(summary.findings?.total) && isCount(summary.findings?.closed) && isCount(summary.findings?.open) &&
    isCount(summary.caveats?.total) && isCount(summary.caveats?.closed) && isCount(summary.caveats?.open) &&
    isCount(summary.pods?.total) && isCount(summary.pods?.running));
}

export async function readSqlActivity(rest: string, anon: string, limit: number): Promise<ActivitySnapshot> {
  if (anon.startsWith("sb_secret_")) throw new Error("Activity requires a public key");
  const response = await fetch(rest.replace(/\/$/, "") + "/rpc/public_activity_snapshot", {
    method: "POST",
    headers: {
      apikey: anon,
      ...(anon.startsWith("sb_publishable_") ? {} : { Authorization: `Bearer ${anon}` }),
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ p_limit: limit }),
    signal: AbortSignal.timeout(5000),
  });
  if (!response.ok) throw new Error(`Activity snapshot unavailable (${response.status})`);
  const payload = await response.json() as Partial<ActivitySnapshot> | null;
  if (!payload || !Array.isArray(payload.events) || !payload.events.every(isEvent) || !isSummary(payload.summary)) {
    throw new Error("Malformed activity snapshot");
  }
  return { events: payload.events, summary: payload.summary };
}
