export type ComputeObservation = {
  observed_at: string;
  running_pods: number;
  hourly_cost_usd: number;
};

export function isPublicComputeKey(key: string): boolean {
  if (key.startsWith("sb_publishable_")) return true;
  try {
    const payload = key.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
    return JSON.parse(atob(payload)).role === "anon";
  } catch {
    return false;
  }
}

export const observationFreshnessMs = 15 * 60 * 1000;

export async function getComputeObservation(rest: string, key: string): Promise<ComputeObservation | null> {
  if (!rest || !key || !isPublicComputeKey(key)) return null;
  const publishable = key.startsWith("sb_publishable_");
  try {
    const response = await fetch(rest.replace(/\/$/, "") +
      "/compute_observation?select=observed_at,running_pods,hourly_cost_usd", {
      headers: { apikey: key, ...(publishable ? {} : { Authorization: `Bearer ${key}` }) },
      signal: AbortSignal.timeout(5000),
      cache: "no-store",
    });
    if (!response.ok) return null;
    const rows = await response.json();
    if (!Array.isArray(rows) || rows.length !== 1 || !rows[0]) return null;
    const row: Partial<ComputeObservation> = rows[0];
    const age = typeof row.observed_at === "string" ? Date.now() - Date.parse(row.observed_at) : NaN;
    if (!(age >= 0 && age <= observationFreshnessMs) ||
        typeof row.running_pods !== "number" || !Number.isSafeInteger(row.running_pods) || row.running_pods < 0 ||
        typeof row.hourly_cost_usd !== "number" || !Number.isFinite(row.hourly_cost_usd) ||
        row.hourly_cost_usd < 0 || row.hourly_cost_usd > 1_000_000 ||
        (row.running_pods === 0 && row.hourly_cost_usd !== 0)) return null;
    return row as ComputeObservation;
  } catch {
    return null;
  }
}
