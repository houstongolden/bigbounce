"""Check sign and summarize mesh sensitivity for the frozen shell experiment."""
import argparse
import json
from pathlib import Path
import numpy as np


def summarize(first, second):
    assert (first['mesh'], second['mesh']) == (96, 128)
    for name in ('source_template_sha256', 'native_receipt_sha256', 'box', 'channels'):
        assert first[name] == second[name]
    np.testing.assert_allclose(first['output_k'], second['output_k'], rtol=1e-12, atol=0)
    output_k = np.array(first['output_k'])
    bins = []
    for a, b in zip(first['shells'], second['shells'], strict=True):
        for name in ('directions', 'radius_squared', 'mode_count_including_conjugates'):
            assert a[name] == b[name]
        dense = [np.array(result['mean_template']) for result in (a, b)]
        single = [np.array(result['single_direction_template']) for result in (a, b)]
        scale = [np.max(abs(row), axis=1) for row in dense]
        first_difference = abs(dense[0] - single[0])
        index = np.argmax(first_difference, axis=1)
        traces = []
        for channel, bin_index in enumerate(index):
            values = [[float(series[channel, bin_index] / denom[channel])
                       for series in (exhaustive, representative)]
                      for exhaustive, representative, denom in zip(dense, single, scale)]
            traces.append({'channel': first['channels'][channel], 'output_k': float(output_k[bin_index]),
                           'normalized_response_by_mesh': values,
                           'opposite_sign_on_both_meshes': all(x*y < 0 for x,y in values)})
        change = np.max(abs(dense[1] - dense[0]), axis=1) / scale[0]
        bins.append({'radius_squared': a['radius_squared'],
                     'highest_96_mismatch_bin_by_channel': traces,
                     'exhaustive_peak_relative_mesh_change_by_channel': change.tolist()})
    return {'mesh_order': [96, 128], 'response_order': ['exhaustive', 'single'],
            'per_radius': bins,
            'mixture_recovery_by_mesh': [record['diagnostic']['fits'][-1] for record in (first, second)]}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mesh96', type=Path)
    cli.add_argument('mesh128', type=Path)
    args = cli.parse_args()
    records = [json.loads(path.read_text()) for path in (args.mesh96, args.mesh128)]
    print(json.dumps(summarize(*records), indent=2, allow_nan=False))
