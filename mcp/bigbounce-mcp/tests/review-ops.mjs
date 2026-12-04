import assert from "node:assert/strict";
import { createServer } from "node:http";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
const psql = promisify(execFile),
  allowed = "00000000-0000-4000-8000-000000000001",
  other = "00000000-0000-4000-8000-000000000002";
let legacyHits = 0;
const server = createServer(async (req, res) => {
  try {
    if (req.url !== "/rest/v1/rpc/stage_review_operation") {
      legacyHits++;
      assert.ok(["/api/query","/api/mutation"].includes(req.url));const chunks=[];for await(const part of req)chunks.push(part);
      const {path}=JSON.parse(Buffer.concat(chunks));res.setHeader("Content-Type","application/json");res.end(JSON.stringify({status:"success",value:path,logLines:[]}));return;
    }
    assert.equal(req.headers.apikey, "anon");
    const who =
      req.headers.authorization === "Bearer local-operator"
        ? allowed
        : req.headers.authorization === "Bearer read-only"
          ? "00000000-0000-4000-8000-000000000003"
          : other;
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const { operation, args } = JSON.parse(Buffer.concat(chunks));
    assert.ok(
      [
        "audit",
        "close_finding",
        "close_caveat",
        "findings",
        "caveats",
      ].includes(operation),
    );
    const data = Buffer.from(JSON.stringify(args)).toString("hex");
    const { stdout } = await psql("psql", [
      "-XqAt",
      "-v",
      "ON_ERROR_STOP=1",
      "-c",
      `set role authenticated;set request.jwt.claims='{"sub":"${who}"}';select stage_review_operation('${operation}',convert_from(decode('${data}','hex'),'UTF8')::jsonb);`,
    ]);
    res.end(stdout);
  } catch {
    res.writeHead(403);
    res.end("{}");
  }
});
await new Promise((r) => server.listen(0, "127.0.0.1", r));
const origin = "http://127.0.0.1:" + server.address().port;
async function open(jwt,provider="supabase") {
  const c = new Client({ name: "review-fixture", version: "1" });
  await c.connect(
    new StdioClientTransport({
      command: process.execPath,
      args: ["dist/index.js"],
      env: {
        PATH: process.env.PATH,
        CONVEX_URL: origin,
        SUPABASE_URL: origin,
        PAPER_VERSION_WRITE_SOURCE: provider,
        REVIEW_OPERATION_SOURCE: provider,
        REVIEW_OPERATOR_JWT: jwt,
        SUPABASE_ANON_KEY: "anon",
      },
    }),
  );
  return c;
}
const c = await open("local-operator"),
  denied = await open("other"),
  reader = await open("read-only");
try {
  const names = [
    "bigbounce_list_open_findings",
    "bigbounce_truth_audit_finding",
    "bigbounce_close_finding",
    "bigbounce_list_pathc_caveats",
    "bigbounce_close_pathc_caveat",
  ];
  const call = async (i, args, fail = false, client = c) => {
    let r = await client.callTool({ name: names[i], arguments: args });
    assert.equal(Boolean(r.isError), fail, JSON.stringify(r));
    return fail ? null : JSON.parse(r.content[0].text);
  };
  const f = (await call(0, {}))[0],
    fid = f._id;
  assert.equal(fid, "old-fixture-finding");
  const audit = {
    findingId: fid,
    expectedRevision: f.revision,
    verdict: "VERIFIED",
    evidence: "original",
  };
  await call(0, {}, false, reader);
  await call(1, audit, true, reader);
  await call(1, audit, true, denied);
  await call(0, {}, true, denied);
  await call(
    2,
    {
      findingId: fid,
      expectedRevision: f.revision,
      closureStatus: "deferred-genuine",
    },
    true,
  );
  await call(1, audit);
  await call(1, audit);
  assert.deepEqual(await call(0, { paperSlug: "fixture" }), []);
  const current = (await call(0, {}))[0];
  assert.equal(current.closureStatus, "in-progress");
  const close = {
    findingId: fid,
    expectedRevision: current.revision,
    closureStatus: "closed-by-real-action",
    closureNote: "source fixed",
  };
  const race = await Promise.all(
    [close, { ...close, closureNote: "different decision" }].map((arguments_) =>
      c.callTool({ name: names[2], arguments: arguments_ }),
    ),
  );
  assert.equal(race.filter((r) => r.isError).length, 1);
  const closed = (await call(0, { findingId: fid }))[0];
  await call(2, { ...close, closureNote: closed.closureNote });
  assert.deepEqual((await call(0, { findingId: fid }))[0], closed);
  await call(1, audit, true);
  const cv = (await call(3, { paperSlug: "bulk" }))[0];
  const cc = {
    paperSlug: "bulk",
    label: cv.label,
    expectedRevision: cv.revision,
    closureMethod: "artifact-verification",
    closureArtifact: "proof",
  };
  await call(4, cc, true, denied);
  await call(4, cc);
  const final = (await call(3, { paperSlug: "bulk" }))[0];
  await call(4, cc);
  assert.deepEqual((await call(3, { paperSlug: "bulk" }))[0], final);
  assert.equal(final.status, "closed");
  await call(4, { ...cc, closureArtifact: "overwrite" }, true);
  assert.equal(legacyHits,0);
  const old=await open("unused","convex");
  try {
    for(const [idx,args,path] of [[0,{},"findings:listOpen"],[1,{findingId:fid,verdict:"STALE",evidence:"ok"},"findings:truthAudit"],[2,{findingId:fid,closureStatus:"deferred-genuine"},"findings:close"],[3,{paperSlug:"bulk"},"pathcCaveats:listForPaper"],[4,{paperSlug:"bulk",label:"c",closureMethod:"real-computation"},"pathcCaveats:close"]]){
      assert.equal(await call(idx,args,false,old),path);
    }
    assert.equal(legacyHits,5);
  } finally {await old.close();}
  console.log(
    "Scoped MCP audit, closures, exact readback, same-content replay, competing decisions and denial passed.",
  );
} finally {
  await reader.close();
  await denied.close();
  await c.close();
  server.close();
}
