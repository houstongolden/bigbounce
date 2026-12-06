"""Validate aligned DESI inputs before evaluating the fixed-covariance forecast."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlparse

import numpy as np

ARTIFACTS = ("data", "window", "theory", "covariance")
CHANNELS = {"LRG:P0", "QSO:P0", "QSO:P2", "LRGxQSO:P0"}
CASE = "LRG+QSO+LRGxQSO"
NUISANCE_ROSTER = {
    "bias:LRG", "bias:QSO", "dispersion:LRG", "dispersion:QSO",
    "shot-noise:LRG", "shot-noise:QSO", "shot-noise:LRGxQSO",
}
PAPER = "2604.05213v1"
SCHEMA = "hubify-desi-cross-likelihood/v1"
PROFILE_SHA = "948a4f91850c8531f1794ef29a4444618e22039bceaec4ea632a7bf68ea42002"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique_object(pairs):
    result = {}
    for key, val in pairs:
        require(key not in result, f"Duplicate JSON field: {key}")
        result[key] = val
    return result


def fail_constant(name):
    raise ValueError(f"Invalid JSON constant: {name}")


def read_pinned(path, expected):
    require(path.is_file() and not path.is_symlink(), f"Missing regular input: {path.name}")
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, f"SHA-256 mismatch: {path.name}")
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=fail_constant)


def bin_ids(records):
    require(isinstance(records,list) and bool(records), "Empty bin list")
    labels = []
    for entry in records:
        require(isinstance(entry,dict) and set(entry)=={"channel","lo","hi"}, "Invalid bin label")
        channel, lo, hi = entry["channel"], entry["lo"], entry["hi"]
        require(isinstance(channel,str) and bool(channel), "Invalid spectrum channel")
        require(type(lo) in {int,float} and type(hi) in {int,float}
                and 0 <= lo < hi and np.isfinite(hi), "Invalid bin edges")
        labels.append((channel,lo,hi))
    require(len(labels)==len(set(labels)), "Duplicate spectrum bins")
    edges = {}
    for channel,lo,hi in sorted(labels):
        require(lo >= edges.get(channel,0), "Overlapping bins in one spectrum")
        edges[channel] = hi
    return labels


def array(values, shape, name):
    result = np.asarray(values)
    require(result.shape == shape and result.dtype.kind in "iuf"
            and np.all(np.isfinite(result)), f"Invalid array shape or values: {name}")
    return result.astype(float)


def sample_precision_scale(mock_count, bins, parameters):
    require(type(mock_count) is int and type(parameters) is int
            and mock_count > bins+4 and 0 < parameters <= bins,
            "Mock count and parameter count cannot support the covariance correction")
    a = 2/((mock_count-bins-1)*(mock_count-bins-4))
    b = (mock_count-bins-2)/((mock_count-bins-1)*(mock_count-bins-4))
    hartlap = (mock_count-bins-2)/(mock_count-1)
    percival = (1+b*(bins-parameters))/(1+a+b*(parameters+1))
    return hartlap, percival


def verify_release_basis(fit, nuisance_names, release_basis):
    require(bin_ids(release_basis["fitted_bins"])==fit, "Fitted bins differ from the release likelihood basis")
    require(len(fit)==110, "Published cross likelihood has 110 fitted measurements")
    require(set(nuisance_names)==NUISANCE_ROSTER and release_basis["nuisance_names"]==nuisance_names,
            "Exact release nuisance roster and ordered columns are required")
    counts=[sum(row[0] in group for row in fit) for group in (
        {"LRG:P0"},{"QSO:P0","QSO:P2"},{"LRGxQSO:P0"},
    )]
    require(counts==[26,58,26], "Incorrect measured bin counts per published spectrum group")


def verify(directory, approved_digest, synthetic=False):
    manifest = read_pinned(directory/"packet.json", approved_digest)
    require(manifest["schema"]==SCHEMA and manifest["paper"]==PAPER and manifest["case"]==CASE,
            "Package does not identify the requested cross-power likelihood")
    require(manifest["kind"] == ("synthetic" if synthetic else "public-cross-power-release"),
            "Synthetic and release packets use separate explicit modes")
    require(manifest["observable"]=="Fourier-space power-spectrum" and manifest["k_units"]=="h/Mpc"
            and manifest["power_units"]=="(Mpc/h)^3", "Incompatible observable or units")
    if not synthetic:
        source = urlparse(manifest["source"])
        require(source.scheme=="https" and bool(source.hostname), "Missing documented release source")
    files = manifest["sha256"]
    expected_files = set(ARTIFACTS) if synthetic else {*ARTIFACTS,"fit_basis"}
    require(set(files)==expected_files, "Incomplete packet file pinning, including independent release fit basis")
    data, window, theory, noise = [read_pinned(directory/(name+".json"),files[name]) for name in ARTIFACTS]

    fit = bin_ids(data["bins"])
    model = bin_ids(theory["bins"])
    require({row[0] for row in fit}==CHANNELS, "The joint auto- and cross-power basis is incomplete")
    require(bin_ids(window["output_bins"])==fit and bin_ids(noise["rows"])==fit and bin_ids(noise["columns"])==fit,
            "Window, data and both covariance axes must have the same ordered bins")
    require(bin_ids(window["input_bins"])==model, "Window columns and theory basis disagree")
    require(window["corrections"]==["RIC","AIC"], "Expected the final window including radial and angular corrections")
    number, inputs = len(fit),len(model)
    array(data["values"],(number,),"data")
    win = array(window["matrix"],(number,inputs),"window")
    baseline = array(theory["baseline"],(inputs,),"baseline")
    shifted = array(theory["shifted"],(inputs,),"shifted model")
    derivative = array(theory["signal"],(inputs,),"target derivative")
    nuisance_names = theory["nuisance_names"]
    require(isinstance(nuisance_names,list) and all(isinstance(x,str) and bool(x) for x in nuisance_names)
            and len(nuisance_names)==len(set(nuisance_names)), "Invalid nuisance order")
    if not synthetic:
        release_basis = read_pinned(directory/"fit_basis.json",files["fit_basis"])
        verify_release_basis(fit,nuisance_names,release_basis)
    nuisance = array(theory["nuisances"],(inputs,len(nuisance_names)),"nuisance derivatives")
    cov = array(noise["matrix"],(number,number),"covariance")
    qso = np.array([row[0].startswith("QSO:") for row in fit])
    lrg = np.array([row[0]=="LRG:P0" for row in fit])
    cross = np.array([row[0]=="LRGxQSO:P0" for row in fit])
    require(not np.any(cov[np.ix_(qso,~qso)]) and not np.any(cov[np.ix_(~qso,qso)]),
            "Target likelihood omits auto-QSO cross-covariance with other samples")
    require(np.any(cov[np.ix_(lrg,cross)]), "Missing LRG-auto to LRG×QSO covariance block")
    mode = noise["kind"]
    if mode == "unscaled-ezmock-sample":
        count = noise["mock_count"]
        if not synthetic:
            require(count == 1000, "Published likelihood uses 1000 EZmock realizations")
        hartlap, percival = sample_precision_scale(count,number,len(nuisance_names)+1)
        cov /= hartlap/percival
        factors = {"hartlap":hartlap,"percival":percival}
    elif mode=="already-effective":
        factors = None
    else:
        raise ValueError("Covariance must identify whether paper precision rescaling was applied")
    args = {
        "covariance":cov, "signal":win@derivative,
        "nuisances":win@nuisance, "displacement":win@(shifted-baseline),
    }
    return args, {"packet_sha256":approved_digest,"kind":manifest["kind"],
                  "data_bins":number,"theory_bins":inputs,"precision_corrections_applied":factors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--approved-sha256",required=True)
    parser.add_argument("--profile-calculator",required=True,type=Path)
    parser.add_argument("--synthetic",action="store_true")
    cli = parser.parse_args()
    args, receipt = verify(cli.directory,cli.approved_sha256,cli.synthetic)
    source = cli.profile_calculator.read_bytes()
    require(sha256(source).hexdigest()==PROFILE_SHA, "Profile calculator differs from the audited source")
    namespace = {"__name__":"audited_profile_bias"}
    exec(compile(source,str(cli.profile_calculator),"exec"),namespace)
    receipt["profile_calculator_sha256"] = PROFILE_SHA
    receipt["forecast"] = namespace["profile_bias"](**args)
    print(json.dumps(receipt,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
