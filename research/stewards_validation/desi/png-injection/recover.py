"""Paired threshold-tracer response to squeezed local primordial mode coupling."""
import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "masked-field"))
from validate import BOX, DIGEST, N, random_mask

SEED, DRAWS, SHORT_PER_CELL = 410273, 512, 1024
FNL, NU = 100., 1.5
AS, NS, H, KPIVOT = 2.083e-9, .9649, .6736, .05


def calculate(path):
    mask, rows = random_mask(path)
    cells = mask > 0
    w = mask[cells]
    k = 2*np.pi*np.fft.fftfreq(N, d=BOX/N)
    radius = np.sqrt(sum(v*v for v in np.meshgrid(k, k, k, indexing="ij")))
    keep = (radius > 0) & (radius <= .003)
    power = np.zeros_like(radius)
    q = radius[keep]
    power[keep] = (9/25)*2*np.pi**2*AS*(H*q/KPIVOT)**(NS-1)/q**3
    fft_scale = np.sqrt(power/(BOX/N)**3)
    rng = np.random.default_rng(SEED)
    fraction = .5*math.erfc(NU/math.sqrt(2))
    bphi = 2*NU*math.exp(-.5*NU**2)/(math.sqrt(2*np.pi)*fraction)
    vals = []
    for _ in range(DRAWS):
        def long_field():
            white = rng.standard_normal(mask.shape)
            return np.fft.ifftn(np.fft.fftn(white)*fft_scale).real[cells]
        phi = long_field()
        independent = long_field()
        short = rng.standard_normal((len(w), SHORT_PER_CELL))
        def abundance(scale):
            return (short > (NU/scale)[:, None]).mean(axis=1)/fraction - 1
        base = abundance(np.ones_like(phi))
        def fit(field, tracer):
            centered = field - w @ field
            return (w*centered) @ tracer / ((w*centered) @ centered*bphi)
        diff = []
        for f in (FNL, -FNL):
            scale = 1 + 2*f*phi
            if np.any(scale <= 0):
                raise ValueError("Threshold inversion outside perturbative regime")
            diff.append(abundance(scale)-base)
        odd = (diff[0]-diff[1])/2
        vals.append([fit(phi, d) for d in diff] +
                    [fit(phi, base), fit(independent, odd), fit(phi, odd)])
    vals = np.asarray(vals)
    keys = ["plus_minus_baseline", "minus_minus_baseline", "unpaired_zero",
            "independent_long_control", "paired_odd"]
    stats = {key: dict(mean=x.mean(), mc_se=x.std(ddof=1)/math.sqrt(DRAWS),
                       single_draw_sd=x.std(ddof=1)) for key,x in zip(keys,vals.T)}
    for key, truth in zip(keys, [FNL,-FNL,0,0,FNL]):
        if abs(stats[key]["mean"]-truth) > 5*stats[key]["mc_se"]:
            raise ValueError(f"Failed response check: {key}")
    return dict(input_sha256=DIGEST, mask_rows=rows, occupied_cells=len(w), mesh=N,
                box_mpc_h=BOX, k_long_range_h_mpc=[q.min(),q.max()], signed_modes=len(q),
                draws=DRAWS, short_draws_per_cell=SHORT_PER_CELL, seed=SEED,
                threshold_sigma=NU, fraction=fraction, analytic_bphi=bphi,
                primordial_phi_rms=np.sqrt(power.sum()/BOX**3),
                input_fnl=[FNL,-FNL], results=stats, numpy=np.__version__)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("random_catalog",type=Path)
    print(json.dumps(calculate(parser.parse_args().random_catalog),indent=2))
