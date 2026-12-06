"""Check the staged results against a fresh 96³ and 128³ replay."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


def digest(path):
    with path.open('rb') as stream:
        return sha256(stream.read()).hexdigest()


def check(archived, replay):
    a, b = (json.loads(path.read_text()) for path in (archived, replay))
    for key in ('mesh', 'box', 'channels', 'native_receipt_sha256', 'source_template_sha256'):
        assert a[key] == b[key], key
    np.testing.assert_allclose(a['output_k'], b['output_k'], rtol=1e-12, atol=0)
    for expected, observed in zip(a['shells'], b['shells'], strict=True):
        for key in ('directions', 'radius_squared', 'mode_count_including_conjugates'):
            assert expected[key] == observed[key], key
        for key in ('mean_template', 'single_direction_template'):
            first, second = (np.array(shell[key]) for shell in (expected, observed))
            peak = np.max(abs(first), axis=1)
            np.testing.assert_array_less(np.max(abs(first - second), axis=1) / peak, 1e-10)
        for key in ('archive_error', 'rotation_error'):
            assert max(observed[key]) < 1e-10, key
    return {'mesh': a['mesh'], 'sha256': digest(replay), 'identical': digest(archived) == digest(replay)}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('export', type=Path)
    args = cli.parse_args()
    base = Path(__file__).resolve().parent
    records = [check(base/name, args.export/name) for name in ('mesh96.json','mesh128.json')]
    print(json.dumps(records, indent=2))
