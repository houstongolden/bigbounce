#!/usr/bin/env node
/**
 * Sync RunPod pod state, or prepare the public BigBounce compute observation.
 *
 * Polls RunPod GraphQL (direct REST — the Python SDK is unreliable),
 * upserts every pod, and optionally attaches a per-job manifest from
 * project-context/SSOT/compute-queue.json (written by the pod-setup
 * workflow; maps podId → jobs[]).
 *
 * Usage:
 *   node tools/pod_status_sync.mjs                 # sync to dev + prod
 *   node tools/pod_status_sync.mjs --prod-only
 *   node tools/pod_status_sync.mjs --supabase-observation          # read-only preview
 *   node tools/pod_status_sync.mjs --supabase-observation --apply  # publish
 *
 * Idempotent. Safe to run from cron/loop.
 */
import { readFileSync, existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const REPO = resolve(dirname(fileURLToPath(import.meta.url)), "..");

function loadEnv() {
  const out = {};
  const p = resolve(REPO, ".env.local");
  if (!existsSync(p)) return out;
  for (const line of readFileSync(p, "utf8").split("\n")) {
    const m = line.match(/^([A-Z_][A-Z0-9_]*)=(.*)$/);
    if (m) out[m[1]] = m[2].trim();
  }
  return out;
}

async function fetchPods(apiKey, expectedAccount) {
  const res = await fetch("https://api.runpod.io/graphql", {
    method: "POST",
    signal: AbortSignal.timeout(15000),
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      query: `query { myself { id pods {
        id name desiredStatus costPerHr gpuCount
        containerDiskInGb volumeInGb
        runtime { uptimeInSeconds }
        machine { gpuDisplayName }
      } } }`,
    }),
  });
  if (!res.ok) throw new Error(`RunPod GraphQL ${res.status}`);
  const json = await res.json();
  if ((json.errors != null && (!Array.isArray(json.errors) || json.errors.length)) ||
      !Array.isArray(json.data?.myself?.pods)) {
    throw new Error("RunPod did not return a complete pod inventory");
  }
  if (expectedAccount && json.data.myself.id !== expectedAccount) {
    throw new Error("RunPod account does not match the registered owning account");
  }
  return json.data.myself.pods;
}

function loadJobManifest() {
  const p = resolve(REPO, "project-context/SSOT/compute-queue.json");
  if (!existsSync(p)) return {};
  try {
    return JSON.parse(readFileSync(p, "utf8"));
  } catch {
    return {};
  }
}

export function summarizeRegisteredPods(pods, registry, observedAt) {
  if (!registry || Array.isArray(registry) || typeof registry !== "object" || !Object.keys(registry).length) {
    throw new Error("BigBounce compute registry is missing or empty");
  }
  const observationTime = Date.parse(observedAt);
  if (!Number.isFinite(observationTime)) throw new Error("Invalid compute observation time");

  let running = 0;
  let cost = 0;
  const seen = new Set();
  for (const pod of pods) {
    if (typeof pod?.id !== "string" || !pod.id || seen.has(pod.id)) {
      throw new Error("RunPod inventory contains missing or duplicate pod identities");
    }
    seen.add(pod.id);
    if (!Object.hasOwn(registry, pod.id)) continue;
    if (pod.desiredStatus === "EXITED" || pod.desiredStatus === "TERMINATED") continue;
    if (pod.desiredStatus !== "RUNNING" ||
        !Number.isFinite(pod.runtime?.uptimeInSeconds) || pod.runtime.uptimeInSeconds < 0 ||
        !Number.isFinite(pod.costPerHr) || pod.costPerHr < 0) {
      throw new Error("A registered pod has ambiguous runtime or cost telemetry");
    }
    running++;
    cost += pod.costPerHr;
  }
  // A missing entry can represent an already stopped pod. A registered
  // unresolved pod cannot be counted as stopped by omission alone.
  for (const [id, registration] of Object.entries(registry)) {
    if (seen.has(id)) continue;
    const start = registration?.startedAt;
    const stop = typeof registration?.stoppedAt === "string" ? Date.parse(registration.stoppedAt) : NaN;
    if (!Number.isFinite(start) || !(start <= stop && stop <= observationTime)) {
      throw new Error("RunPod inventory omits an unresolved registered pod");
    }
  }
  if (cost > 1_000_000) throw new Error("Aggregate compute rate is outside the supported range");
  return { p_observed_at: observedAt, p_running_pods: running, p_hourly_cost_usd: cost };
}

async function publishObservation(observation, env) {
  const base = env.SUPABASE_REST_URL || (env.SUPABASE_URL && env.SUPABASE_URL.replace(/\/$/, "") + "/rest/v1");
  const key = env.SUPABASE_SERVICE_ROLE_KEY;
  if (!base || !key) throw new Error("Supabase REST URL and service-role key are required to publish");
  const response = await fetch(base.replace(/\/$/, "") + "/rpc/record_compute_observation", {
    method: "POST",
    headers: {
      apikey: key,
      ...(key.startsWith("sb_secret_") ? {} : { Authorization: `Bearer ${key}` }),
      "Content-Type": "application/json",
    },
    signal: AbortSignal.timeout(10000),
    body: JSON.stringify(observation),
  });
  if (!response.ok) throw new Error(`Supabase compute observation write failed (${response.status})`);
  if (await response.json() !== true) throw new Error("Compute observation was superseded or already recorded");
}

async function main() {
  const args = process.argv.slice(2);
  const observe = args.includes("--supabase-observation");
  const apply = args.includes("--apply");
  const allowed = observe ? ["--supabase-observation", "--apply"] : ["--prod-only"];
  if (args.some((arg) => !allowed.includes(arg)) || new Set(args).size !== args.length) {
    throw new Error("Use --prod-only, or --supabase-observation with optional --apply");
  }
  const env = loadEnv();
  const apiKey = env.RUNPOD_API_KEY || process.env.RUNPOD_API_KEY;
  if (!apiKey) {
    console.error("No RUNPOD_API_KEY — abort");
    process.exit(1);
  }

  const account = observe ? (process.env.BIGBOUNCE_RUNPOD_ACCOUNT_ID || env.BIGBOUNCE_RUNPOD_ACCOUNT_ID) : undefined;
  if (observe && !account?.trim()) throw new Error("BIGBOUNCE_RUNPOD_ACCOUNT_ID is required for observations");
  const observedAt = new Date().toISOString();
  const pods = await fetchPods(apiKey, account);
  if (observe) {
    const observation = summarizeRegisteredPods(pods, loadJobManifest(), observedAt);
    if (apply) await publishObservation(observation, { ...env, ...process.env });
    console.log(JSON.stringify({ published:apply, ...observation }));
    return;
  }
  const { ConvexHttpClient } = await import("convex/browser");
  const { api } = await import("../convex/_generated/api.js");
  const manifest = loadJobManifest(); // { "<podId>": { jobs: [...], startedAt, purpose } }
  console.log(`RunPod reports ${pods.length} pods`);

  const prodOnly = process.argv.includes("--prod-only");
  const targets = [];
  if (!prodOnly && env.CONVEX_URL) targets.push(env.CONVEX_URL);
  // prod deployment (site reads NEXT_PUBLIC_CONVEX_URL at build; both kept in sync)
  targets.push("https://diligent-wolverine-324.convex.cloud");

  for (const url of [...new Set(targets)]) {
    const client = new ConvexHttpClient(url);
    for (const pod of pods) {
      const status =
        pod.desiredStatus === "RUNNING"
          ? "running"
          : pod.desiredStatus === "EXITED"
            ? "exited"
            : "terminated";
      const meta = manifest[pod.id] || {};
      const uptimeS = pod.runtime?.uptimeInSeconds || 0;
      const startedAt = meta.startedAt || Date.now() - uptimeS * 1000;
      await client.mutation(api.pods.upsert, {
        podId: pod.id,
        name: pod.name,
        status,
        gpu: pod.machine?.gpuDisplayName || "unknown",
        volumeGb: pod.volumeInGb || 0,
        containerGb: pod.containerDiskInGb || 0,
        hourlyCostUsd: status === "running" ? pod.costPerHr : 0,
        startedAt,
        totalCostUsd: meta.totalCostUsd ?? (uptimeS / 3600) * pod.costPerHr,
        purpose: meta.purpose || "(no manifest entry — see compute-queue.json)",
        artifactsBackedUp: meta.artifactsBackedUp ?? false,
        backupLocations: meta.backupLocations ?? [],
        jobs: meta.jobs,
      });
      console.log(`  [${url.includes("diligent") ? "prod" : "dev"}] ${pod.id} ${pod.name} → ${status}${meta.jobs ? ` (${meta.jobs.length} jobs)` : ""}`);
    }
  }
  console.log("Sync complete.");
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch((e) => {
    console.error(e.message);
    process.exitCode = 1;
  });
}
