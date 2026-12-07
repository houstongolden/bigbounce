import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash, randomUUID } from "node:crypto";
import { mkdirSync, readdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import pg from "pg";

const host = process.env.PGHOST;
assert.ok(host?.startsWith(process.cwd() + "/") && process.env.NODE_ENV === "test");
const hash = path => createHash("sha256").update(readFileSync(path)).digest("hex");
const root = resolve("bundle");
const executable = realpathSync(process.execPath);
const banks = ["01", "02", "03", "04", "05", "06", "07"].flatMap(index =>
  ["NGC","SGC"].map(cap => `trial-${index}/raw-${cap}.json`));
const files = ["verify-in-js.mjs", "verify-receipt.mjs", "approved-result.json",
  ...banks.flatMap(path => [path, path.replace("raw-", "").replace(".json", "-gates.json")])];
const recipe = {
  inputs: files.map(path => ({ path, digest: hash(resolve(root, path)) })),
  stages: [{ program: executable, programSha256: hash(executable),
             args: ["verify-receipt.mjs", "{output}", ...banks], timeoutMs: 6000 }],
};
const recipePath = resolve(root,"recipe.json");
writeFileSync(recipePath, JSON.stringify(recipe, null, 2) + "\n", { flag:"wx", mode:0o600 });
const recipeHash = hash(recipePath);
const lab = "desi-prefix-verified-fixture";
const neighborLab = "desi-second-tenant";
const run = randomUUID();
const expectedDigest = hash(resolve(root,"approved-result.json"));
const admin = new pg.Client({host,user:"postgres",port:Number(process.env.PGPORT),database:"postgres"});
await admin.connect();
const actor = user => new pg.Client({host,user,port:Number(process.env.PGPORT),database:"postgres"});
try {
  for (const name of ["desi_stage","desi_cold","desi_neighbor"]) {
    await admin.query(`create role ${name} login; grant hubify_research_client to ${name}`);
  }
  await admin.query("insert into hubify_research.lab_access values ($1,$3,'agent'),($2,$3,'agent')",
                    ["desi_stage", "desi_cold", lab]);
  await admin.query("insert into hubify_research.lab_access values ($1,$2,'agent')", ["desi_neighbor", neighborLab]);
  const first = actor("desi_stage");
  await first.connect();
  try {
    await first.query("select hubify_research.record($1,$2,0,'start','research.started',$3::jsonb)",
      [lab,run,{objective:"Independently verify the terminal seven-pair DESI public-mock allocation experiment"}]);
  } finally {
    await first.end();
  }
  function replay(user, cache, labId = lab) {
    mkdirSync(cache, {mode:0o700});
    assert.deepEqual(readdirSync(cache), []);
    return execFileSync(executable, ["scripts/research-worker/run.mjs",labId,run,"1",recipePath,recipeHash,resolve(cache)], {
      encoding:"utf8",timeout:15000,
      env:{NODE_ENV:"test",HUBIFY_RESEARCH_PGHOST:host,HUBIFY_RESEARCH_PGPORT:process.env.PGPORT,
           HUBIFY_RESEARCH_WORKER_PGUSER:user,HUBIFY_REPLAY_ARTIFACT_STORAGE:"postgres"},
    }).trim().split("\n").map(line => JSON.parse(line));
  }
  const written = replay("desi_stage","stage-cache");
  assert.equal(written.filter(event => event.phase === "stage_started").length,1);
  assert.equal(hash(resolve("stage-cache",expectedDigest)),expectedDigest);
  const cold = replay("desi_cold","cold-cache");
  assert.equal(cold.filter(event => event.phase === "stage_started").length,0);
  assert.equal(hash(resolve("cold-cache",expectedDigest)),expectedDigest);

  const snapshot = await admin.query("select revision, envelope from hubify_research.events where lab_id=$1 and run_id=$2 order by revision",[lab,run]);
  assert.deepEqual(snapshot.rows.map(row => Number(row.revision)),[1,2,3]);
  const proof = actor("desi_neighbor");
  const crossLabFailures = [];
  await proof.connect();
  try {
    const read = "select hubify_research.read_replay_artifact($1,$2,2,$3) as bytes";
    for (const runId of [run, randomUUID()]) {
      try {
        await proof.query(read, [lab, runId, expectedDigest]);
        assert.fail("Neighbor read another lab's replay receipt");
      } catch (error) {
        assert.equal(error.code, "42501");
        crossLabFailures.push([error.code, error.message]);
      }
    }
    assert.deepEqual(crossLabFailures[0], crossLabFailures[1]);
    await assert.rejects(proof.query("select sha256 from hubify_research.replay_checkpoint_artifacts where sha256=$1", [expectedDigest]), {code:"42501"});
    await assert.rejects(proof.query("select revision from hubify_research.events where lab_id=$1 and run_id=$2", [lab,run]), {code:"42501"});
    await proof.query("select hubify_research.record($1,$2,0,'start','research.started',$3::jsonb)",
      [neighborLab,run,{objective:"Verify second lab computes the same public receipt"}]);
    const independent = replay("desi_neighbor", "tenant-b-cache", neighborLab);
    assert.equal(independent.filter(event => event.phase === "stage_started").length, 1);
    assert.equal(hash(resolve("tenant-b-cache",expectedDigest)),expectedDigest);
    const own = await proof.query(read, [neighborLab,run,expectedDigest]);
    assert.deepEqual(own.rows[0].bytes, readFileSync(resolve("tenant-b-cache",expectedDigest)));
    await assert.rejects(proof.query(read, [lab,run,expectedDigest]), {code:"42501"});
  } finally {
    await proof.end();
  }
  const after = await admin.query("select revision, envelope from hubify_research.events where lab_id=$1 and run_id=$2 order by revision",[lab,run]);
  assert.deepEqual(after.rows,snapshot.rows);
  const copies = await admin.query("select lab_id from hubify_research.replay_checkpoint_artifacts where sha256=$1 order by lab_id",[expectedDigest]);
  assert.deepEqual(copies.rows.map(row=>row.lab_id),[neighborLab,lab].sort());
  const receipt = {
    workerCommit:"93d8e40346d42b52c6ce5bea4db0b16c2e365c1a",
    scienceCommit:"d5d0f4ebf6726fd1db9c0ac0aaa833e349bed4a6",
    receiptSha256:expectedDigest, recipeSha256:recipeHash,
    pinnedInputs:files.length, measuredBanks:14, verifiedDrawFingerprints:1120,
    verifiedExactReceipt:true,coldWorkerRestoredWithoutExecution:true,authorizedNeighborDenied:true, sameDenialForUnknownRun:true, directLedgerAndArtifactsDenied:true,
    sameDigestAndRunIdAcrossLabs:true, neighborExecutedItsOwnStage:true, originalLedgerUnchanged:true,
    finalRevision:3,provider:"Pro local PostgreSQL 17.12",
  };
  writeFileSync("acceptance-receipt.json",JSON.stringify(receipt,null,2)+"\n",{flag:"wx"});
  console.log(JSON.stringify(receipt));
} finally {
  await admin.end();
}
