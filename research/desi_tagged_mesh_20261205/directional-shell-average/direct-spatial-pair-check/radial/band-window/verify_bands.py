"""Independent batch reduction for the finite-band DESI window."""
import argparse
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import covariance, mean, stdev

from scipy.stats import t


def verify(path):
    document = json.loads(path.read_text())
    batches = [[value for band in batch for channel in band for value in channel]
               for batch in document['shared_batch_estimates']]
    columns = list(zip(*batches, strict=True))
    n = len(batches)
    assert len(columns) == 324 and n == 32
    errors = [stdev(column)/sqrt(n) for column in columns]
    means = list(map(mean, columns))
    critical = t.ppf(1-.05/(2*216), n-1)
    critical_primary = t.ppf(1-.05/(2*4), n-1)
    assert abs(critical-document['full_family_multiplier']) < 1e-12
    assert abs(critical_primary-document['primary']['multiplier']) < 1e-12
    intervals = document['joint_95_percent_quadrupole_intervals']
    primary = document['primary']
    full_signs, primary_signs = [], []
    for band_index in range(12):
        signs = []
        for channel_index in range(3):
            signs_channel = []
            for output_index in range(9):
                i = (band_index*3+channel_index)*9+output_index
                cell = (band_index,channel_index,output_index)
                value, error = means[i], errors[i]
                assert abs(document['estimates'][cell[0]][cell[1]][cell[2]]-value) < 1e-13
                assert abs(document['standard_errors'][cell[0]][cell[1]][cell[2]]-error) < 1e-13
                if channel_index == 0:
                    continue
                low, high = value-critical*error, value+critical*error
                stored = intervals[band_index][channel_index-1][output_index]
                assert max(abs(low-stored[0]),abs(high-stored[1])) < 1e-13
                signs_channel.append(1 if low > 0 else -1 if high < 0 else 0)
                if band_index in primary['band_indices'] and output_index == primary['bin_index']:
                    earlier = primary['band_indices'].index(band_index)
                    lo, hi = value-critical_primary*error, value+critical_primary*error
                    endpoints = primary['joint_95_percent_intervals'][earlier][channel_index-1]
                    assert max(abs(lo-endpoints[0]),abs(hi-endpoints[1])) < 1e-13
                    primary_signs.append(1 if lo > 0 else -1 if hi < 0 else 0)
            if channel_index > 0:
                signs.append(signs_channel)
        full_signs.append(signs)
    max_covariance_delta = max(
        abs(covariance(left, right)/n-stored)
        for left, row in zip(columns, document['estimate_covariance'], strict=True)
        for right, stored in zip(columns, row, strict=True))
    assert max_covariance_delta < 1e-13
    by_band = [sum(sign != 0 for channel in band for sign in channel) for band in full_signs]
    return {'result_sha256':sha256(path.read_bytes()).hexdigest(),
            'primary_signs_by_input_band':[primary_signs[:2],primary_signs[2:]],
            'resolved_main_window_quadrupole_cells':sum(by_band[:9]),
            'resolved_all_quadrupole_cells':sum(by_band),'resolved_per_band':by_band,
            'joint_signs':full_signs,'maximum_covariance_recompute_error':max_covariance_delta,
            'covariance_matrix_dimensions':[len(columns),len(columns)],'covariance_rank_upper_bound':n-1}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('result',type=Path)
    print(json.dumps(verify(parser.parse_args().result),indent=2,allow_nan=False))
