import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

const read = path => JSON.parse(readFileSync(path, "utf8"));
const close = (observed, expected) =>
  Math.abs(observed - expected) <= 2e-11 * Math.max(1, Math.abs(expected));

function unbiasedVariance(cells, n, m, shell) {
  const rows = Array(n).fill(0);
  const columns = Array(m).fill(0);
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < m; j++) {
      const value = cells[i][j][shell];
      assert.ok(Number.isFinite(value));
      rows[i] += value / m;
      columns[j] += value / n;
    }
  }
  const overall = rows.reduce((sum, value) => sum + value, 0) / n;
  const spread = means => means.reduce((sum, value) => sum + (value - overall) ** 2, 0)
    / (means.length * (means.length - 1));

  // Sum squared crossed differences over all unordered 2×2 selections.
  // For each pair of rows, the column-pair sum is m times the centered
  // sum of squares of their column differences.
  let squaredContrasts = 0;
  for (let i = 0; i < n; i++) {
    for (let k = i + 1; k < n; k++) {
      for (let j = 0; j < m; j++) {
        const centered = cells[i][j][shell] - cells[k][j][shell] - (rows[i] - rows[k]);
        squaredContrasts += m * centered ** 2;
      }
    }
  }
  const interaction = squaredContrasts / (n * (n - 1) * m * (m - 1));
  const variance = spread(rows) + spread(columns) - interaction / (n * m);
  assert.ok(variance > 0);
  return variance;
}

function verify(rawPath, gatesPath, allFingerprints) {
  const gates = read(gatesPath);
  const payload = readFileSync(rawPath);
  assert.equal(createHash("sha256").update(payload).digest("hex"), gates.raw_sha256);
  const raw = JSON.parse(payload);
  assert.equal(raw.seed, 2026120900 + gates.trial * 2 - (gates.footprint === "NGC" ? 1 : 0));
  assert.equal(raw.region, gates.footprint + "_high");
  assert.deepEqual(raw.allocations, { balanced: [32, 32], matched_budget: [48, 24] });
  assert.ok(raw.native_error < 1e-9 && raw.closure_error < 1e-9);

  const [qso, lrg] = raw.per_draw_seconds;
  const cells = raw.counts_minus_fkp_points;
  assert.equal(cells.length, 48);
  assert.equal(qso.length, 48);
  assert.equal(lrg.length, 32);
  assert.ok([...qso, ...lrg].every(value => Number.isFinite(value) && value > 0));
  assert.ok(cells.every(row => row.length === 32 && row.every(cell => cell.length === 9)));
  const fingerprints = raw.fingerprints.flat();
  assert.equal(fingerprints.length, 80);
  for (const fingerprint of fingerprints) {
    assert.equal(allFingerprints.has(fingerprint), false);
    allFingerprints.add(fingerprint);
  }

  const ratios = Array.from({ length: 9 }, (_, shell) =>
    Math.sqrt(unbiasedVariance(cells, 48, 24, shell) / unbiasedVariance(cells, 32, 32, shell)));
  assert.ok(ratios.every((ratio, shell) => close(ratio, gates.all_se_ratios[shell])));
  assert.ok(close(ratios[0], gates.first_shell_se_ratio));
  assert.ok(close(Math.max(...ratios), gates.greatest_se_ratio));

  const sum = values => values.reduce((total, value) => total + value, 0);
  const balanced = sum(qso.slice(0, 32)) + sum(lrg);
  const challenger = sum(qso) + sum(lrg.slice(0, 24));
  assert.ok(close(balanced, gates.paint_seconds_balanced));
  assert.ok(close(challenger, gates.paint_seconds_challenger));
  const independentGates = {
    first_shell: ratios[0] <= .95,
    all_shells: Math.max(...ratios) <= 1.05,
    paint_budget: challenger <= balanced,
  };
  assert.deepEqual(independentGates, gates.gates);
  assert.equal(gates.all_pass, Object.values(independentGates).every(Boolean));
  return { trial: gates.trial, cap: gates.footprint, seed: raw.seed, verifiedShells: ratios.length,
    maximumAbsoluteRatioDifference: Math.max(...ratios.map((ratio, shell) =>
      Math.abs(ratio - gates.all_se_ratios[shell]))), allPass: gates.all_pass };
}

const rawPaths = process.argv.slice(2);
if (!rawPaths.length) throw Error("Usage: node verify-in-js.mjs <raw-NGC.json> <raw-SGC.json> ...");
const fingerprints = new Set();
const receipts = rawPaths.map(path => {
  assert.match(path, /raw-(?:NGC|SGC)\.json$/);
  return verify(path, path.replace(/raw-(NGC|SGC)\.json$/, "$1-gates.json"), fingerprints);
});
process.stdout.write(JSON.stringify({ runtime: process.version, distinctDraws: fingerprints.size, receipts }, null, 2) + "\n");
