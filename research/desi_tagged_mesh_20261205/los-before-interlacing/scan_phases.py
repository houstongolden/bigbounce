"""Prespecified paired alternate-origin stress check of the candidate."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.stats import t

from compare_origin import PHASES
from test_weighted_interlace import FourierStencil, NATIVE_SHA256
from test_weighted_interlace import bind_inputs, bind_lrg, read_selection, sample_data


def main(catalogue, baseline_path, output):
    original = baseline_path.read_bytes()
    baseline = json.loads(original)
    assert baseline['native_receipt_sha256'] == NATIVE_SHA256
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == NATIVE_SHA256
    reference = json.loads(raw)
    identity = reference['intake']['SGC']['low']
    spectrum = reference['regions']['SGC_low_96']['spectra']
    _, qso = bind_inputs(catalogue)
    _, lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    q = read_selection(qso['SGC']['random'])['low']
    l = read_selection(lrg['SGC']['random'])['low']
    n = baseline['draws']
    rng = np.random.default_rng(np.random.SeedSequence(baseline['seed']).spawn(1)[0])
    directions, ra, rb, weight, count, unique = sample_data(q,l,rng,identity,n)
    assert count == baseline['eligible_pairs'] and unique == baseline['unique_pairs']
    first,second = directions*ra[:,None],directions*rb[:,None]
    peak = np.max(np.abs([row['raw_real'][1] for row in spectrum.values()]))
    scale = 100*weight/peak
    reference_rows = baseline['percentage_point_pair_order_contrasts']
    reference_change = np.array(reference_rows['128'])-reference_rows['96']

    def stats(values):
        mean = float(values.mean())
        se = float(values.std(ddof=1)/np.sqrt(n))
        width = float(t.ppf(1-.05/(2*(len(PHASES)-1)),n-1))*se
        return {'mean':mean,'mc_se':se,'bonferroni_95_interval':[mean-width,mean+width]}

    phases = {}
    grids = {size:FourierStencil(size) for size in (96,128)}
    for name, origin in PHASES[1:]:
        rows = {}
        for size, evaluator in grids.items():
            values = []
            for a,b in zip(first,second,strict=True):
                _,left,right = evaluator.powers(a,b,origin)
                values.append(scale*(left[-1]-right[-1]))
            rows[size] = np.array(values)
        changed = rows[128]-rows[96]
        delta = changed-reference_change
        if name == 'half_cell_diagonal':
            assert np.max(abs(delta)) < 1e-10
        phases[name] = {
            'grid_change_percentage_points':stats(changed),
            'shift_from_original_percentage_points':stats(delta),
            'max_absolute_pair_shift_percentage_points':float(np.max(abs(delta))),
        }
        phases[name]['within_fixed_tolerance'] = all(
            abs(bound)<=.01 for bound in phases[name]['grid_change_percentage_points']['bonferroni_95_interval'])
        print(name,phases[name],flush=True)
    result = {
        'scope':'fixed released mock-1 candidate phase test',
        'draws':n,
        'baseline_sha256':hashlib.sha256(original).hexdigest(),
        'familywise_confidence':.95,
        'grid_change_tolerance_percentage_points':.01,
        'phases':phases,
    }
    with output.open('x') as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
