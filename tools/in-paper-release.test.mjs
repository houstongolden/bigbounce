import assert from "node:assert/strict";
import test from "node:test";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { inPaperVersions } from "./in-paper-release.mjs";

test("require one card, a corroborating PDF link and a physical PDF before returning any versions", t => {
  const root = mkdtempSync(join(tmpdir(), "paper-release-"));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(join(root, "papers"));
  const href = "/papers/p5_v0.1.147-2026-08-03.pdf";
  const card = { slug: "p5", title: "x".repeat(800), version: "v0.1.147-2026-08-03",
    artifacts: ["Read PDF","Download PDF"].map(label => ({ label, href })) };
  const check = (...cards) => inPaperVersions(["p5"], cards, root);
  assert.throws(() => check(card), /ENOENT/);
  writeFileSync(join(root, href), "wrong");
  assert.throws(() => check(card), /Invalid release PDF/);
  writeFileSync(join(root, href), "%PDF-1.7");
  assert.equal(check(card).get("p5"), card.version);
  assert.throws(() => check(), /ambiguous paper card/);
  assert.throws(() => check(card, card), /ambiguous paper card/);
  assert.throws(() => check({ ...card, version: "unknown" }), /versioned PDF/);
  assert.throws(() => check({ ...card, version: "v2" }), /versioned PDF/);
  assert.throws(() => check({ ...card, artifacts: [] }), /versioned PDF/);
  assert.throws(() => check({ ...card, artifacts: [...card.artifacts, { label: "Read PDF", href: "/other" }] }), /versioned PDF/);
});
