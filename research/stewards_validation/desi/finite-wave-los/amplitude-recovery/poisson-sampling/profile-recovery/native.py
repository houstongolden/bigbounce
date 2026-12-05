"""Cache verified mock1 NGC tracer coordinates/weights outside the repository."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'spatial-profile'))
from profile_noise import DESI, tracer_moments


def native_rows(path, fits_path=None):
    record = json.loads((DESI/'pilot/results.json').read_text())['files']['QSO_ffa_NGC_clustering.dat.fits']
    if not path.exists():
        blocks = {'low': [], 'high': []}
        def collect(region, indices, xyz, weights):
            blocks[region].append(np.column_stack([xyz, weights]))
        if fits_path is not None:
            # Reuse the canonical reader with a local file URL. It checks the
            # complete FITS SHA and row layout before accepting any rows.
            record = dict(record, url=fits_path.resolve().as_uri())
        tracer_moments(record, collect)
        np.savez(path, **{k: np.concatenate(v) for k,v in blocks.items()})
        path.with_suffix('.sha256').write_text(hashlib.sha256(path.read_bytes()).hexdigest())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==path.with_suffix('.sha256').read_text()
    return np.load(path, allow_pickle=False)


if __name__=='__main__':
    native_rows(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else None)
