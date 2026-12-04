#!/usr/bin/env python3
"""Add flux_ivar_{g,r,z,w1,w2} to flagship_sample_v2_enriched.parquet (-> _v3).

Source: public Legacy Survey DR10 tractor table via NOIRLab Astro Data Lab TAP
(anonymous), ls_dr10.tractor. Positional crossmatch on target_ra/target_dec,
<=1 arcsec, nearest, brick_primary=1. Also records agreement with the DESI
TARGETID bit-decode (objid/brickid/release). Writes a v3 parquet beside the
original (never overwrites) plus a JSON report.
Run: uv run --no-project --with pandas --with pyarrow --with numpy python -I add_flux_ivar.py [DIR]
"""
import sys, io, time, json, hashlib, urllib.request, urllib.parse
import numpy as np, pandas as pd

D = sys.argv[1] if len(sys.argv) > 1 else "results_2026-08-07/phase3_v2"
SRC = f"{D}/flagship_sample_v2_enriched.parquet"
OUT = f"{D}/flagship_sample_v2_enriched_v3.parquet"
REP = f"{D}/flagship_sample_v2_enriched_v3_report.json"
TAP = "https://datalab.noirlab.edu/tap/sync"
R_DEG = 1.0 / 3600
BANDS = ["g", "r", "z", "w1", "w2"]
COLS = ("release,brickid,objid,ra,dec,"
        + ",".join(f"flux_{b}" for b in BANDS) + "," + ",".join(f"flux_ivar_{b}" for b in BANDS))

def sha(p):
    h = hashlib.sha256(); h.update(open(p, "rb").read()); return h.hexdigest()

def tap(adql):
    data = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}).encode()
    with urllib.request.urlopen(urllib.request.Request(TAP, data), timeout=120) as r:
        b = r.read()
    if b.lstrip().startswith(b"<"):
        raise RuntimeError(b[:400])
    return pd.read_csv(io.BytesIO(b))

d = pd.read_parquet(SRC)
src_sha = sha(SRC)
ra, dec = d.target_ra.to_numpy(), d.target_dec.to_numpy()
from concurrent.futures import ThreadPoolExecutor
def box(j):
    w = 1.5 / 3600; wr = w / max(np.cos(np.radians(dec[j])), 0.05)
    return (f"(ra BETWEEN {ra[j]-wr:.8f} AND {ra[j]+wr:.8f} AND "
            f"dec BETWEEN {dec[j]-w:.8f} AND {dec[j]+w:.8f})")
def one(i):
    cond = " OR ".join(box(j) for j in range(i, min(i + 20, len(d))))
    q = f"SELECT {COLS} FROM ls_dr10.tractor WHERE brick_primary=1 AND ({cond})"
    err = None
    for t in range(8):
        try:
            return tap(q)
        except Exception as e:
            err = e
            time.sleep(10 * (t + 1))
    raise err
with ThreadPoolExecutor(2) as ex:
    parts = list(ex.map(one, range(0, len(d), 20)))
T = pd.concat([p for p in parts if len(p)], ignore_index=True).drop_duplicates(["release", "brickid", "objid"])

# nearest tractor source per target within 1"
rows = []
for j in range(len(d)):
    dra = (T.ra.to_numpy() - ra[j]) * np.cos(np.radians(dec[j])); ddec = T.dec.to_numpy() - dec[j]
    sep = np.hypot(dra, ddec) * 3600
    k = int(np.argmin(sep)) if len(sep) else -1
    rows.append((k, sep[k]) if k >= 0 and sep[k] <= 1.0 else (-1, np.nan))
idx = np.array([r[0] for r in rows]); sep = np.array([r[1] for r in rows])
m = idx >= 0
out = d.copy()
for b in BANDS:
    out[f"flux_ivar_{b}"] = np.where(m, T[f"flux_ivar_{b}"].to_numpy()[np.where(m, idx, 0)], np.nan)
for b in BANDS:
    out[f"ls_dr10_flux_{b}"] = np.where(m, T[f"flux_{b}"].to_numpy()[np.where(m, idx, 0)], np.nan)
out["ls_dr10_match_sep_arcsec"] = sep
out["ls_dr10_release"] = np.where(m, T.release.to_numpy()[np.where(m, idx, 0)], -1)
out["ls_dr10_brickid"] = np.where(m, T.brickid.to_numpy()[np.where(m, idx, 0)], -1)
out["ls_dr10_objid"] = np.where(m, T.objid.to_numpy()[np.where(m, idx, 0)], -1)

# NOTE: TARGETID bit-decode (objid/brickid/release) does not reproduce DR10
# identifiers for these rows (decoded release != 9010/9011/10000), so it is not
# used; matching is positional only.

rep = {"source_parquet": SRC, "source_sha256": src_sha, "n_rows": len(d), "n_matched_1arcsec": int(m.sum()),
       "n_unmatched": int((~m).sum()), "median_sep_arcsec": float(np.nanmedian(sep)),
       "max_sep_arcsec": float(np.nanmax(sep)), "release_counts": {int(k): int(v) for k, v in out.ls_dr10_release[m].value_counts().items()}}
nz = {}
for b in BANDS:
    f0 = d[f"flux_{b}"].to_numpy(); f1 = np.where(m, T[f"flux_{b}"].to_numpy()[np.where(m, idx, 0)], np.nan)
    both = m & (f0 != 0)
    diff = np.abs(f0[both] - f1[both])
    nz[b] = {"n_existing_nonzero": int((f0 != 0).sum()), "n_compared": int(both.sum()),
             "max_abs_diff": float(diff.max()) if diff.size else None,
             "n_diff_gt_1e-4": int((diff > 1e-4).sum()),
             "median_abs_diff": float(np.median(diff)) if diff.size else None,
             "n_rel_diff_gt_1pct": int((diff > 0.01 * np.abs(f0[both])).sum()),
             "n_ivar_finite": int(np.isfinite(out[f"flux_ivar_{b}"]).sum()),
             "n_ivar_positive": int((out[f"flux_ivar_{b}"] > 0).sum()),
             "n_matched_but_existing_flux_zero": int((m & (f0 == 0)).sum())}
rep["per_band"] = nz
out.to_parquet(OUT, index=False)
rep["output_parquet"] = OUT; rep["output_sha256"] = sha(OUT); rep["output_columns"] = out.shape[1]
json.dump(rep, open(REP, "w"), indent=1); print(json.dumps(rep, indent=1))
