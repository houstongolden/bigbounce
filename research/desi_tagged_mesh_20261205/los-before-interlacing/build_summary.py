"""Build the public exhibit summary from the immutable numerical outputs."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
names = ('corrected-results.json','phase-results.json','dense-results.json','stochastic-replay.json',
         'released-pair-wrap-results.json')
sha = {name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in names}
pair, phases, dense, statistical, wrap = [json.loads((root/name).read_text()) for name in names]

assert pair['draws']==phases['draws']==647 and pair['eligible_pairs']==129007
assert phases['baseline_sha256']==sha[names[0]]
assert statistical['dense_archive_sha256']==sha[names[2]]
assert pair['native_receipt_sha256']==dense['native_receipt_sha256']
assert all(row['within_fixed_tolerance'] for row in phases['phases'].values())
assert all(row['gates_passed'] for row in statistical['cases'])
controls=pair['controls']
assert max(value for row in controls.values() for value in row.values())<1e-9
assert all(abs(x)<.01 for x in pair['approximate_95_percent_interval'])
wave_quadrupole=max(row[1] for region in dense['regions'].values()
                    for wave in region['waves'] for row in wave['peak_relative_difference'])
marginal=[value for case in statistical['cases'] for value in case['marginal_95_percent_coverage']]
out = {
    'scope':'Public DESI development mock 1, SGC low-latitude random support',
    'draws':pair['draws'],
    'registered_shell_h_per_Mpc':[.018,.020],
    'grid_change_percentage_points':pair['grid_change_percentage_points'],
    'pointwise_95_percent_interval':pair['approximate_95_percent_interval'],
    'tolerance_percentage_points':.01,
    'fixed_alternate_origins':phases['phases'],
    'released_pair_whole_cell_control_raw_max':wrap['2']['untrimmed_raw_quadrupole_linf'],
    'same_control_with_only_wrapped_cells_zeroed':wrap['2']['raw_quadrupole_linf_with_first_field_wrap_strips_zeroed'],
    'wave_probe_max_relative_quadrupole_discrepancy':wave_quadrupole,
    'synthetic_draws_per_case':statistical['batches_per_scenario']*statistical['draws_per_batch'],
    'empirical_marginal_coverage_range':[min(marginal),max(marginal)],
    'sha256':sha,
}
(root/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
