"""Verify pre-access commitment against current bytes. No signing or data execution."""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ARTIFACTS = ("estimator", "dependency_lock", "dev_manifest", "holdout_manifest")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def distinct(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate key: {key}")
        result[key] = value
    return result


def obj(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys), f"expected fields: {sorted(keys)}")


def strings(values):
    require(all(isinstance(v, str) and v.strip() for v in values), "expected nonempty text")


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def interval(bounds):
    require(isinstance(bounds, list) and len(bounds) == 2 and all(map(number, bounds))
            and bounds[0] < bounds[1], "invalid bounds")


def hashfile(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_protocol(p):
    obj(p, ("version", "run", "artifacts", "selection", "grid", "priors", "decision"))
    require(p["version"] == "preaccess/v1", "unsupported protocol")
    strings([p["run"]])
    obj(p["artifacts"], ARTIFACTS)
    require(all(isinstance(v, str) and re.fullmatch("[0-9a-f]{64}", v)
                for v in p["artifacts"].values()), "invalid SHA-256")
    require(p["artifacts"]["dev_manifest"] != p["artifacts"]["holdout_manifest"],
            "development and holdout commitments coincide")
    selection = p["selection"]
    obj(selection, ("tracer", "release", "redshift", "endpoints", "angular_cut", "weights"))
    interval(selection["redshift"])
    require(selection["endpoints"] in ("()", "(]", "[)", "[]"), "invalid redshift endpoints")
    strings([selection[k] for k in ("tracer", "release", "angular_cut")])
    obj(selection["weights"], ("data", "randoms"))
    strings(selection["weights"].values())
    grid = p["grid"]
    obj(grid, ("k_edges", "units", "multipoles", "mask_rule"))
    edges = grid["k_edges"]
    require(isinstance(edges, list) and len(edges) >= 2 and all(map(number, edges))
            and edges[0] >= 0 and all(a < b for a, b in zip(edges, edges[1:])), "invalid k edges")
    require(grid["units"] in ("h/Mpc", "1/Mpc"), "invalid k units")
    strings([grid["mask_rule"]])
    ells = grid["multipoles"]
    require(isinstance(ells, list) and ells and all(type(v) is int and v >= 0 for v in ells)
            and len(ells) == len(set(ells)), "invalid multipoles")
    priors = p["priors"]
    require(isinstance(priors, list) and priors, "missing prior parameterization")
    for prior in priors:
        obj(prior, ("parameter", "parameterization", "distribution", "parameters"))
        strings([prior[k] for k in ("parameter", "parameterization", "distribution")])
        require(isinstance(prior["parameters"], dict) and prior["parameters"]
                and all(map(number, prior["parameters"].values())), "missing numeric prior parameters")
    require(len({v["parameter"] for v in priors}) == len(priors), "duplicate prior parameter")
    decision = p["decision"]
    obj(decision, ("statistic", "comparison", "threshold", "mc_count", "mc_rule"))
    strings([decision["statistic"], decision["mc_rule"]])
    require(decision["comparison"] in ("<", "<=", ">", ">=") and number(decision["threshold"])
            and type(decision["mc_count"]) is int and decision["mc_count"] > 0, "invalid decision rule")


def verify(args):
    # Authenticate exactly the bytes we parse. Trust anchors come from the caller.
    receipt = args.receipt.read_bytes()
    proc = subprocess.run(["openssl", "dgst", "-sha256", "-verify", str(args.witness_key),
                           "-signature", str(args.signature)], input=receipt, capture_output=True)
    require(proc.returncode == 0, "witness signature did not verify")
    attestation = json.loads(receipt, object_pairs_hook=distinct)
    obj(attestation, ("version", "run", "protocol_sha256", "custody_statement"))
    require(attestation["version"] == "custody-receipt/v1" and attestation["run"] == args.run
            and attestation["custody_statement"] == "protocol recorded before first holdout release",
            "wrong attestation scope")
    raw = args.protocol.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == attestation["protocol_sha256"],
            "protocol bytes differ from witnessed commitment")
    p = json.loads(raw, object_pairs_hook=distinct)
    check_protocol(p)
    require(p["run"] == args.run, "wrong protocol run")
    for role in ARTIFACTS:
        require(hashfile(getattr(args, role)) == p["artifacts"][role], f"{role} bytes differ")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    for role in (*ARTIFACTS, "protocol", "receipt", "signature", "witness_key"):
        parser.add_argument("--" + role.replace("_", "-"), type=Path, required=True)
    try:
        verify(parser.parse_args())
    except (ValueError, OSError, OverflowError) as error:
        sys.exit(f"Pre-access gate rejected: {error}")
    print("Current input bytes match the externally attested protocol.")
