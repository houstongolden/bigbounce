import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

export function resolveFigureWriter(env) {
  const authority = env.FIGURE_AUTHORITY || "convex";
  if (!["convex", "supabase"].includes(authority)) throw new Error("Invalid FIGURE_AUTHORITY");
  const writer = env.FIGURE_WRITE_SOURCE || authority;
  if (!["convex", "supabase"].includes(writer)) throw new Error("Invalid FIGURE_WRITE_SOURCE");
  if (authority === "supabase" && writer === "convex") throw new Error("Legacy figure writes disabled");
  return writer;
}
export const figureBackend = resolveFigureWriter(process.env);

export async function writeFigureBatch(paper, kind, rows) {
  const url = process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!url || !key) throw new Error("Supabase writer needs SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY");
  const input = createHash("sha256").update(JSON.stringify(rows)).digest("hex");
  const path = process.env.FIGURE_BATCH_APPROVAL;
  const approval = path && JSON.parse(readFileSync(path, "utf8"))[kind]?.[paper];
  if (path && (approval?.input !== input || !/^[a-f0-9]{64}$/.test(approval?.expected) || !Array.isArray(approval?.retract)))
    throw new Error("Missing reviewed checksum or retraction list for " + paper);
  const response = await fetch(new URL("/rest/v1/rpc/sync_figure_batch", url), {
    method: "POST",
    headers: { apikey: key, Authorization: "Bearer " + key, "Content-Type": "application/json" },
    body: JSON.stringify({ p_paper: paper, p_kind: kind, p_rows: rows,
      p_expected: approval?.expected ?? null, p_retract: approval?.retract ?? [] }),
  });
  if (!response.ok) throw new Error("Figure RPC failed for " + paper + ": " + response.status + " " + await response.text());
  console.log(JSON.stringify({ paper, kind, input, ...await response.json() }));
}
