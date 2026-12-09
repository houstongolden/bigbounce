"""Certify DESI source request metadata before opening any catalogue."""
import argparse
import hmac
import json
import os
from pathlib import Path
import re

from intake import CAPS, MOCKS, SCHEMA, digest, distinct_json_members, encode, identities, read_pinned, require


def certify(roster, reserve, pins, key):
    family = roster["family"]
    require(isinstance(family, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,63}", family),
            "Invalid realization family")
    require(reserve["family"] == family, "Reserve family does not match candidate family")
    rows = roster["candidates"]
    require(isinstance(rows, list) and len(rows) == MOCKS, "Expected eight candidates")
    chosen = identities([row["realization"] for row in rows], "candidate")
    excluded = identities(reserve["realizations"], "reserve")
    require(not chosen.intersection(excluded), "Candidate overlaps sealed reserve")
    require(len(key) == 32, "Expected 32-byte custody key")
    request_pins = []
    for row in rows:
        cap_pins = row["request_sha256"]
        require(set(cap_pins) == set(CAPS) and all(map(digest, cap_pins.values())),
                "Missing or malformed cap request pin")
        request_pins.extend(cap_pins.values())
    require(len(set(request_pins)) == len(request_pins), "Repeated cap request pin")
    private = {
        "schema": SCHEMA, "family": family, "candidates": rows,
        "roster_sha256": pins["roster"], "reserve_sha256": pins["reserve"],
    }
    return {
        "private": private,
        "commitment": hmac.digest(key, encode([SCHEMA, "pre-baseline-eligibility", private]), "sha256").hex(),
    }


def load_permit(path, key):
    permit = json.loads(path.read_bytes(), object_pairs_hook=distinct_json_members)
    private = permit["private"]
    require(len(key) == 32 and private["schema"] == SCHEMA, "Invalid eligibility scope or key")
    expected = hmac.digest(key, encode([SCHEMA, "pre-baseline-eligibility", private]), "sha256").hex()
    require(hmac.compare_digest(permit["commitment"], expected), "Eligibility commitment mismatch")
    return permit


def permit_request(permit, request, pin):
    roster = permit["private"]
    require(request["family"] == roster["family"], "Request realization family is outside eligibility")
    selected = next((row for row in roster["candidates"] if row["realization"] == request["realization"]), None)
    require(selected is not None and selected["request_sha256"].get(request["cap"]) == pin,
            "Cap request is outside the approved roster")


def check_inventory(inventory, permit, reserve_pin, requests, manifests):
    roster = permit["private"]
    require(inventory["family"] == roster["family"] and reserve_pin == roster["reserve_sha256"],
            "Inventory family or reserve pin changed after eligibility")
    approved = {r["realization"]: r["request_sha256"] for r in roster["candidates"]}
    rows = inventory["development"]
    require(identities([r["realization"] for r in rows], "inventory") == set(approved),
            "Final inventory differs from the eligible roster")
    for row in rows:
        realization = row["realization"]
        for cap in CAPS:
            request_pin = approved[realization][cap]
            prefix = f"{realization}-{cap}"
            request = read_pinned(requests / f"{prefix}-request.json", request_pin)
            require(request["schema"] == SCHEMA and request["family"] == inventory["family"]
                    and request["realization"] == realization and request["cap"] == cap,
                    "Approved request has a conflicting identity")
            cap_metadata = row["caps"][cap]
            manifest = read_pinned(manifests / f"{prefix}-cap.json", cap_metadata["input_manifest_sha256"])
            baseline = manifest.pop("baseline")
            require(manifest == request and baseline["baseline_input_request_sha256"] == request_pin
                    and manifest["files"]["LRG_tracer"]["sha256"] == cap_metadata["catalog_sha256"],
                    "Final manifest differs from eligible inputs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("roster", "reserve", "custody-key", "private-out"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("roster", "reserve"):
        parser.add_argument(f"--{name}-sha256", required=True)
    args = parser.parse_args()
    try:
        permit = certify(read_pinned(args.roster, args.roster_sha256),
                         read_pinned(args.reserve, args.reserve_sha256),
                         {"roster": args.roster_sha256, "reserve": args.reserve_sha256},
                         args.custody_key.read_bytes())
        payload = encode(permit) + b"\n"
        fd = os.open(args.private_out, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as output:
            output.write(payload)
        print(json.dumps({"schema": SCHEMA, "scope": "Eligible request metadata only", "approved_requests": MOCKS * len(CAPS),
                          "commitment": permit["commitment"]}, indent=2))
    except ValueError as err:
        parser.exit(2, f"Eligibility rejected: {err}\n")
    except (KeyError, TypeError, OSError):
        parser.exit(2, "Eligibility rejected: malformed or inaccessible private metadata\n")


if __name__ == "__main__":
    main()
