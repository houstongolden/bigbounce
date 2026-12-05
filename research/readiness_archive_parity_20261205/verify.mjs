import { createHash } from "node:crypto";
import { isDeepStrictEqual } from "node:util";

const legacy = new URL("https://brilliant-panther-471.convex.cloud/api/query");
const project = new URL("https://bbpgclrvllykqlhasayv.supabase.co/rest/v1/");
const key = process.env.BIGBOUNCE_PUBLISHABLE_KEY;
if (!key?.startsWith("sb_publishable_")) throw Error("Expected a public Supabase API key");

async function convex(path) {
  const res = await fetch(legacy, {
    method: "POST", headers: { "content-type": "application/json" },
    body: JSON.stringify({ path, args: {}, format: "json" }), signal: AbortSignal.timeout(12000),
  });
  const data = await res.json();
  if (!res.ok || data.status !== "success") throw new Error(`${path}: HTTP ${res.status} ${data.status}`);
  return data.value;
}

async function sql(table, columns, order) {
  const target = new URL(table, project);
  target.searchParams.set("select", columns.join(","));
  target.searchParams.set("order", order);
  target.searchParams.set("limit", "1000");
  const res = await fetch(target, {
    headers: { apikey: key, prefer: "count=exact" }, redirect: "error", signal: AbortSignal.timeout(12000),
  });
  if (!res.ok) throw new Error(`${table}: HTTP ${res.status}`);
  const rows = await res.json();
  const total = Number(res.headers.get("content-range")?.split("/").at(-1));
  if (!Array.isArray(rows) || total !== rows.length) throw new Error(`${table}: incomplete read`);
  return rows;
}

const wave = {
  paperSlug: "paper_slug", paperId: "paper_id", waveLabel: "wave_label",
  dateISO: "date_iso", seq: "seq", genuinelyNewCount: "genuinely_new_count",
  cleanWaveStreak: "clean_wave_streak", openComputeCount: "open_compute_count",
  openVenueCount: "open_venue_count", verdicts: "verdicts", note: "note",
};
const rigor = {label:"label", dateISO:"date_iso", description:"description", source:"source"};

function view(row, fieldMap, source) {
  return Object.fromEntries(Object.entries(fieldMap).map(([field, col]) =>
    [field,row[source==="sql" ? col : field] ?? null]));
}

function canonical(value) {
  if (Array.isArray(value)) return value.map(canonical);
  if (value && typeof value === "object") return Object.fromEntries(
    Object.keys(value).sort().map(k=>[k,canonical(value[k])]));
  return value;
}

const digest = value => createHash("sha256").update(JSON.stringify(canonical(value))).digest("hex");

function compare(legacyRows, sqlRows, fields) {
  const left = new Map(legacyRows.map(row=>[row._id,view(row,fields,"convex")]));
  const right = new Map(sqlRows.map(row=>[row.convex_id,view(row,fields,"sql")]));
  if (left.size!==legacyRows.length || right.size!==sqlRows.length || right.has(null) || right.has(undefined))
    throw Error("Ambiguous stable identities");
  const shared = [...left.keys()].filter(id=>right.has(id));
  const same = shared.filter(id=>isDeepStrictEqual(left.get(id),right.get(id)));
  return {
    convexCount:left.size, supabaseCount:right.size, sharedCount:shared.length, equalProjections:same.length,
    leftOnly:left.size-shared.length, rightOnly:right.size-shared.length,
    mismatches: Object.fromEntries(Object.keys(fields).map(field=>[
      field,shared.filter(id=>!isDeepStrictEqual(left.get(id)[field],right.get(id)[field])).length
    ])),
    sameOrder:isDeepStrictEqual([...left.keys()],[...right.keys()]),
    convexSha256:digest([...left.values()]),
    supabaseSha256:digest([...right.values()]),
    convexOrderSha256:digest([...left.keys()]),
    supabaseOrderSha256:digest([...right.keys()]),
    latestDate:[...right.values()].map(x=>x.dateISO).sort().at(-1),
  };
}

const jobs = await Promise.allSettled([
  convex("readinessMetrics:listWaves"), convex("readinessMetrics:listRigorEvents"),
  sql("readiness_metrics", ["convex_id",...Object.values(wave)], "seq.asc,paper_id.asc,id.asc"),
  sql("rigor_events", ["convex_id",...Object.values(rigor)], "date_iso.asc,id.asc"),
]);
if (jobs.some(j=>j.status==="rejected")) {
  for (const j of jobs) {
    if(j.status==="rejected") console.error(j.reason.message);
    else console.log({availableRows:j.value.length});
  }
  process.exit(1);
}
const [oldWaves,oldRigor,waves,rigors] = jobs.map(x=>x.value);
console.log(JSON.stringify({verifiedAt:new Date().toISOString(), waves:compare(oldWaves,waves,wave),
  rigor:compare(oldRigor,rigors,rigor)},null,2));
const projections = [[oldWaves, waves, wave], [oldRigor, rigors, rigor]];
if (projections.some(([left, right, fields]) => {
  const comparison = compare(left, right, fields);
  return !comparison.sameOrder || comparison.equalProjections !== comparison.convexCount;
})) process.exitCode = 1;
