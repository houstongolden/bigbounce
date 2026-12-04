// Read-only release check. Requires Node >= 22.18 for native TypeScript imports.
import { isDeepStrictEqual } from "node:util";
import { readSqlPaperStates } from "../src/lib/sqlPaperStates.ts";

const env = process.env;
const rest =
  env.SUPABASE_REST_URL ||
  (env.NEXT_PUBLIC_SUPABASE_URL &&
    env.NEXT_PUBLIC_SUPABASE_URL.replace(/\/$/, "") + "/rest/v1");
const legacy = env.NEXT_PUBLIC_CONVEX_URL || env.CONVEX_URL;
if (!rest || !legacy || !env.NEXT_PUBLIC_SUPABASE_ANON_KEY)
  throw new Error(
    "Supply both public backend URLs and the anonymous Supabase key.",
  );
const [states, response] = await Promise.all([
  readSqlPaperStates(rest, env.NEXT_PUBLIC_SUPABASE_ANON_KEY),
  fetch(legacy.replace(/\/$/, "") + "/api/query", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      path: "papers:listAllPaperStates",
      args: {},
      format: "json",
    }),
  }),
]);
if (!response.ok) throw new Error("Legacy query failed: " + response.status);
const result = await response.json();
if (
  result.status !== "success" ||
  !Array.isArray(result.value) ||
  !result.value.length ||
  !states.length
)
  throw new Error("Missing public states");
const normalize = ({ source, ...state }) => state;
const sql = states.map(normalize);
const diffs = [];
if (
  !isDeepStrictEqual(
    sql.map((x) => x.slug),
    result.value.map((x) => x.slug),
  )
)
  diffs.push({
    field: "orderedSlugs",
    sql: sql.map((x) => x.slug),
    legacy: result.value.map((x) => x.slug),
  });
for (const state of sql) {
  const previous = result.value.find((row) => row.slug === state.slug) ?? {};
  for (const field of new Set([
    ...Object.keys(state),
    ...Object.keys(previous),
  ])) {
    if (!isDeepStrictEqual(state[field], previous[field]))
      diffs.push({
        slug: state.slug,
        field,
        sql: state[field],
        legacy: previous[field],
      });
  }
}
console.log(
  JSON.stringify(
    { sqlRows: sql.length, legacyRows: result.value.length, diffs },
    null,
    2,
  ),
);
if (diffs.length) process.exitCode = 1;
