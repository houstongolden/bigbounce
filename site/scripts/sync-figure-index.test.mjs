import assert from "node:assert/strict";
import test from "node:test";
import { sectionsFromRows, supabaseRows } from "./sync-figure-index.mjs";

const base = {
  paperSlug: "paper-2",
  ordinal: 2,
  src: "figure.png",
  title: "Power",
  desc: "power spectrum",
  alt: "Power by wavenumber",
  paperVersion: "v1",
};

test("sorts figures, labels candidates and drops retractions", () => {
  const [section] = sectionsFromRows([
    { ...base, ordinal: 103, status: "candidate" },
    { ...base, ordinal: 1, status: "retracted" },
    { ...base, citationLabel: "fig:test" },
  ]);
  assert.equal(section.count, "2 figures");
  assert.deepEqual(
    section.items.map((x) => x.number),
    ["Figure 2 (fig:test)", "Candidate #3"],
  );
  assert.equal(section.items[1].source, "Paper 2 · candidate pool");
  assert.deepEqual(sectionsFromRows([]), []);
});

test("reads every page even when the server caps page size", async () => {
  const ranges = [];
  const rows = await supabaseRows(
    "http://localhost/rest/v1",
    "public",
    async (url, { headers }) => {
      assert.equal(url.pathname, "/rest/v1/paper_figures");
      assert.equal(headers.apikey, "public");
      ranges.push(headers.Range);
      const idx = ranges.length - 1;
      return Response.json([{ ...base, ordinal: idx }], {
        headers: { "Content-Range": `${idx}-${idx}/2` },
      });
    },
  );
  assert.deepEqual(
    rows.map((x) => x.ordinal),
    [0, 1],
  );
  assert.deepEqual(ranges, ["0-499", "1-500"]);
});

test("accepts a genuinely empty source and rejects partial ranges", async () => {
  assert.deepEqual(
    await supabaseRows("http://localhost", null, async () =>
      Response.json([], { headers: { "content-range": "*/0" } }),
    ),
    [],
  );
  await assert.rejects(
    supabaseRows("http://localhost", null, async () =>
      Response.json([base], { headers: { "content-range": "1-1/3" } }),
    ),
    /Incomplete figure range/,
  );
  await assert.rejects(
    supabaseRows(
      "http://localhost",
      null,
      async () => new Response(null, { status: 503 }),
    ),
    /503/,
  );
});

import { planFigureSync } from "./plan-figure-sync.mjs";
test("dry-run detects absent, retracted and rebound records without mutating either side", () => {
  const r = (n, status = "in-paper") => ({
    ...base,
    _id: "id" + n,
    ordinal: n,
    status,
    addedAt: 5,
  });
  const old = [r(1), r(2), r(3, "retracted"), r(4), r(5), r(7)],
    next = [
      { ...r(2), status: "retracted" },
      r(3),
      { ...r(4), _id: "new-id" },
      r(5),
      r(6),
      { ...r(7), title: "Changed" },
    ];
  const a = planFigureSync(next, old);
  assert.deepEqual(
    a.changes.map((x) => x.action),
    [
      "review_absence",
      "retract",
      "review_restoration",
      "rebind_reseeded_id",
      "insert",
      "update",
    ],
  );
  assert.deepEqual(a, planFigureSync([...next].reverse(), [...old].reverse()));
  assert.equal(planFigureSync(next, next).matches, true);
  assert.throws(() => planFigureSync([...old, old[0]], next), /duplicate/);
});

import { readFigureIndex } from "./sync-figure-index.mjs";
test("an opt-in mirror mismatch retains the authoritative rows; default never calls the mirror", async () => {
  const row = { ...base, _id: "stable", addedAt: 5, status: "in-paper" };
  const calls = [];
  const request = async (url) => {
    calls.push(String(url));
    if (String(url).includes("/api/query"))
      return Response.json({ status: "success", value: { "paper-2": [row] } });
    return Response.json([{ ...row, status: "retracted" }], {
      headers: { "content-range": "0-0/1" },
    });
  };
  const cfg = {
    CONVEX_URL: "http://legacy",
    SUPABASE_REST_URL: "http://mirror",
  };
  const fallback = await readFigureIndex(
    { ...cfg, FIGURE_INDEX_SOURCE: "supabase" },
    request,
  );
  assert.equal(fallback.source, "convex");
  assert.equal(fallback.sections[0].items.length, 1);
  assert.equal(calls.length, 2);
  calls.length = 0;
  assert.equal((await readFigureIndex(cfg, request)).source, "convex");
  assert.equal(calls.length, 1);
});

test("Supabase authority reads only PostgREST and does not publish a stale fallback", async () => {
  const row = { ...base, _id: "stable", addedAt: 5, status: "in-paper" };
  const env = {FIGURE_AUTHORITY:"supabase",SUPABASE_REST_URL:"https://example.invalid/rest/v1",
    CONVEX_URL:"https://unavailable.invalid"};
  let calls = 0;
  const request = async url => {
    calls++;
    assert.equal(new URL(url).hostname, "example.invalid");
    assert.equal(url.searchParams.get("or"), "(status.is.null,status.in.(in-paper,candidate))");
    assert.equal(url.searchParams.get("paper_slug"), "in.(paper-1a,paper-1b,paper-2,paper-3,paper-4,paper-5)");
    return Response.json([row], {headers:{"content-range":"0-0/1"}});
  };
  const result = await readFigureIndex(env,request);
  assert.deepEqual(result.sections, sectionsFromRows([row]));
  assert.equal(result.source,"supabase");
  assert.equal(calls,1);
  await assert.rejects(readFigureIndex(env,async()=>new Response("",{status:503})),/503/);
  await assert.rejects(readFigureIndex({...env,FIGURE_INDEX_SOURCE:"convex"},request),/conflicts/);
});


test("primary reader rejects a misfiltered retraction or unknown paper before rendering", async () => {
  const env = { FIGURE_AUTHORITY: "supabase", SUPABASE_REST_URL: "https://example.invalid/rest/v1" };
  for (const override of [{status:"retracted"}, {paperSlug:"internal-study"}, {status:"private"}]) {
    const row = {...base, _id:"stable", status:"in-paper", ...override};
    await assert.rejects(readFigureIndex(env, async () =>
      Response.json([row], {headers:{"content-range":"0-0/1"}})), /Unexpected record/);
  }
});

test("release provenance distinguishes primary, checked mirror, drift, outage and explicit snapshot", async () => {
  const cfg = { CONVEX_URL: "https://legacy.example", NEXT_PUBLIC_SUPABASE_URL: "https://mirror.example" };
  const row = { ...base, _id:"id", addedAt:5, status:"in-paper" };
  const mirror = {...cfg, FIGURE_INDEX_SOURCE:"supabase"};
  const adapter = (status, rows) => async url => String(url).includes("/api/query")
    ? Response.json({status:"success",value:{"paper-2":[row]}})
    : Response.json(rows,{status,headers:{"content-range":"0-0/1"}});
  const mode = async (env, request) => (await readFigureIndex(env, request)).readMode;
  assert.equal(await mode(cfg,adapter(200,[row])),"convex-primary");
  assert.equal(await mode(mirror,adapter(200,[row])),"supabase-verified-mirror");
  assert.equal(await mode(mirror,adapter(200,[{...row,title:"changed"}])),"convex-after-mirror-drift");
  assert.equal(await mode(mirror,adapter(503,[])),"convex-after-mirror-error");
  assert.equal(await mode(mirror,async()=>new Response("",{status:503})),"snapshot-after-legacy-error");
  assert.equal(await mode({...cfg,FIGURE_INDEX_SOURCE:"snapshot"},()=>{throw Error("unexpected fetch")}),"snapshot-selected");
  assert.equal(await mode({...cfg,FIGURE_AUTHORITY:"supabase"},adapter(200,[row])),"supabase-primary");
});

test("normal production build uses the checked SQL mirror and never republishes an unverified snapshot", async () => {
  const env = {VERCEL_ENV:"production",NEXT_PUBLIC_SUPABASE_URL:"https://mirror.example"};
  const row = { ...base, _id:"old-id", addedAt:5, status:"in-paper" };
  function read(legacyRows, mirrorRows) {
    return async url => String(url).includes("/api/query")
      ? Response.json({status:"success",value:{"paper-2":legacyRows}})
      : Response.json(mirrorRows,{headers:{"content-range":mirrorRows.length?"0-0/1":"*/0"}});
  }
  const current=await readFigureIndex(env,read([row],[row]));
  assert.equal(current.source,"supabase");
  assert.equal(current.readMode,"supabase-verified-mirror");
  for (const edits of [[],[{...row,_id:"replacement",addedAt:7}],[{...row,status:"retracted"}]]) {
    const result=await readFigureIndex(env,read(edits,[row]));
    assert.equal(result.readMode,"convex-after-mirror-drift");
    assert.deepEqual(result.sections,sectionsFromRows(edits));
  }
  assert.deepEqual((await readFigureIndex(env,read([],[]))).sections,[]);
  await assert.rejects(readFigureIndex(env,async()=>new Response("",{status:503})),/authoritative figure read unavailable/);
  const rollback=await readFigureIndex({...env,FIGURE_INDEX_SOURCE:"convex"},read([row],[]));
  assert.equal(rollback.readMode,"convex-primary");
  const explicit=await readFigureIndex({...env,FIGURE_INDEX_SOURCE:"snapshot"},()=>{throw Error("unexpected fetch");});
  assert.equal(explicit.readMode,"snapshot-selected");
});
