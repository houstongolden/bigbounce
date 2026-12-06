"""Verify eight-spectrum closure and re-reduce all tracer contributions."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import fmean, stdev

REGIONS = ("NGC_low", "NGC_high", "SGC_low", "SGC_high")
CODES = ("00", "10", "01", "11")
TERMS = ("qso", "lrg", "joint", "total")
TARGETS = ("mock", "dr1_fkp")
PRIMARY_K = .007090285099937927


def collect(values):
    assert len(values) == 8 and all(math.isfinite(value) for value in values)
    return {"mean": fmean(values), "sem": stdev(values) / math.sqrt(len(values))}


def compute(draw, index, scale):
    partials = []
    for target in TARGETS:
        cell = draw["cells"][target]
        p00, p10, p01, p11 = [cell[code][index] for code in CODES]
        joint = math.fsum((p11, -p10, -p01, p00))
        assert abs(joint - draw["fourier_joint"][target][index]) / scale < 1e-10
        partials.append((p10-p00, p01-p00, joint, p11-p00))
    components = [(observed - mock)*100 / scale for mock, observed in zip(*partials, strict=True)]
    assert abs(math.fsum(components[:3]) - components[3]) < 1e-7
    return components


def reduce(result, prior):
    assert tuple(result["regions"]) == REGIONS
    assert result["seed"] == 2026120617
    assert result["tracers"] == ["QSO", "LRG"]
    fingerprint_set = set()
    final = {}
    for name, value in result["regions"].items():
        rows = []
        scale = value["baseline_peak"]
        assert scale > 0 and len(value["draws"]) == 8 and len(value["k"]) == 9
        for draw in value["draws"]:
            for target in TARGETS:
                assert tuple(draw["cells"][target]) == CODES
                assert all(len(cells) == 9 for cells in draw["cells"][target].values())
            for fingerprint in draw["quantile_sha256"]:
                assert len(fingerprint) == 64 and fingerprint not in fingerprint_set
                fingerprint_set.add(fingerprint)
        for index, wave in enumerate(value["k"]):
            old = prior["regions"][name]["shells"][index]
            assert abs(wave - old["k"]) < 1e-12
            grouped = list(zip(*(compute(draw, index, scale) for draw in value["draws"]), strict=True))
            row = {key: collect(terms) for key, terms in zip(TERMS, grouped, strict=True)}
            assert abs(row["total"]["mean"] - old["difference"]) < 1e-7
            assert abs(row["total"]["sem"] - old["sem"]) < 1e-7
            qso_against_factorized_lrg = row["qso"]["mean"] - old["qso_only"]
            lrg_against_factorized_qso = row["lrg"]["mean"] - old["lrg_only"]
            replay = math.fsum((qso_against_factorized_lrg, lrg_against_factorized_qso, row["joint"]["mean"]))
            assert abs(replay - old["interaction"]) < 1e-7
            rows.append({"k": wave, **row, "native_offset_reconciliation": {
                "archived_bilinear": old["interaction"],
                "qso_toggle_against_factorized_lrg_offset": qso_against_factorized_lrg,
                "lrg_toggle_against_factorized_qso_offset": lrg_against_factorized_qso,
                "mixed_toggle": row["joint"]["mean"],
            }})
        final[name] = {"shells": rows, "peak": max(rows,key=lambda row:abs(row["total"]["mean"]))}
    assert len(fingerprint_set) == 64
    primary = next(row for row in final["SGC_low"]["shells"] if abs(row["k"] - PRIMARY_K) < 1e-12)
    total = primary["total"]["mean"]
    lrg_share = primary["lrg"]["mean"]/total
    lrg_after_qso_share = (primary["lrg"]["mean"]+primary["joint"]["mean"])/total
    return {"regions": final, "primary": {"region":"SGC_low", **primary, "lrg_share":lrg_share,
                                        "lrg_after_qso_share":lrg_after_qso_share,
                                        "lrg_alone_passes":lrg_share >= .75}}


def write(path, report):
    path.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("result","prior","summary"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--verification",type=Path)
    args = parser.parse_args()
    prior = args.prior.read_bytes()
    report = reduce(json.loads(args.result.read_text()), json.loads(prior))
    report["prior_summary_sha256"] = hashlib.sha256(prior).hexdigest()
    if args.verification:
        if report != json.loads(args.summary.read_text()):
            raise SystemExit("The summary disagrees with the tracer attribution replay.")
        write(args.verification,{"regions":4,"paired_shells":288,"direct_fourier_shells":576,
                                 "scope":"Recompute eight-cell contrasts and check Fourier closure and archived baseline"})
    else:
        write(args.summary,report)
