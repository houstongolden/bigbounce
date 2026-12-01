#!/usr/bin/env python3
"""Row 24 gate A: the Bardeen-chart engine must reproduce lane 9b-2's f_NL^after = -1.2488 on the sharp
Quintin-type background (no crossing, no finite part).  Run this before anything else."""
import json, os, time
import numpy as np
import row24_engine as E

t0 = time.time()
K3, K2 = E.L9.build_kernels()
K3f = E.L9.kernel_fn(K3)
ref = json.load(open(os.path.join(E.HERE, "..", "lane9b2_s2_rawadm", "results.json")))["S2"]["k_scan"]
bg = E.SharpQuintin()
out = {"gate_A_sharp_quintin": []}
for kt in (1e-3, 3e-3, 1e-2):
    fac = min(50.0, 0.2 / kt)
    r, _ = E.run(bg, K3f, kt, fac)
    r2, _ = E.run(bg, K3f, kt, fac, hfac=0.5)
    rf = ref[str(kt)]
    S1 = E.s1_growing(bg, kt, fac)
    row = dict(k_etaB=kt, f_NL_after=r["f_NL_after"], lane9b2=rf["f_NL_after"], diff=r["f_NL_after"] - rf["f_NL_after"],
               f_NL_before=r["f_NL_before_dust"], lane9b2_before=rf["f_NL_before"], step_halving_diff=r2["f_NL_after"] - r["f_NL_after"],
               parts=r["parts"], lane9b2_parts=rf["parts"], R_bardeen_over_S1=abs(r["zeta_growing_star"] / S1), diag=r["diag"])
    out["gate_A_sharp_quintin"].append(row)
    print("k eta_B=%g: f_after %+.6f (lane 9b-2 %+.6f, diff %+.1e) | before %+.6f (%+.6f) | parts %s | R %.6f | step-halving %+.1e | Wronskian dev %.1e"
          % (kt, row["f_NL_after"], row["lane9b2"], row["diff"], row["f_NL_before"], row["lane9b2_before"],
             {k: round(v, 4) for k, v in r["parts"].items()}, row["R_bardeen_over_S1"], row["step_halving_diff"], r["diag"]["wronskian_dev"]), flush=True)
out["passed"] = bool(max(abs(r["diff"]) for r in out["gate_A_sharp_quintin"]) < 2e-3)
out["runtime_s"] = time.time() - t0
print("gate A", "PASS" if out["passed"] else "FAIL", "(%.1f s)" % out["runtime_s"])
json.dump(out, open(os.path.join(E.HERE, "gate_quintin.json"), "w"), indent=1)
