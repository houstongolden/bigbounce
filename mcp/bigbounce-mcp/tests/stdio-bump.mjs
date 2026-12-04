import assert from "node:assert/strict";
import { createServer } from "node:http";
import { execFileSync } from "node:child_process";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StdioClientTransport } from "@modelcontextprotocol/sdk/client/stdio.js";
// Loopback PostgREST transport fixture: SQL itself runs on real local PostgreSQL.
let legacyHits = 0,
  sqlHits = 0,
  deny = false;
const server = createServer(async (req, res) => {
  try {
    assert.equal(req.method, "POST");

    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const body = JSON.parse(Buffer.concat(chunks).toString());
    if (req.url === "/api/query" || req.url === "/api/mutation") {
      legacyHits++;
      res.setHeader("Content-Type", "application/json");
      res.end(
        JSON.stringify({
          status: "success",
          value: "legacy:" + body.path,
          logLines: [],
        }),
      );
      return;
    }
    sqlHits++;
    assert.equal(req.headers.authorization, "Bearer fixture");
    if (deny) {
      res.writeHead(403);
      res.end("{}");
      return;
    }
    const readRpc = req.url.split("/").at(-1);
    if (
      [
        "staged_mcp_paper_states",
        "staged_mcp_paper_caveats",
        "staged_mcp_review_inputs",
      ].includes(readRpc)
    ) {
      const slug =
        body.p_slug === null
          ? "null"
          : "'" + body.p_slug.replaceAll("'", "''") + "'";
      res.end(
        execFileSync(
          "psql",
          [
            "-XqAt",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            "set role service_role;select coalesce(" +
              readRpc +
              "(" +
              slug +
              "),'null'::jsonb)",
          ],
          { encoding: "utf8", maxBuffer: 8000000 },
        ),
      );
      return;
    }
    assert.equal(req.url, "/rest/v1/rpc/bump_working_paper_version");
    const request = body.request;
    const hex = Buffer.from(JSON.stringify(request)).toString("hex");
    const id = execFileSync(
      "psql",
      [
        "-XqAt",
        "-v",
        "ON_ERROR_STOP=1",
        "-c",
        "set role service_role; select public.bump_working_paper_version(convert_from(decode('" +
          hex +
          "','hex'),'UTF8')::jsonb)",
      ],
      { encoding: "utf8" },
    ).trim();
    res.end(JSON.stringify(id));
  } catch {
    res.writeHead(409);
    res.end(JSON.stringify({ message: "fixture rejection" }));
  }
});
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const origin = "http://127.0.0.1:" + server.address().port;
const client = new Client({ name: "working-version-fixture", version: "1" });
try {
  await client.connect(
    new StdioClientTransport({
      command: process.execPath,
      args: ["dist/index.js"],
      env: {
        PATH: process.env.PATH,
        CONVEX_URL: origin,
        SUPABASE_URL: origin,
        SUPABASE_SERVICE_ROLE_KEY: "fixture",
        PAPER_VERSION_WRITE_SOURCE: "supabase",
      },
    }),
  );
  const name = "bigbounce_bump_paper_version";
  const tool = (await client.listTools()).tools.find((t) => t.name === name);
  assert.ok(tool.inputSchema.properties.expectedParentId);
  const args = {
    paperSlug: "fixture",
    version: "one",
    datestamp: "2026-12-04",
    texCommit: "abc",
    pdfMd5: "d41d8cd98f00b204e9800998ecf8427e",
    pdfPages: 2,
    pdfSizeBytes: 100,
    changelog: "one",
    expectedParentId: null,
    sitePdfPath: "/one.pdf",
  };
  for (let n = 0; n < 2; n++) {
    const result = await client.callTool({ name, arguments: args });
    assert.ok(!result.isError);
    assert.equal(JSON.parse(result.content[0].text), "sql-paper-version:1");
  }
  assert.ok(
    (
      await client.callTool({
        name,
        arguments: { ...args, sitePdfPath: "/different.pdf" },
      })
    ).isError,
  );
  const call = async (name, args = {}) => {
    const result = await client.callTool({ name, arguments: args });
    assert.ok(!result.isError);
    return JSON.parse(result.content[0].text);
  };
  const list = "bigbounce_list_papers",
    get = "bigbounce_get_paper";
  const items = await call(list);
  assert.deepEqual(
    items.map((r) => r.number),
    ["1", "10"],
  );
  assert.equal(items[0].currentVersion, "one");
  assert.equal(items[0].sitePdfPath, "/one.pdf");
  assert.equal(items[1].readinessComputed, 89);
  const detail = await call(get, { slug: "fixture" });
  assert.equal(detail.currentVersion._id, "sql-paper-version:1");
  assert.equal(detail.currentVersion.workingVersionId, "sql-paper-version:1");
  assert.deepEqual(detail.currentVersion, detail.versions[0]);
  assert.equal(detail._id, "sql-paper:1");
  const bulk = await call(get, { slug: "bulk" });
  assert.equal(bulk._id, "original-paper");
  assert.equal(bulk.versions.length, 1005);
  assert.equal(bulk.currentVersion._id, "old-1");
  assert.equal(bulk.currentVersion.workingVersionId, "sql-paper-version:10001");
  assert.equal(bulk.versions[1]._id, "old-1005");
  assert.deepEqual(bulk.caveats, { open: 1, total: 1 });
  assert.equal(bulk.lastRRound.paperVersionReviewed, "v1");
  assert.equal(bulk.rRoundCount, 1);
  const importedChild = await call(name, {
    ...args,
    paperSlug: "bulk",
    version: "next",
    expectedParentId: bulk.currentVersion.workingVersionId,
  });
  const reread = await call(get, { slug: "bulk" });
  assert.equal(reread.currentVersion._id, importedChild);
  assert.equal(reread.versions.length, 1006);
  assert.equal(reread.versions[1]._id, "old-1");
  assert.equal((await call(list))[1].currentVersion, "next");
  assert.equal(await call(get, { slug: "missing" }), null);
  const prompt = "bigbounce_get_external_review_prompt",
    caveats = "bigbounce_list_pathc_caveats";
  const prepared = await call(prompt, { slug: "bulk" });
  assert.equal(prepared.paperVersion, "next");
  assert.equal(prepared.pdfPath, "/one.pdf");
  assert.ok(prepared.prompt.includes("(c) c"));
  const caveatRows = await call(caveats, { paperSlug: "bulk" });
  assert.equal(caveatRows[0]._id, "sql-paper-caveat:1");
  assert.equal(caveatRows[0].status, "deferred");
  assert.equal(await call(prompt, { slug: "missing" }), null);
  assert.deepEqual(await call(caveats, { paperSlug: "missing" }), []);
  deny = true;
  for (const [tool, arguments_] of [
    [list, {}],
    [get, { slug: "bulk" }],
    [name, args],
    [prompt, { slug: "bulk" }],
    [caveats, { paperSlug: "bulk" }],
  ])
    assert.ok(
      (await client.callTool({ name: tool, arguments: arguments_ })).isError,
    );
  assert.equal(legacyHits, 0);
  const rollback = new Client({ name: "rollback", version: "1" });
  try {
    await rollback.connect(
      new StdioClientTransport({
        command: process.execPath,
        args: ["dist/index.js"],
        env: {
          PATH: process.env.PATH,
          CONVEX_URL: origin,
          PAPER_VERSION_WRITE_SOURCE: "convex",
        },
      }),
    );
    const oldSql = sqlHits;
    const { expectedParentId, ...legacyArgs } = args;
    for (const [tool, arguments_, path] of [
      [list, {}, "papers:listAllPaperStates"],
      [get, { slug: "fixture" }, "papers:getPaperState"],
      [name, legacyArgs, "paperVersions:bump"],
      [prompt, { slug: "bulk" }, "papers:getExternalReviewPrompt"],
      [caveats, { paperSlug: "bulk" }, "pathcCaveats:listForPaper"],
    ]) {
      const response = await rollback.callTool({
        name: tool,
        arguments: arguments_,
      });
      assert.equal(JSON.parse(response.content[0].text), "legacy:" + path);
    }
    assert.equal(legacyHits, 5);
    assert.equal(sqlHits, oldSql);
  } finally {
    await rollback.close();
  }
} finally {
  await client.close();
  server.close();
}
