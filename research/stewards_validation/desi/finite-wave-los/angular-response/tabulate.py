"""Produce a long-form table from the archived angular receipt."""
import csv
import json
from pathlib import Path

here = Path(__file__).resolve().parent
result = json.loads((here/'results.json').read_text())
edges = json.loads((here.parents[1]/'fit-dev/fft-full.json').read_text())['edges']
rows = []
for name, measure in result['rules'].items():
    for ell, pole in enumerate(result['pole_order']):
        for shell in range(9):
            rows.append(dict(rule=name, pole=pole, shell=shell+1, k_lo_h_Mpc=edges[shell],
                k_hi_h_Mpc=edges[shell+1], nmodes=result['mode_counts'][shell],
                exact=measure['exact'][ell][shell], comparator=measure['rank'][ell][shell],
                comparator_minus_exact=measure['difference'][ell][shell],
                directional_rms=measure['orientation_rms'][ell][shell],
                rule_spread_abs=result['sensitivity_abs'][ell][shell],
                passes_preregistered_gate=result['resolved_10pct'][ell][shell],
                refined_spread_abs=result['refined_sensitivity_abs'][ell][shell],
                passes_refined_gate=result['refined_resolved_10pct'][ell][shell]))
with (here/'response.csv').open('w', newline='') as f:
    writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
