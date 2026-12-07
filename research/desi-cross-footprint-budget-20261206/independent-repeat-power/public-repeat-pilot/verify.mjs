import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join } from "node:path";

const [resultPath, banksPath, archivePath] = process.argv.slice(2);
const load = path => JSON.parse(readFileSync(path));
const receipt = load(resultPath);
const sum = values => values.reduce((a,b) => a+b, 0);
const mean = values => sum(values)/values.length;
const center = values => {
  const average = mean(values);
  return values.map(x => x-average);
};
const squareSum = values => sum(values.map(x => x*x));
const close = (a,b) => assert.ok(Math.abs(a-b) <= 2e-11 * Math.max(Math.abs(a), Math.abs(b), 1e-12) + 1e-14, `${a} differs from ${b}`);

function prefixMeans(raw) {
  const means = [];
  for (const [q,l] of [[48,24],[32,32]]) {
    const byShell = [];
    for (let k=0;k<9;k++) {
      const rows = raw.slice(0,q).map(row => sum(row.slice(0,l).map(x => x[k])));
      byShell.push(sum(rows)/(q*l));
    }
    means.push(byShell);
  }
  return means;
}

function diagnostics(rows, expected) {
  const x = center(rows.map(row => row[1][0][8]));
  const y = center(rows.map(row => row[1][1][8]));
  const quads = x.map((value,i) => (1.05*y[i])**2-value**2);
  const qMean = mean(quads);
  const influences = center(quads).map(Math.abs);
  const u = x.map((value,i) => value + 1.05*y[i]);
  const v = x.map((value,i) => 1.05*y[i] - value);
  const d = rows.length;
  const rho = sum(quads) / Math.sqrt(squareSum(u)*squareSum(v));
  close(Math.sqrt(squareSum(x)/squareSum(y)), expected.challenger_to_reference_sd_ratio);
  close(sum(x.map((value,i) => value*y[i]))/Math.sqrt(squareSum(x)*squareSum(y)), expected.prefix_correlation);
  close(rho*Math.sqrt((d-2)/(1-rho*rho)), expected.gaussian_correlation_statistic);
  close(Math.sqrt(d*(d-1))*qMean / Math.sqrt(squareSum(center(quads))), expected.studentized_covariance_statistic);
  close(Math.max(...influences)/sum(influences), expected.largest_share_absolute_centered_product);
  assert.equal(rows[influences.indexOf(Math.max(...influences))][0],expected.highest_leverage_seed);
}

const fresh = receipt.fresh_banks.map(bank => {
  const buffer = readFileSync(join(banksPath, `raw-${bank.seed}.json`));
  assert.equal(createHash("sha256").update(buffer).digest("hex"),bank.sha256);
  const raw = JSON.parse(buffer);
  assert.equal(raw.seed,bank.seed);
  const means = prefixMeans(raw.counts_minus_fkp_points);
  means.forEach((allocation,i) => allocation.forEach((point,j) => close(point,bank.means[i][j])));
  close(sum(raw.per_draw_seconds.map(sum)),bank.paint_seconds);
  return [bank.seed,means];
});

const historical = Array.from({length:7}, (_,i) => {
  const path = join(archivePath,`trial-0${i+1}`,"raw-SGC.json");
  const raw = load(path);
  return [raw.seed,prefixMeans(raw.counts_minus_fkp_points)];
});

diagnostics(fresh,receipt.fresh_shell_9);
const pooled = historical.concat(fresh);
diagnostics(pooled,receipt.exploratory_pooled_shell_9);
for (const row of receipt.exploratory_leave_one_out) {
  diagnostics(pooled.filter(bank => bank[0] !== row.omitted_seed),row);
}
console.log(JSON.stringify({banks:fresh.length,historical:historical.length,
  mean_values:fresh.length*18,leverage_checks:receipt.exploratory_leave_one_out.length,
  fresh_bank_sha256:true,independent_javascript_diagnostics:true}));
