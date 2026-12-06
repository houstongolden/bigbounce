"""Independently reduce archived shell shifts and audit the fitted marginals."""
import argparse
import json
import math
from pathlib import Path
from statistics import fmean, stdev

ARMS = ("mock", "dr1_fkp")
FACTORS = ("factorized", "conditioned")
PARTS = ("both", "qso_only", "lrg_only", "interaction")


def check_fit(model):
    prior = model["prior_joint"]
    expected_rows = [g["weighted_fraction"] for g in model["groups"] if g["weighted_fraction"] > 0]
    assert len(prior) == len(expected_rows)
    checks = {}
    for arm in ARMS:
        fitted = model["fits"][arm]
        table, targets = fitted["joint"], fitted["target"]
        assert len(table) == len(prior) and len(targets) == 60
        assert all(x > 0 for row in table for x in row)
        delta = [[math.log(value / base) for value, base in zip(row, p, strict=True)]
                 for row, p in zip(table, prior, strict=True)]
        row_error = max(abs(math.fsum(row) - mass) for row, mass in zip(table, expected_rows, strict=True))
        column_error = max(abs(math.fsum(column) - mass) for column, mass in zip(zip(*table), targets, strict=True))
        odds_error = max(abs(x - row[0] - delta[0][j] + delta[0][0])
                         for row in delta for j, x in enumerate(row))
        assert max(row_error, column_error) < 5e-13 and odds_error < 1e-10
        checks[arm] = {"row_error": row_error, "column_error": column_error, "log_cross_ratio_error": odds_error}
    return {"nonzero_groups": len(prior), "groups": len(model["groups"]), "checks": checks}


def interaction(draw, part, index, peak):
    by_factor = {}
    for factor in FACTORS:
        values = [draw[factor][arm][part][index] for arm in ARMS]
        by_factor[factor] = 100 * (values[1] - values[0]) / peak
    by_factor["difference"] = by_factor["conditioned"] - by_factor["factorized"]
    return by_factor


def reduce(data, seed=2026120615, fingerprint_key='uniform_sha256'):
    assert set(data["regions"]) == {"NGC_low", "NGC_high", "SGC_low", "SGC_high"}
    assert data["tracers"] == ["QSO", "LRG"] and data["shrinkage"] == 250
    assert data["seed"] == seed and len(data["edges"]) == 61
    regions = {}
    for name, result in data["regions"].items():
        draws, shells, peak = result["draws"], result["k"], result["baseline_peak"]
        assert len(draws) == 8 and len(shells) == 9 and peak > 0
        fingerprints = [fingerprint for draw in draws for fingerprint in draw[fingerprint_key]]
        assert len(set(fingerprints)) == 16 and all(len(value) == 64 for value in fingerprints)
        for draw in draws:
            for factor in FACTORS:
                for arm in ARMS:
                    spectrum = draw[factor][arm]
                    for cell in zip(*(spectrum[key] for key in PARTS), strict=True):
                        assert abs(cell[0] - math.fsum(cell[1:])) / peak < 1e-10
        spectra = []
        for index, wave in enumerate(shells):
            measured = [interaction(draw, "both", index, peak) for draw in draws]
            row = {key: fmean(draw[key] for draw in measured) for key in measured[0]}
            row["sem"] = stdev(draw["difference"] for draw in measured) / math.sqrt(len(measured))
            row["k"] = wave
            for part in PARTS[1:]:
                row[part] = fmean(interaction(draw, part, index, peak)["difference"] for draw in draws)
            assert abs(row["difference"] - math.fsum(row[key] for key in PARTS[1:])) < 1e-7
            spectra.append(row)
        peak_row = max(spectra, key=lambda row: abs(row["difference"]))
        regions[name] = {"shells": spectra, "peak": peak_row, "rms": {
            key: math.sqrt(fmean(row[key] ** 2 for row in spectra))
            for key in (*FACTORS, "difference")}}
    fits = {cap: [check_fit(model) for model in models] for cap, models in data["model"].items()}
    observed = {}
    for cap, models in data["model"].items():
        observed[cap] = []
        for tracer, model in enumerate(models):
            row_weights = model["group_weight"]
            cap_prob = {}
            for factor in FACTORS:
                cap_prob[factor] = {}
                for arm in ARMS:
                    masses = model["fits"][arm]["target"]
                    measurements = [data["regions"][f"{cap}_{side}"]["draws"]
                                    for side in ("low", "high")]
                    deviations = []
                    for paired in zip(*measurements, strict=True):
                        side_mass = [draw[factor][arm]["weighted_redshift_mass"][tracer] for draw in paired]
                        pooled = [sum(m * w for m, w in zip(pair, row_weights, strict=True)) / sum(row_weights)
                                  for pair in zip(*side_mass)]
                        assert abs(math.fsum(pooled) - 1) < 1e-10
                        deviations.append(math.fsum(abs(a-b) for a, b in zip(pooled, masses, strict=True))/2)
                    cap_prob[factor][arm] = {"average_tv": fmean(deviations), "max_tv": max(deviations)}
            observed[cap].append(cap_prob)
    return {"regions": regions, "fits": fits, "cap_draw_deviations": observed}


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("measurements", type=Path)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--verification", type=Path)
    args = parser.parse_args()
    reduced = reduce(json.loads(args.measurements.read_text()))
    if args.verification:
        if reduced != json.loads(args.summary.read_text()):
            raise SystemExit("The changed summary disagrees with the archived reduction.")
        write_json(args.verification, {"regions": 4, "paired_shells": 288, "marginal_fits": 8,
                                     "scope": "Re-reduces shell arms and independently checks IPF marginals and odds ratios"})
    else:
        write_json(args.summary, reduced)
