import { equal, deepEqual } from "node:assert/strict";
import { test } from "node:test";
import { getReadinessArchive, summarizeReadinessArchive } from "../src/lib/liveReadiness.ts";

const waves = [
  { paper_slug: "paper-2", date_iso: "2026-06-10", verdicts: [{verdict:"accept"}, {verdict:"failed"}] },
  { paper_slug: "paper-2", date_iso: "2026-07-15T23:15:00-03:00", verdicts: [{verdict:"major-revisions"}] },
];
const events = [{ label:"Method change", date_iso:"2026-07-10", description:"Archived note" }];

test("keeps historical dates and excludes failed legs from verdict counts", () => {
  deepEqual(summarizeReadinessArchive(waves, events), {
    firstWaveDate:"2026-06-10", lastWaveDate:"2026-07-16", waveCount:2,
    papers:[{slug:"paper-2",lastWaveDate:"2026-07-16",waveCount:2,recordedVerdicts:2,failedLegs:1}],
    events,
  });
  equal(summarizeReadinessArchive([], events), null);
  equal(summarizeReadinessArchive([{...waves[0],verdicts:[{verdict:"pending"}]}], events), null);
});

test("requests the archived order and suppresses incomplete reads", async context => {
  const keys = ["NEXT_PUBLIC_SUPABASE_URL", "NEXT_PUBLIC_SUPABASE_ANON_KEY", "SUPABASE_REST_URL", "DATA_SOURCE"];
  const before = Object.fromEntries(keys.map(k=>[k,process.env[k]]));
  context.after(() => {
    for (const k of keys) {
      if (before[k] === undefined) delete process.env[k];
      else process.env[k] = before[k];
    }
  });
  process.env.NEXT_PUBLIC_SUPABASE_URL = "https://example.test";
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY = "sb_publishable_fixture";
  delete process.env.SUPABASE_REST_URL;
  delete process.env.DATA_SOURCE;
  let waveTotal = 2;
  const mock = context.mock.method(globalThis,"fetch",async rawUrl=>{
    const url = new URL(rawUrl);
    if (url.pathname.endsWith("/readiness_metrics")) {
      equal(url.searchParams.get("order"),"seq.asc,paper_id.asc,id.asc");
      return Response.json(waves,{headers:{"content-range":`0-1/${waveTotal}`}});
    }
    equal(url.pathname,"/rest/v1/rigor_events");
    return Response.json(events,{headers:{"content-range":"0-0/1"}});
  });
  equal((await getReadinessArchive()).waveCount,2);
  waveTotal=3;
  equal(await getReadinessArchive(),null);
  process.env.DATA_SOURCE="snapshot";
  equal(await getReadinessArchive(),null);
  equal(mock.mock.callCount(),4);
});
