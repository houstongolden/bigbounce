import assert from "node:assert/strict";
import { test } from "node:test";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { summarizeRegisteredPods } from "../../tools/pod_status_sync.mjs";
import { getComputeObservation } from "../src/lib/computeObservation.ts";

const running = {id:"registered",desiredStatus:"RUNNING",costPerHr:1.25,runtime:{uptimeInSeconds:0}};
const registry = {registered:{},stopped:{}};
const now = new Date().toISOString();

test("only fresh, complete, registered provider telemetry contributes", () => {
  assert.deepEqual(summarizeRegisteredPods([running, {...running,id:"other"}, {
    id:"stopped",desiredStatus:"EXITED",
  }],registry,now), {p_observed_at:now,p_running_pods:1,p_hourly_cost_usd:1.25});
  assert.deepEqual(summarizeRegisteredPods([],registry,now), {
    p_observed_at:now,p_running_pods:0,p_hourly_cost_usd:0,
  });
  assert.throws(()=>summarizeRegisteredPods([running,running],registry,now), /duplicate/);
  assert.throws(()=>summarizeRegisteredPods([{...running,runtime:null}],registry,now), /ambiguous/);
  assert.throws(()=>summarizeRegisteredPods([running],{},now), /registry/);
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

test("publisher preview rejects a real-shaped response for the wrong account", () => {
  const fixture = `globalThis.fetch = async (url, request) => {
    if (url !== "https://api.runpod.io/graphql" ||
        !JSON.parse(request.body).query.includes("myself { id pods")) {
      throw new Error("Unexpected provider call");
    }
    return Response.json({data:{myself:{id:"fixture-other-account", pods:[]}}});
  };`;
  const tool = fileURLToPath(new URL("../../tools/pod_status_sync.mjs",import.meta.url));
  const mock = "data:text/javascript;base64,"+Buffer.from(fixture).toString("base64");
  const env = {...process.env, RUNPOD_API_KEY:"fixture", BIGBOUNCE_RUNPOD_ACCOUNT_ID:"fixture-owning-account"};
  const rejected = spawnSync(process.execPath,["--import",mock,tool,"--supabase-observation"],{env,encoding:"utf8"});
  assert.equal(rejected.status,1);
  assert.match(rejected.stderr,/does not match the registered owning account/);
  assert.equal(rejected.stdout,"");

  env.BIGBOUNCE_RUNPOD_ACCOUNT_ID = "fixture-other-account";
  const accepted = spawnSync(process.execPath,["--import",mock,tool,"--supabase-observation"],{env,encoding:"utf8"});
  assert.equal(accepted.status,0,accepted.stderr);
  assert.equal(JSON.parse(accepted.stdout).p_running_pods,0);
  assert.equal(JSON.parse(accepted.stdout).published,false);
});
