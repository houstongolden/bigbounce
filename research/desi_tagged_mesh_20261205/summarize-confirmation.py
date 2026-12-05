"""Report the primary bin fixed before the independent SGC-low run."""
import json
from pathlib import Path
from scipy.stats import t

root=Path(__file__).resolve().parent
pilot=json.loads((root/"signed-variance.json").read_text())
confirm=json.loads((root/"sgc-confirmation.json").read_text())
assert confirm["seed"]==2026120505 and confirm["sample_per_region"]==128
assert list(confirm["regions"])==["SGC_low_96"]
sl=confirm["regions"]["SGC_low_96"]["mesh_ordering_difference"]
mean=100*sl["mean_relative_to_native_peak"][1][-1]
se=100*sl["mc_se_relative_to_native_peak"][1][-1]
half=t.ppf(.975,127)*se
print(json.dumps(dict(seed=confirm["seed"],n=confirm["sample_per_region"],
                      selected_primary_k_bounds=[.018,.020],
                      contrast_percent_native_peak=mean,mc_se_percentage_points=se,
                      approximate_mc_95_percent_interval=[mean-half,mean+half],
                      under_target_mc_se=bool(se<.01),
                      signed_pilot_worst_quadrupole_mc_se_percentage_points=
                          100*pilot["order_difference"]["worst_quadrupole_one_se_relative_to_peak"]),
                 indent=2,allow_nan=False))
