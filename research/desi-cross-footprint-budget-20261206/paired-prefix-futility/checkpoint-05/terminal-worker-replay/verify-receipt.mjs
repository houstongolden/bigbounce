import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";

const [output, ...inputs] = process.argv.slice(2);
assert.equal(inputs.length, 14);
assert.equal(process.env.HUBIFY_RESEARCH_WORKER_PGPASSWORD, undefined);
assert.equal(process.env.HUBIFY_RESEARCH_WORKER_PGUSER, undefined);
const replay = execFileSync(process.execPath, ["verify-in-js.mjs", ...inputs], { timeout: 4000 });
assert.ok(replay.equals(readFileSync("approved-result.json")), "The measured-ratio replay differs from the pinned receipt.");
writeFileSync(output, replay, { flag: "wx", mode: 0o600 });
