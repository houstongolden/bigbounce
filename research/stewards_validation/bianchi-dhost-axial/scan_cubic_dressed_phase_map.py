"""Produce the fixed four-phase calibration at each start clock for one wavelength."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json
import math

from cubic_exact_kinetic_seed import kinetic_boundary
from cubic_exact_kinetic_tensor import kinetic_bessel_boundary
from cubic_incoming_cutoff import CALIBRATION
from replay_cubic_dressed_seed import probe


def run(case, *, factor, boundary):
    clock, theta = case
    return probe(clock, factor, theta, 3e-9, boundary=boundary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("factor", type=float)
    parser.add_argument("--bessel-tensor", action="store_true")
    parser.add_argument("--held-out-phase", type=float)
    args = parser.parse_args()
    if not math.isfinite(args.factor) or args.factor <= 0:
        parser.error("the wavenumber ratio must be finite and positive")
    phases = list(CALIBRATION)
    if args.held_out_phase is not None:
        if not math.isfinite(args.held_out_phase) or args.held_out_phase in phases:
            parser.error("the held-out phase must be finite and distinct from the calibration phases")
        phases.append(args.held_out_phase)
    boundary = kinetic_bessel_boundary if args.bessel_tensor else kinetic_boundary
    cases = [(clock, theta) for theta in phases for clock in (-6.5, -8.)]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for row in pool.map(partial(run, factor=args.factor, boundary=boundary), cases):
            print(json.dumps(row, allow_nan=False), flush=True)
