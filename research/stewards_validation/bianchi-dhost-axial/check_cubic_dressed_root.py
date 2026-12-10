"""Integrate directly on both sides of a fitted earlier-start zero."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import partial
import json

from replay_cubic_dressed_seed import probe


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("factor", type=float)
    parser.add_argument("root", type=float)
    args = parser.parse_args()
    phases = (args.root - .001, args.root + .001)
    with ProcessPoolExecutor(max_workers=2) as pool:
        for row in pool.map(partial(probe, -8., args.factor, rtol=3e-9), phases):
            print(json.dumps(row, allow_nan=False), flush=True)
