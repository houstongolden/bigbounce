import { strict as assert } from "node:assert";
import { test } from "node:test";
import {
  derivePaperStates,
  readSqlPaperStates,
} from "../src/lib/sqlPaperStates.ts";

const paper = {
  id: 1,
  slug: "a",
  number: "10",
  short_title: "Example",
  status: "active",
  site_pdf_path: null,
  houston_sign_off: null,
  focus_areas: null,
  novelty: null,
  readiness_cap: 8,
};
const rows = {
  papers: [
    paper,
    {
      ...paper,
      id: 2,
      slug: "b",
      number: "2",
      houston_sign_off: "approved",
      readiness_cap: 0,
    },
  ],
  paper_versions: ["September 9, 2026", "2026-10-01", "October 1, 2026"].map(
    (datestamp, i) => ({
      id: i + 1,
      paper_slug: "a",
      datestamp,
      version: "v" + i,
      created_at: i,
    }),
  ),
  findings: ["BLOCKER", "MAJOR", "MINOR", "MINOR", "MINOR"].map(
    (classification, i) => ({
      id: i + 1,
      paper_slug: "a",
      classification,
      closure_status: i === 4 ? "closed" : "in-progress",
    }),
  ),
  pathc_caveats: [{ id: 1, paper_slug: "a", status: "deferred" }],
};
const snapshot = {
  papers: rows.papers,
  versions: rows.paper_versions,
  findings: rows.findings,
  caveats: rows.pathc_caveats,
};
function mock(doc) {
  return async (url, options) => {
    assert.equal(
      url,
      "https://example.org/rest/v1/rpc/public_portfolio_snapshot",
    );
    assert.deepEqual(options.headers, { apikey: "public-test" });
    return Response.json(doc);
  };
}
test("one complete snapshot preserves dates, ties, caps, penalties and sign-off", async () => {
  const [b, a] = await readSqlPaperStates(
    "https://example.org/rest/v1",
    "public-test",
    mock(snapshot),
  );
  assert.equal(b.slug, "b");
  assert.equal(b.currentVersion, null);
  assert.equal(b.readinessComputed, 100);
  assert.deepEqual(
    [a.openBlockers, a.openMajors, a.openMinors, a.openCaveats],
    [1, 1, 2, 1],
  );
  assert.equal(a.currentVersion, "v2");
  assert.equal(a.readinessComputed, 4);
  assert.equal(a.source, "supabase");
  assert.deepEqual(a.focusAreas, []);
  assert.equal(
    derivePaperStates([{ ...paper, readiness_cap: 0 }], [], [], [])[0]
      .readinessComputed,
    0,
  );
  assert.equal(
    derivePaperStates([{ ...paper, readiness_cap: null }], [], [], [])[0]
      .readinessComputed,
    96,
  );
});
test("empty or partial results fail closed", async () => {
  for (const doc of [
    null,
    {},
    { ...snapshot, papers: [] },
    { ...snapshot, versions: null },
    { ...snapshot, findings: [{ id: 1 }] },
  ]) {
    await assert.rejects(
      readSqlPaperStates(
        "https://example.org/rest/v1",
        "public-test",
        mock(doc),
      ),
    );
  }
});
