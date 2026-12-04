"""Reuse the pinned full-mask ingestion with a compact disk-backed position sink."""
import json
import os
from pathlib import Path
import sys
from unittest.mock import patch
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'full-mask'))
import stream

class Selection:
    def __init__(self, shapes):
        self.count = 0
        self.weight = np.zeros(1)
        self.file = open(HERE / 'selected.partial', 'wb')
    def add(self, pos, los, w):
        self.count += len(w)
        self.weight[0] += w.sum()
        np.column_stack((pos, w)).astype('<f8', copy=False).tofile(self.file)

if __name__ == '__main__':
    with patch.object(stream, 'Mask', Selection):
        selection, meta = stream.read_mask()
    selection.file.close()
    import hashlib
    meta['selection_sha256'] = hashlib.file_digest(open(HERE/'selected.partial','rb'), 'sha256').hexdigest()
    assert (HERE/'selected.partial').stat().st_size == meta['selected'] * 32
    os.replace(HERE/'selected.partial', HERE/'selected.f64')
    (HERE/'selection.json').write_text(json.dumps(meta, indent=2)+'\n')
