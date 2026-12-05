import assert from "node:assert/strict";
import { test } from "node:test";
import { loadSupabaseFigures, usesSupabaseFigures } from "../src/lib/supabaseFigures.ts";

const candidate = {
  paper_slug: "paper-3", ordinal: 101, src: "/images/example.png",
  alt: "alt", title: "title", desc: "caption", paper_version: "v3",
  citation_label: null, status: "candidate",
};

test("Supabase figure reads keep empty, retracted and unavailable states distinct", async (context) => {
  delete process.env.BIGBOUNCE_FIGURES_SOURCE;
  assert.equal(usesSupabaseFigures(), false);
  process.env.BIGBOUNCE_FIGURES_SOURCE = "supabase";
  process.env.BIGBOUNCE_FIGURES_SUPABASE_URL = "https://example.supabase.co";
  process.env.BIGBOUNCE_FIGURES_SUPABASE_PUBLISHABLE_KEY = "sb_publishable_fixture";
  assert.equal(usesSupabaseFigures(), true);

  const mock = context.mock.method(globalThis, "fetch");
  const send = (rows, range) => mock.mock.mockImplementation(async (url, options) => {
    assert.equal(url.pathname, "/rest/v1/paper_figures");
    assert.equal(url.searchParams.get("or"), "(status.is.null,status.neq.retracted)");
    assert.equal(url.searchParams.get("paper_slug"), "eq.paper-3");
    assert.equal(options.cache, "no-store");
    return Response.json(rows, { headers: { "Content-Range": range } });
  });

  send([candidate], "0-0/1");
  assert.deepEqual(await loadSupabaseFigures("paper-3"), [{
    paperSlug: "paper-3", ordinal: 101, src: "/images/example.png", alt: "alt",
    title: "title", desc: "caption", paperVersion: "v3", citationLabel: undefined, status: "candidate",
  }]);

  send([], "*/0");
  assert.deepEqual(await loadSupabaseFigures("paper-3"), []);
  send([{ ...candidate, status: "retracted" }], "0-0/1");
  assert.deepEqual(await loadSupabaseFigures("paper-3"), []);
  send([candidate], "0-0/2");
  assert.equal(await loadSupabaseFigures("paper-3"), null);
  send([{ ...candidate, src: "/images/../private.png" }], "0-0/1");
  assert.equal(await loadSupabaseFigures("paper-3"), null);
  mock.mock.mockImplementation(async () => new Response(null, { status: 503 }));
  assert.equal(await loadSupabaseFigures("paper-3"), null);
});
