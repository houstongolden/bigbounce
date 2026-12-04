import { createHash } from "node:crypto";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const fields = [
  "_id",
  "paperSlug",
  "ordinal",
  "src",
  "alt",
  "title",
  "desc",
  "paperVersion",
  "citationLabel",
  "status",
  "addedAt",
];

export function indexFigureRows(rows) {
  const byKey = new Map(),
    ids = new Set();
  for (const raw of rows) {
    const row = Object.fromEntries(fields.map((k) => [k, raw[k] ?? null]));
    const key = JSON.stringify([row.paperSlug, row.ordinal]);
    if (
      !row._id ||
      !row.paperSlug ||
      !Number.isFinite(row.ordinal) ||
      byKey.has(key) ||
      ids.has(row._id)
    )
      throw new Error("Missing or duplicate figure identity");
    byKey.set(key, row);
    ids.add(row._id);
  }
  return byKey;
}

function digest(index) {
  const rows = Array.from(index.keys())
    .sort()
    .map((k) => index.get(k));
  return createHash("sha256").update(JSON.stringify(rows)).digest("hex");
}

export function planFigureSync(sourceRows, targetRows) {
  const source = indexFigureRows(sourceRows),
    target = indexFigureRows(targetRows),
    changes = [];
  for (const key of [...new Set([...source.keys(), ...target.keys()])].sort()) {
    const desired = source.get(key),
      current = target.get(key);
    if (
      desired &&
      current &&
      JSON.stringify(desired) === JSON.stringify(current)
    )
      continue;
    let action;
    if (!desired) action = "review_absence";
    else if (!current)
      action = desired.status === "retracted" ? "record_retraction" : "insert";
    else if (desired.status === "retracted" && current.status !== "retracted")
      action = "retract";
    else if (current.status === "retracted" && desired.status !== "retracted")
      action = "review_restoration";
    else if (current._id !== desired._id) action = "rebind_reseeded_id";
    else action = "update";
    changes.push({
      identity: JSON.parse(key),
      action,
      changed_fields:
        desired && current
          ? fields.filter((f) => desired[f] !== current[f])
          : [],
    });
  }
  return {
    mode: "read-only",
    matches: changes.length === 0,
    source_count: source.size,
    target_count: target.size,
    source_sha256: digest(source),
    target_sha256: digest(target),
    changes,
  };
}

if (
  process.argv[1] &&
  import.meta.url === pathToFileURL(resolve(process.argv[1])).href
) {
  const { legacyRows, supabaseRows, supabaseEndpoint } =
    await import("./sync-figure-index.mjs");
  const rest = supabaseEndpoint(process.env);
  if (!rest)
    throw new Error("Set the public Supabase URL or local PostgREST override");
  const [source, target] = await Promise.all([
    legacyRows(process.env),
    supabaseRows(rest, process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY),
  ]);
  const receipt = planFigureSync(source, target);
  console.log(JSON.stringify(receipt, null, 2));
  if (!receipt.matches) process.exitCode = 2;
}
