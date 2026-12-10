"""Produce the fixed four-phase calibration at each start clock for one wavelength."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json

from cubic_incoming_cutoff import CALIBRATION
from replay_cubic_dressed_seed import probe


def run(case, factor):
    clock, theta = case
    return probe(clock, factor, theta, 3e-9)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("factor", type=float, choices=(0.8, 0.82))
    factor = parser.parse_args().factor
    cases = [(clock, theta) for theta in CALIBRATION for clock in (-6.5, -8.)]
    with ProcessPoolExecutor(max_workers=3) as pool:
        for row in pool.map(partial(run, factor=factor), cases):
            print(json.dumps(row, allow_nan=False), flush=True)
