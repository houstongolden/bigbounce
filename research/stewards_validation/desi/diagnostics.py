"""Audit archived development spectra. Argument is the desi_png_reproduction directory."""
import argparse
import ast
import json
import math
from pathlib import Path
import re


def audit(root):
    outputs = root / "outputs"
    def load(name):
        return json.loads((outputs / name).read_text())

    estimator = ast.parse((root / "pk_estimator_qso_gallat_v5.py").read_text())
    zcut = next(ast.literal_eval(stmt.value) for stmt in estimator.body
                if isinstance(stmt, ast.Assign)
                and ast.unparse(stmt.targets[0]) == '(ZMIN, ZMAX)')
    official_io = (root / "official_window_io.py").read_text()
    products = sorted(set(re.findall(r'z(\d+\.\d+-\d+\.\d+)\.h5', official_io)))
    fit = load("systematics_table_v5.json")["GALLAT"]
    subsets = {}
    for half in ("high", "low"):
        caps = [load(f"pk_split_{cap}_GALLAT_{half}.json") for cap in ("NGC", "SGC")]
        north, south = caps
        common = [i for i, k in enumerate(north["k"]) if 0.003 <= k <= 0.08
                  and all(math.isfinite(cap[ell][i]) for cap in caps for ell in ("p0", "p2", "p4"))]
        subv = fit[half]
        assert sum(cap["n_data"] for cap in caps) == subv["n_data"]
        subsets[half] = {
            "paired_fine_bins": len(common),
            "max_paired_k_on_north_grid": max(north["k"][i] for i in common),
            "max_abs_cap_k_offset": max(abs(north["k"][i] - south["k"][i]) for i in common),
            "fit_vector_length": subv["n_dof"], "nominal_dof_after_two_parameters": subv["n_dof"] - 2,
            "north_raw_count_weight": north["n_data"] / subv["n_data"],
            "unweighted_data_random_ratios_NGC_SGC": [cap["n_data"] / cap["n_ran"] for cap in caps],
            "has_weighted_totals": all("sum_data_weights" in cap and "sum_random_weights" in cap for cap in caps),
        }
    delta = fit["high"]["f_nl"] - fit["low"]["f_nl"]
    a, b = (fit[h]["sigma_fnl"] for h in ("high", "low"))
    sensitivity = {str(r): delta / math.sqrt(a*a + b*b - 2*r*a*b) for r in (-0.5, 0, 0.5)}
    assert math.isclose(sensitivity["0"], fit["delta_over_sigma"])
    return {"estimator_redshift_cut": zcut, "official_product_filename_redshift_ranges": products,
            "subsets": subsets, "delta_fnl": delta,
            "illustrative_signed_delta_over_sigma_by_assumed_correlation": sensitivity}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    print(json.dumps(audit(parser.parse_args().archive), indent=2, allow_nan=False))
