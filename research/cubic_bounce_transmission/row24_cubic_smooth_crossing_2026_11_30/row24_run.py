#!/usr/bin/env python3
"""Row 24 production run: gates, then the LQC and poly cubic-order f_NL^after with convergence and the
continuation-parameter dependence.  Writes results.json and row24_run.log.  Nothing is tuned."""
import json, os, sys, time
import numpy as np
import row24_engine as E

LOG = []


def log(s=""):
    print(s, flush=True); LOG.append(s)


def main():
    t0 = time.time()
    K3, K2 = E.L9.build_kernels()
    K3f = E.L9.kernel_fn(K3)
    out = {"date": "2026-11-30", "kernel_terms": len(E.L9.sp.Add.make_args(K3)), "squeeze": E.SQUEEZE}
    ref = json.load(open(os.path.join(E.HERE, "..", "lane9b2_s2_rawadm", "results.json")))["S2"]["k_scan"]

    # ------------------------------------------------------------------ gate A
    log("=" * 96); log("GATE A  sharp Quintin-type background, Bardeen chart vs committed lane 9b-2 (no crossing)")
    bq, gA = E.SharpQuintin(), []
    for kt in (1e-3, 3e-3, 1e-2):
        fac = min(50.0, 0.2 / kt)
        r, _ = E.run(bq, K3f, kt, fac)
        d = r["f_NL_after"] - ref[str(kt)]["f_NL_after"]
        gA.append(dict(k_etaB=kt, f_NL_after=r["f_NL_after"], lane9b2=ref[str(kt)]["f_NL_after"], diff=d,
                       f_NL_before=r["f_NL_before_dust"], wronskian_dev=r["diag"]["wronskian_dev"]))
        log("   k eta_B=%g  f_after %+.6f  lane 9b-2 %+.6f  diff %+.1e   f_before %+.6f" % (kt, r["f_NL_after"], ref[str(kt)]["f_NL_after"], d, r["f_NL_before_dust"]))
    r15, _ = E.run(bq, K3f, 1e-3, 15.0)
    out["gate_A"] = dict(rows=gA, f_after_eta_star_15=r15["f_NL_after"], passed=bool(max(abs(g["diff"]) for g in gA) < 1e-4))
    log("   eta*=15 eta_B: %+.6f ;  gate A %s" % (r15["f_NL_after"], "PASS" if out["gate_A"]["passed"] else "FAIL"))
    if not out["gate_A"]["passed"]:
        return out

    # ------------------------------------------------------------------ gate B
    log("\nGATE B  Quintin-type with the Hdot jump smoothed over half-width d (simple zero of Hdot, finite part used);")
    log("        d -> 0 must return the sharp value %+.6f" % gA[0]["f_NL_after"])
    gB = {}
    for sym in (False, True):
        rows = []
        for d in (0.1, 0.05, 0.025, 0.0125):
            bg = E.SmoothQuintin(d, sym=sym)
            r, _ = E.run(bg, K3f, 1e-3, 50.0)
            r2, _ = E.run(bg, K3f, 1e-3, 50.0, r_fac=0.5)
            rows.append(dict(d=d, f_NL_after=r["f_NL_after"], r_halved=r2["f_NL_after"], crossings=bg.wc,
                             crossing_asymmetry=bg.wc[0] + bg.wc[1]))
            log("   %s d=%-7g f_after %+.6f  (circle radius halved: %+.6f)  crossings %+.6f %+.6f"
                % ("symmetric " if sym else "one-sided ", d, r["f_NL_after"], r2["f_NL_after"], bg.wc[0], bg.wc[1]))
        f = [x["f_NL_after"] for x in rows]
        order = float(np.log2(abs((f[-3] - f[-2]) / (f[-2] - f[-1]))))
        rich = f[-1] + (f[-1] - f[-2]) / (2.0**order - 1.0)
        gB["symmetric" if sym else "one_sided"] = dict(rows=rows, observed_order=order, richardson_limit=rich,
                                                      limit_minus_sharp=rich - gA[0]["f_NL_after"])
        log("      observed order d^%.2f ; Richardson limit %+.6f ; limit - sharp = %+.1e" % (order, rich, rich - gA[0]["f_NL_after"]))
    gB["passed"] = bool(max(abs(gB[k]["limit_minus_sharp"]) for k in ("symmetric", "one_sided")) < 1e-3)
    out["gate_B"] = gB
    log("   gate B %s" % ("PASS" if gB["passed"] else "FAIL"))
    if not gB["passed"]:
        return out

    # ------------------------------------------------------------------ LQC and poly
    T_S1 = {"lqc": 0.24999984, "poly": 0.19550111}          # committed a2_transmission_linear values (S1)
    R_PV = {"lqc": 0.5, "poly": 0.375}                      # row 9b closed forms
    NU_S1 = {"lqc": float(np.pi), "poly": 3.0232}           # row 9b: member that returns R = 1
    for name, mk in (("lqc", lambda **kw: E.LQC(**kw)), ("poly", lambda **kw: E.Poly(**kw))):
        log("\n" + "=" * 96); log("BACKGROUND %s" % name)
        bg = mk()
        res = {}
        # principal value: k and eta* scans
        scan = []
        for kt in (1e-3, 3e-3, 1e-2):
            Ic = None
            for fac in (10.0, 15.0, 20.0, 30.0, 50.0):
                if kt * fac > 0.2 + 1e-12:
                    continue
                r, Ic = E.run(bg, K3f, kt, fac, Ic=Ic)
                scan.append(dict(k_etaB=kt, eta_star_over_etaB=fac, f_NL_after=r["f_NL_after"], parts=r["parts"], diag={k: v for k, v in r["diag"].items() if k != "pole_table"}))
                log("   PV  k eta_B=%-6g eta*=%-4g eta_B  f_after %+.6f   [Wronskian dev %.1e]" % (kt, fac, r["f_NL_after"], r["diag"]["wronskian_dev"]))
        res["principal_value_scan"] = scan
        base, Ic0 = E.run(bg, K3f, 1e-3, 15.0)
        res["headline_PV"] = dict(k_etaB=1e-3, eta_star_over_etaB=15.0, f_NL_after=base["f_NL_after"], parts=base["parts"])
        res["pole_structure"] = base["diag"]["pole_table"]
        for p in base["diag"]["pole_table"]:
            log("   crossing at %+.4f: double pole (ln^0) %.6e  analytic 6 J prod(k^2 Phi)/(a^3 h^2) %.6e ; simple-pole coefficients of ln^0..3: %s ; cubic pole: %s"
                % (p["crossing_at"], p["double_pole_ln0"], p["double_pole_analytic"], ["%.3e" % x for x in p["simple_pole_ln0123"]], ["%.1e" % x for x in p["cubic_pole_ln0123"]]))
        # convergence
        conv = {}
        conv["circle_radius"] = {str(rf): E.run(bg, K3f, 1e-3, 15.0, r_fac=rf, Ic=Ic0)[0]["f_NL_after"] for rf in (0.5, 1.0, 2.0)}
        conv["quadrature_step"] = {str(h): E.run(bg, K3f, 1e-3, 15.0, hfac=h, Ic=Ic0)[0]["f_NL_after"] for h in (1.0, 0.5)}
        conv["contour"] = {"delta0.30": E.run(bg, K3f, 1e-3, 15.0, delta=0.30)[0]["f_NL_after"],
                           "npts60001": E.run(bg, K3f, 1e-3, 15.0, npts_c=60001)[0]["f_NL_after"]}
        if name == "lqc":
            conv["dust_match_point"] = {"t=-%g" % tm: E.run(mk(t_match=tm), K3f, 1e-3, 15.0)[0]["f_NL_after"] for tm in (500.0, 2000.0, 8000.0)}
        else:
            conv["dust_match_point"] = {"eta=-%g eta_B" % mf: E.run(mk(match_fac=mf), K3f, 1e-3, 15.0)[0]["f_NL_after"] for mf in (200.0, 400.0, 800.0)}
            conv["reparametrisation_eta=w+kappa*w^3"] = {str(kp): E.run(mk(kappa=kp), K3f, 1e-3, 15.0)[0]["f_NL_after"] for kp in (0.0, 0.3, 1.0)}
        # the same checks away from the principal value (the asymmetric excision must also be r-independent)
        conv["circle_radius_at_nu_a=0.5"] = {str(rf): E.run(bg, K3f, 1e-3, 15.0, r_fac=rf, nu_a=0.5, Ic=Ic0)[0]["f_NL_after"] for rf in (0.5, 1.0, 2.0)}
        conv["circle_radius_at_nu=1"] = {str(rf): E.run(bg, K3f, 1e-3, 15.0, r_fac=rf, nu=1.0, Ic=Ic0)[0]["f_NL_after"] for rf in (0.5, 1.0, 2.0)}
        if name == "poly":
            conv["reparametrisation_at_nu_a=0.5"] = {str(kp): E.run(mk(kappa=kp), K3f, 1e-3, 15.0, nu_a=0.5)[0]["f_NL_after"] for kp in (0.0, 0.3, 1.0)}
        res["convergence"] = conv
        for k_, v in conv.items():
            log("   convergence %-34s %s" % (k_, {a: round(b, 7) for a, b in v.items()}))
        res["convergence_spread"] = float(max(max(d.values()) - min(d.values()) for d in conv.values()))
        # linear gate: R against row 9b
        S1 = E.s1_growing(bg, 1e-3, 50.0)
        r50, Ic50 = E.run(bg, K3f, 1e-3, 50.0)
        Rpv = abs(r50["zeta_growing_star"] / S1)
        res["R_gate"] = dict(R_PV=Rpv, row9b_closed_form=R_PV[name], rel=Rpv / R_PV[name] - 1)
        log("   linear gate: R(PV) = %.6f  (row 9b closed form %.4f, rel %+.1e)" % (Rpv, R_PV[name], Rpv / R_PV[name] - 1))
        # time-symmetric family (row 9b's nu)
        fam = []
        for nu in (-1.0, -0.5, 0.0, 0.5, 1.0, 2.0, NU_S1[name]):
            r, _ = E.run(bg, K3f, 1e-3, 15.0, nu=nu, Ic=Ic0)
            r5, _ = E.run(bg, K3f, 1e-3, 50.0, nu=nu, Ic=Ic50)
            R = abs(r5["zeta_growing_star"] / S1)
            lin = -35.0 / 16.0 * T_S1[name] / R
            fam.append(dict(nu=nu, R=R, linear_transfer=lin, f_NL_after=r["f_NL_after"], Delta=r["f_NL_after"] - lin, parts=r["parts"]))
            log("   symmetric family nu=%+.4f  R %.5f  linear transfer %+.4f  f_after %+.6f  Delta = f_after - linear = %+.4f" % (nu, R, lin, r["f_NL_after"], r["f_NL_after"] - lin))
        res["time_symmetric_family"] = fam
        # time-asymmetric direction (same shift at both crossings), and one crossing at a time
        asym = []
        for nua in (-1.0, -0.5, -0.25, -0.1, 0.1, 0.25, 0.5, 1.0):
            r, _ = E.run(bg, K3f, 1e-3, 15.0, nu_a=nua, Ic=Ic0)
            r5, _ = E.run(bg, K3f, 1e-3, 50.0, nu_a=nua, Ic=Ic50)
            R = abs(r5["zeta_growing_star"] / S1)
            asym.append(dict(nu_a=nua, R=R, f_NL_after=r["f_NL_after"], linear_transfer=-35.0 / 16.0 * T_S1[name] / R))
            log("   asymmetric direction nu_a=%+.2f (nu'_1 = nu'_2 = nu_a)  R %.5f  f_after %+.6f" % (nua, R, r["f_NL_after"]))
        res["time_asymmetric_direction"] = asym
        one = []
        for (n1, n2) in ((0.5, 0.0), (-0.5, 0.0), (0.0, 0.5), (0.0, -0.5)):
            r, _ = E.run(bg, K3f, 1e-3, 15.0, nu=0.5 * (n2 - n1), nu_a=0.5 * (n1 + n2), Ic=Ic0)
            one.append(dict(nu_prime_1=n1, nu_prime_2=n2, f_NL_after=r["f_NL_after"]))
            log("   single-crossing shift (nu'_1, nu'_2) = (%+.1f, %+.1f)  f_after %+.6f" % (n1, n2, r["f_NL_after"]))
        res["single_crossing_shifts"] = one
        ya = np.array([a["f_NL_after"] for a in asym]); xa = np.array([a["nu_a"] for a in asym])
        m = np.abs(xa) <= 0.25
        res["slope_df_dnu_a_at_PV"] = float(np.polyfit(xa[m], ya[m], 1)[0])
        ys = [f["f_NL_after"] for f in fam]
        res["summary"] = dict(f_NL_after_PV=base["f_NL_after"], symmetric_family_min=min(ys), symmetric_family_max=max(ys),
                              asymmetric_min=float(ya.min()), asymmetric_max=float(ya.max()),
                              slope_df_dnu_a_at_PV=res["slope_df_dnu_a_at_PV"], convergence_spread=res["convergence_spread"])
        log("   SUMMARY %s: f_after(PV) = %+.5f ; symmetric family nu in [-1, nu_S1]: [%+.5f, %+.5f] ; asymmetric |nu_a| <= 1: [%+.4f, %+.4f] ; d f/d nu_a = %+.4f ; convergence spread %.1e"
            % (name, base["f_NL_after"], min(ys), max(ys), ya.min(), ya.max(), res["slope_df_dnu_a_at_PV"], res["convergence_spread"]))
        out[name] = res
    out["runtime_s"] = time.time() - t0
    log("\nDONE (%.1f s)" % out["runtime_s"])
    return out


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore", category=Warning, module="scipy")
    o = main()
    json.dump(o, open(os.path.join(E.HERE, "results.json"), "w"), indent=1, default=float)
    open(os.path.join(E.HERE, "row24_run.log"), "w").write("\n".join(LOG) + "\n")
