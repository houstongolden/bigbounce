"use client";

import { useEffect, useState } from "react";
import { StatRow } from "@/components/primitives";
import { getComputeObservation, observationFreshnessMs, type ComputeObservation } from "@/lib/computeObservation";

export function ComputeObservationPanel({rest, publicKey}: {rest: string; publicKey: string}) {
  const [compute, setCompute] = useState<ComputeObservation | null>(null);

  useEffect(() => {
    let active = true;
    let refreshTimer: number;
    let expiryTimer: number;
    async function refresh() {
      const result = await getComputeObservation(rest, publicKey);
      if (!active) return;
      window.clearTimeout(expiryTimer);
      setCompute(result);
      if (result) {
        const remaining = Date.parse(result.observed_at) + observationFreshnessMs - Date.now();
        expiryTimer = window.setTimeout(() => setCompute(null), Math.max(0, remaining));
      }
      refreshTimer = window.setTimeout(refresh, 60_000);
    }
    void refresh();
    return () => {
      active = false;
      window.clearTimeout(refreshTimer);
      window.clearTimeout(expiryTimer);
    };
  }, [rest, publicKey]);

  if (!compute) return <p className="row-purpose">Compute telemetry is unavailable.</p>;

  return <>
    <p className="row-purpose">
      RunPod reported {compute.running_pods} running registered BigBounce {compute.running_pods === 1 ? "pod" : "pods"} at{" "}
      <time dateTime={compute.observed_at}>{new Date(compute.observed_at).toISOString().slice(0, 16).replace("T", " ")} UTC</time>.
    </p>
    {compute.running_pods > 0 && (
      <StatRow items={[{ value: `$${compute.hourly_cost_usd.toFixed(2)}/hr`, label: "Reported compute rate" }]} />
    )}
  </>;
}
