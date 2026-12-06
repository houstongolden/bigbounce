import assert from "node:assert/strict";
import test from "node:test";
import { figurePublicationArgs, publishFigurePool } from "../../tools/publish_supabase_figure_pool.mjs";

const plan = {
  paperSlug: "paper-3", pool: "in-paper", expectedRevision: 2,
  rows: [{ ordinal: 1, src: "/images/new.png", title: "New plot", alt: "Plot", desc: "Caption", paperVersion: "v2" }],
};
const fixtureEnv = {
  BIGBOUNCE_FIGURES_SUPABASE_URL: "https://example.invalid",
  BIGBOUNCE_FIGURES_SUPABASE_PUBLISHER_KEY: "sb_secret_local_fixture",
};

test("accepts one explicit paper and compare-and-swap revision", () => {
  assert.deepEqual(figurePublicationArgs(["--expected-revision", "2", "--paper", "paper-3"]), {
    paperSlug: "paper-3", expectedRevision: 2,
  });
  assert.throws(() => figurePublicationArgs(["--paper", "paper-3"]), /expected-revision/);
  assert.throws(() => figurePublicationArgs(["--paper", "paper-3", "--expected-revision", "-1"]), /expected-revision/);
});

test("sends one complete pool to the expected RPC and preserves conflict status", async () => {
  let calls = 0;
  const captured = async (url, options) => {
    calls++;
    assert.equal(url.href, "https://example.invalid/rest/v1/rpc/publish_paper_figure_pool");
    assert.equal(options.method, "POST");
    assert.equal(options.redirect, "error");
    assert.deepEqual(JSON.parse(options.body), {
      p_paper_slug: "paper-3", p_pool: "in-paper", p_expected_revision: 2,
      p_rows: [{ ordinal: 1, src: "/images/new.png", title: "New plot", alt: "Plot", desc: "Caption",
        paper_version: "v2", citation_label: null }],
    });
    return Response.json(3);
  };
  assert.equal(await publishFigurePool(plan, fixtureEnv, captured), 3);
  assert.equal(calls, 1);
  await assert.rejects(publishFigurePool(plan, fixtureEnv, async () => Response.json({}, { status: 409 })), /HTTP 409/);
  await assert.rejects(publishFigurePool({ ...plan, rows: [] }, fixtureEnv, captured), /Empty publish refused/);
  assert.equal(calls, 1);
});
