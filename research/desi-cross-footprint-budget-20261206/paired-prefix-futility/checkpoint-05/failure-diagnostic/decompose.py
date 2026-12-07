"""Compare the terminal prefix estimates with a common full-bank estimate."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

def terms(cells):
    n, m = cells.shape[:2]
    rows = cells.mean(axis=1)
    cols = cells.mean(axis=0)
    residual = cells - rows[:, None] - cols[None, :] + cells.mean(axis=(0, 1))
    interaction = np.square(residual).sum(axis=(0, 1)) / ((n - 1) * (m - 1))
    return np.stack((rows.var(axis=0, ddof=1) - interaction / m,
                     cols.var(axis=0, ddof=1) - interaction / n,
                     interaction))

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("bank", type=Path)
parser.add_argument("gates", type=Path)
args = parser.parse_args()
payload = args.bank.read_bytes()
raw = json.loads(payload)
gates = json.loads(args.gates.read_text())
digest = hashlib.sha256(payload).hexdigest()
assert gates["raw_sha256"] == digest and (gates["trial"], gates["footprint"]) == (7, "SGC")
cells = np.array(raw["counts_minus_fkp_points"])
assert cells.shape == (48, 32, 9) and np.isfinite(cells).all()
common = terms(cells)
baseline_coef = np.array([1 / 32, 1 / 32, 1 / 1024])
challenger_coef = np.array([1 / 48, 1 / 24, 1 / 1152])
signed = (challenger_coef - baseline_coef)[:, None] * common
balanced_terms = terms(cells[:32, :32])
challenger_terms = terms(cells[:48, :24])
balanced = baseline_coef @ balanced_terms
challenger = challenger_coef @ challenger_terms
allocation_shift = (challenger_coef - baseline_coef)[:, None] * (balanced_terms + challenger_terms) / 2
moment_shift = (challenger_coef + baseline_coef)[:, None] * (challenger_terms - balanced_terms) / 2
np.testing.assert_allclose((allocation_shift + moment_shift).sum(axis=0), challenger - balanced)
np.testing.assert_allclose(np.sqrt(challenger / balanced), gates["all_se_ratios"], rtol=2e-12)
np.testing.assert_allclose(signed.sum(axis=0), (-common[0] + common[1] - common[2] / 96) / 96)
result = {"bank_sha256": digest, "components": ["QSO", "LRG", "interaction"],
          "shells": [{"shell": idx + 1, "k_h_mpc": k,
                      "observed_nested_ratio": gates["all_se_ratios"][idx],
                      "common_bank_ratio": np.sqrt((challenger_coef @ common[:, idx]) / (baseline_coef @ common[:, idx])),
                      "common_bank_signed_variances": common[:, idx].tolist(),
                      "relative_observed_variance_change": challenger[idx] / balanced[idx] - 1,
                      "relative_allocation_shift": (allocation_shift[:, idx] / balanced[idx]).tolist(),
                      "relative_prefix_moment_shift": (moment_shift[:, idx] / balanced[idx]).tolist(),
                      "common_bank_relative_variance_changes": (signed[:, idx] / (baseline_coef @ common[:, idx])).tolist()}
                     for idx, k in enumerate(raw["k_h_mpc"])]}
print(json.dumps(result, indent=2, allow_nan=False))
