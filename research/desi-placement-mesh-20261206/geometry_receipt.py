"""Audit exact Fourier mode identities and multiplicities at all tested meshes."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

SIZES = (96,128,192)
BOX = 9000.
EDGES = np.arange(.002, .02001, .002)


def audit(size):
    f = np.fft.fftfreq(size)
    h = np.fft.rfftfreq(size)
    wave = np.ix_(f * 2 * np.pi * size / BOX, f * 2 * np.pi * size / BOX,
                   h * 2 * np.pi * size / BOX)
    radius = np.sqrt(sum(axis**2 for axis in wave))
    bins = np.searchsorted(EDGES, radius, side="right") - 1
    xx, yy, zz = np.nonzero((bins >= 0) & (bins < len(EDGES) - 1))
    ids = np.column_stack([np.rint(f[xx]*size), np.rint(f[yy]*size), np.rint(h[zz]*size)]).astype(np.int64)
    assert np.abs(ids).max() < SIZES[0]//2
    weights = 2 - (ids[:, 2] == 0)
    active_bins = bins[xx,yy,zz]
    entries = np.column_stack([active_bins, ids, weights])
    entries = np.array(sorted(map(tuple,entries)), dtype="<i8")
    return entries


if __name__ == "__main__":
    base = audit(SIZES[0])
    for size in SIZES[1:]:
        np.testing.assert_array_equal(base,audit(size))
    output = dict(mesh_sizes=SIZES, identical_mode_identities_and_multiplicity=True,
                  hash_columns=["shell","n_x","n_y","n_z","multiplicity"],
                  mode_identity_sha256=hashlib.sha256(base.tobytes()).hexdigest(),
                  shell_counts=np.bincount(base[:,0],weights=base[:,-1]).astype(int).tolist())
    Path(sys.argv[1]).write_text(json.dumps(output,indent=2)+"\n")
