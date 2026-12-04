import assert from "node:assert/strict";
import test from "node:test";
import { lookupFigure } from "./lookup-figure.mjs";

test("opaque native and legacy IDs use the same constrained lookup", async () => {
  const env = {SUPABASE_REST_URL:"https://test.invalid/rest/v1"};
  await assert.rejects(lookupFigure(undefined, env, () => assert.fail("Unexpected request")), /nonempty/);
  for (const id of ["existing-convex-id", "pg:98aa4195-b3ae-43b1-8c4f-760c1818a7fe"]) {
    const row = {_id:id, paperSlug:"paper-2", status:"candidate"};
    const get = async url => {
      assert.equal(url.searchParams.get("convex_id"), "eq." + id);
      assert.ok(url.searchParams.has("paper_slug") && url.searchParams.has("or"));
      return Response.json([row], {headers:{"content-range":"0-0/1"}});
    };
    const found = await lookupFigure(id, env, get);
    assert.equal(found.figureId, id);
    assert.equal(found.paperSlug, "paper-2");
    assert.equal("addedAt" in found, false);
    assert.equal(await lookupFigure(id, env, async()=>Response.json([], {headers:{"content-range":"*/0"}})),null);
    await assert.rejects(lookupFigure(id,env,async()=>Response.json([{...row,_id:"other"}],
      {headers:{"content-range":"0-0/1"}})),/incorrect figure identity/);
  }
});
