"""Recompute the published finite-rule sensitivity summaries from the raw curves."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent
data = json.loads((ROOT/'angular96.json').read_text())
pair = json.loads((ROOT/'pair-oracle.json').read_text())
primary = data['primary']
index = primary['bin_index']
assert data['output_k'][index] == primary['output_k']
assert len(data['quadratures']) == 3 and data['evaluated_antipodal_directions'] == 128
curves = [rule['curve'] for rule in data['quadratures']]
summary = {}
for channel, name in enumerate(data['source_channels']):
    cols = [curve[channel] for curve in curves]
    scale = max(abs(value) for value in cols[1])
    assert abs(scale-primary['reference_peaks'][channel]) < 1e-8
    raw_at_bin = [curve[index] for curve in cols]
    scaled_at_bin = [value/scale for value in raw_at_bin]
    axis = list(zip(*cols,strict=True))
    spread = max(raw_at_bin)-min(raw_at_bin)
    deviation = max(abs(value-raw_at_bin[1]) for value in raw_at_bin)
    assert deviation < abs(raw_at_bin[1])
    expected = primary['rules']
    assert all(abs(p-value[channel]) < 1e-13 for p,value in zip(scaled_at_bin,expected,strict=True))
    if channel > 0:
        assert all(value < 0 for value in scaled_at_bin) and primary['single'][channel] > 0
    summary[name] = {'reference_peak':scale, 'rules_normalized_at_registered_bin':scaled_at_bin,
                     'max_pairwise_percent_at_registered_bin':100*spread/scale,
                     'max_pairwise_percent_across_output_bins':100*max(max(col)-min(col) for col in axis)/scale}

assert max(pair['max_sparse_vs_dense_repaint_error']) < 1e-10
assert max(pair['max_antipodal_error']) < 1e-12
print(json.dumps({'registered_output_k':primary['output_k'], 'channels':summary,
                  'raw_sha256':hashlib.sha256((ROOT/'angular96.json').read_bytes()).hexdigest()},
                 indent=2,allow_nan=False))
