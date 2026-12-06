import assert from "node:assert/strict";
import { test } from "node:test";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { summarizeRegisteredPods } from "../../tools/pod_status_sync.mjs";
import { getComputeObservation } from "../src/lib/computeObservation.ts";

const running = {id:"registered",desiredStatus:"RUNNING",costPerHr:1.25,runtime:{uptimeInSeconds:0}};
const registry = {registered:{},stopped:{}};
const now = new Date().toISOString();
const historic = {startedAt:Date.parse("2025-01-01T00:00:00Z"),stoppedAt:"2025-02-01T00:00:00Z"};

test("only fresh, complete, registered provider telemetry contributes", () => {
  assert.deepEqual(summarizeRegisteredPods([running, {...running,id:"other"}, {
    id:"stopped",desiredStatus:"EXITED",
  }],registry,now), {p_observed_at:now,p_running_pods:1,p_hourly_cost_usd:1.25});
  assert.deepEqual(summarizeRegisteredPods([],{stopped:historic},now), {
    p_observed_at:now,p_running_pods:0,p_hourly_cost_usd:0,
  });
  assert.deepEqual(summarizeRegisteredPods([running],{registered:{},stopped:historic},now), {
    p_observed_at:now,p_running_pods:1,p_hourly_cost_usd:1.25,
  });
  assert.equal(summarizeRegisteredPods([running],{registered:historic},now).p_running_pods,1);
  assert.throws(()=>summarizeRegisteredPods([],registry,now), /omits an unresolved registered pod/);
  assert.throws(()=>summarizeRegisteredPods([running],registry,now), /omits an unresolved registered pod/);
  for (const stoppedAt of ["invalid", "2024-12-01T00:00:00Z", "9999-01-01T00:00:00Z"]) {
    assert.throws(()=>summarizeRegisteredPods([],{stopped:{...historic,stoppedAt}},now), /unresolved/);
  }
  assert.throws(()=>summarizeRegisteredPods([running,running],registry,now), /duplicate/);
  assert.throws(()=>summarizeRegisteredPods([{...running,runtime:null}],registry,now), /ambiguous/);
  assert.throws(()=>summarizeRegisteredPods([running],{},now), /registry/);
  assert.throws(()=>summarizeRegisteredPods([running],registry,"invalid"), /observation time/);
});

test("reader distinguishes verified zero from missing, malformed or expired observations", async (t) => {
  const rest = "https://fixture.example/rest/v1";
  const key = "sb_publishable_fixture";
  let rows = [];
  const fetch = t.mock.method(globalThis,"fetch",async (url, {headers}) => {
    assert.equal(url, "https://fixture.example/rest/v1/compute_observation?select=observed_at,running_pods,hourly_cost_usd");
    assert.deepEqual(headers,{apikey:"sb_publishable_fixture"});
    return Response.json(rows);
  });
  assert.equal(await getComputeObservation(rest,key),null);
  rows = [{observed_at:now,running_pods:0,hourly_cost_usd:0}];
  assert.deepEqual(await getComputeObservation(rest,key),rows[0]);
  rows = [{...rows[0], observed_at:"2020-01-01T00:00:00Z"}];
  assert.equal(await getComputeObservation(rest,key),null);
  rows = [{observed_at:now,running_pods:0,hourly_cost_usd:4}];
  assert.equal(await getComputeObservation(rest,key),null);
  assert.equal(await getComputeObservation(rest,"sb_secret_fixture"),null);
  const wrongRole = Buffer.from(JSON.stringify({role:"service_role"})).toString("base64url");
  assert.equal(await getComputeObservation(rest,`fixture.${wrongRole}.fixture`),null);
  assert.equal(fetch.mock.callCount(),4);
});

test("publisher checks ownership and roster coverage before writing only the aggregate", () => {
  const fixture = `
    import fs from "node:fs";
    import { syncBuiltinESMExports } from "node:module";
    const original = fs.readFileSync;
    fs.readFileSync = (path, ...options) => {
      if (typeof path === "string" && path.endsWith("/SSOT/compute-queue.json")) {
        return process.env.FIXTURE_REGISTRY;
      }
      return original(path, ...options);
    };
    syncBuiltinESMExports();
    globalThis.fetch = async (url, request) => {
      if (url === "https://api.runpod.io/graphql") {
        const { query } = JSON.parse(request.body);
        if (!query.includes("myself { id pods")) throw new Error("Unexpected provider query");
        return Response.json({data:{myself:{id:"fixture-owning-account", pods:[]}}});
      }
      if (url !== "https://fixture.example/rest/v1/rpc/record_compute_observation" ||
          process.env.FIXTURE_ALLOW_WRITE !== "yes") throw new Error("Unexpected publication call");
      const observation = JSON.parse(request.body);
      if (Object.keys(observation).sort().join(",") !== "p_hourly_cost_usd,p_observed_at,p_running_pods" ||
          observation.p_running_pods !== 0 || observation.p_hourly_cost_usd !== 0 ||
          request.headers.apikey !== "sb_secret_fixture") {
        throw new Error("Unexpected public projection or credential");
      }
      return Response.json(true);
    };`;
  const tool = fileURLToPath(new URL("../../tools/pod_status_sync.mjs",import.meta.url));
  const mock = "data:text/javascript;base64,"+Buffer.from(fixture).toString("base64");
  const env = {
    ...process.env, RUNPOD_API_KEY:"fixture", BIGBOUNCE_RUNPOD_ACCOUNT_ID:"fixture-other-account",
    FIXTURE_REGISTRY:JSON.stringify({historic}), SUPABASE_REST_URL:"https://fixture.example/rest/v1",
    SUPABASE_SERVICE_ROLE_KEY:"sb_secret_fixture", FIXTURE_ALLOW_WRITE:"no",
  };
  function launch(...flags) {
    return spawnSync(process.execPath,["--import",mock,tool,"--supabase-observation",...flags],{env,encoding:"utf8"});
  }

  const rejected = launch();
  assert.equal(rejected.status,1);
  assert.match(rejected.stderr,/does not match the registered owning account/);
  assert.equal(rejected.stdout,"");

  env.BIGBOUNCE_RUNPOD_ACCOUNT_ID = "fixture-owning-account";
  const accepted = launch();
  assert.equal(accepted.status,0,accepted.stderr);
  assert.equal(JSON.parse(accepted.stdout).p_running_pods,0);
  assert.equal(JSON.parse(accepted.stdout).published,false);

  env.FIXTURE_ALLOW_WRITE = "yes";
  const published = launch("--apply");
  assert.equal(published.status,0,published.stderr);
  assert.equal(JSON.parse(published.stdout).published,true);

  env.FIXTURE_ALLOW_WRITE = "no";
  env.FIXTURE_REGISTRY = JSON.stringify({pending:{startedAt:historic.startedAt}});
  const incomplete = launch("--apply");
  assert.equal(incomplete.status,1);
  assert.match(incomplete.stderr,/omits an unresolved registered pod/);
  assert.equal(incomplete.stdout,"");
});
