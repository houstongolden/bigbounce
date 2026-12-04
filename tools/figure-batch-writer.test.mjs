import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { createHash } from "node:crypto";
import { writeFigureBatch } from "./figure-batch-writer.mjs";

test("only approved identical inputs reach the RPC in write mode", async (t) => {
  const directory = mkdtempSync(join(tmpdir(), "figure-writer-"));
  t.after(() => rmSync(directory, { recursive: true }));
  process.env.SUPABASE_URL = "https://example.invalid";
  process.env.SUPABASE_SERVICE_ROLE_KEY = "test";
  delete process.env.FIGURE_BATCH_APPROVAL;
  const calls = [];
  t.mock.method(globalThis, "fetch", async (_, options) => {
    calls.push(JSON.parse(options.body));
    return Response.json({ mode: "test" });
  });
  const rows = [{ ordinal: 1 }];
  await writeFigureBatch("paper", "candidate", rows);
  assert.equal(calls[0].p_expected, null);
  process.env.FIGURE_BATCH_APPROVAL = join(directory, "approval.json");
  const expected = "a".repeat(64);
  const input = createHash("sha256").update(JSON.stringify(rows)).digest("hex");
  writeFileSync(process.env.FIGURE_BATCH_APPROVAL, JSON.stringify({
    candidate: { paper: { input, expected, retract: [] } },
  }));
  await writeFigureBatch("paper", "candidate", rows);
  assert.equal(calls[1].p_expected, expected);
  await assert.rejects(writeFigureBatch("paper", "candidate", []), /Missing reviewed/);
  assert.equal(calls.length, 2);
});

test("each current seeder follows authority before issuing a mutation", async () => {
  const {resolveFigureWriter} = await import("./figure-batch-writer.mjs");
  assert.equal(resolveFigureWriter({}),"convex");
  assert.equal(resolveFigureWriter({FIGURE_WRITE_SOURCE:"supabase"}),"supabase");
  assert.equal(resolveFigureWriter({FIGURE_AUTHORITY:"supabase"}),"supabase");
  assert.throws(()=>resolveFigureWriter({FIGURE_AUTHORITY:"supabase",FIGURE_WRITE_SOURCE:"convex"}),/disabled/);
  assert.throws(()=>resolveFigureWriter({FIGURE_AUTHORITY:"unknown"}),/Invalid/);
});
