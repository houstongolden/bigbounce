"""Exercise both DESI custody gates using fabricated metadata only."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from eligibility import certify, check_inventory, load_permit, permit_request
from intake import CAPS, SCHEMA, encode, read_pinned
from make_baseline import RELEASED_REPLAY_PINS
from test_intake import fixtures, sha


def write(path, value):
    raw = encode(value)
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def stage_fixture(folder, inventory, reserve, key):
    candidates = []
    for row in inventory["development"]:
        realization = row["realization"]
        candidate = {"realization": realization, "request_sha256": {}}
        for cap in CAPS:
            prefix = f"{realization}-{cap}"
            metadata = row["caps"][cap]
            request = {"schema": SCHEMA, "family": inventory["family"], "realization": realization, "cap": cap,
                       "files": {"LRG_tracer": {"sha256": metadata["catalog_sha256"]}}}
            request_pin = write(folder / f"{prefix}-request.json", request)
            candidate["request_sha256"][cap] = request_pin
            manifest = {**request, "baseline": {"baseline_input_request_sha256": request_pin}}
            metadata["input_manifest_sha256"] = write(folder / f"{prefix}-cap.json", manifest)
        candidates.append(candidate)
    roster = {"family": inventory["family"], "candidates": candidates}
    pins = {"roster": hashlib.sha256(encode(roster)).hexdigest(),
            "reserve": hashlib.sha256(encode(reserve)).hexdigest()}
    permit = certify(roster, reserve, pins, key)
    write(folder / "eligibility.json", permit)
    return roster, pins, permit


class EligibilityTests(unittest.TestCase):
    def test_released_control_pins(self):
        fixtures_dir = Path(__file__).resolve().parent / "released-ezmock1"
        self.assertEqual(set(RELEASED_REPLAY_PINS), set(CAPS))
        for cap, pin in RELEASED_REPLAY_PINS.items():
            control = read_pinned(fixtures_dir / f"{cap}-request.json", pin)
            self.assertEqual(control["realization"], 1)
            self.assertEqual(control["family"], "released-ezmock1-replay-only")
            self.assertEqual(control["cap"], cap)

    def test_freeze_and_substitution(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as scratch:
            folder = Path(scratch)
            inventory, reserve, _ = fixtures()
            key = bytes(range(32))
            roster, pins, permit = stage_fixture(folder, inventory, reserve, key)
            self.assertEqual(load_permit(folder / "eligibility.json", key), permit)
            checked = json.loads((folder / "101-north-request.json").read_bytes())
            permit_request(permit, checked, roster["candidates"][0]["request_sha256"]["north"])
            check_inventory(inventory, permit, pins["reserve"], folder, folder)
            with self.assertRaisesRegex(ValueError, "overlaps sealed reserve"):
                certify(roster, {**reserve, "realizations": [101]}, pins, key)
            with self.assertRaisesRegex(ValueError, "Cap request is outside"):
                permit_request(permit, checked, sha("changed request"))
            with self.assertRaisesRegex(ValueError, "reserve pin changed"):
                check_inventory(inventory, permit, sha("replaced reserve"), folder, folder)
            replacement = copy.deepcopy(inventory)
            replacement["development"][0]["realization"] = 401
            with self.assertRaisesRegex(ValueError, "Final inventory differs"):
                check_inventory(replacement, permit, pins["reserve"], folder, folder)
            manifest_path = folder / "101-north-cap.json"
            changed = json.loads(manifest_path.read_bytes())
            changed["files"]["LRG_tracer"]["sha256"] = sha("other data")
            inventory["development"][0]["caps"]["north"]["input_manifest_sha256"] = write(manifest_path, changed)
            with self.assertRaisesRegex(ValueError, "Final manifest differs"):
                check_inventory(inventory, permit, pins["reserve"], folder, folder)
            permit["private"]["candidates"][0]["realization"] = 401
            write(folder / "eligibility.json", permit)
            with self.assertRaisesRegex(ValueError, "commitment mismatch"):
                load_permit(folder / "eligibility.json", key)

    def test_baseline_cli_rejects_before_reading_catalogue(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory(dir=root) as scratch:
            folder = Path(scratch)
            inventory, reserve, _ = fixtures()
            key = bytes(range(32))
            stage_fixture(folder, inventory, reserve, key)
            request = folder / "101-north-request.json"
            payload = json.loads(request.read_bytes())
            payload["realization"] = 401
            request_pin = write(request, payload)
            key_file = folder / "key"
            key_file.write_bytes(key)
            output = folder / "baseline.json"
            command = [
                sys.executable, "-B", str(root / "make_baseline.py"),
                "--inputs", str(folder / "absent-catalogue"), "--request", str(request),
                "--bundle", str(folder / "absent-bundle"), "--bundle-manifest", str(folder / "absent-bundle.json"),
                "--output", str(output), "--request-sha256", request_pin, "--bundle-sha256", sha("test bundle"),
            ]
            for flags, expected in (
                (["--eligibility", str(folder / "eligibility.json"), "--custody-key", str(key_file)], "outside the approved roster"),
                (["--released-reference-replay"], "limited to the pre-pinned EZmock 1 requests"),
            ):
                result = subprocess.run(command + flags, capture_output=True, text=True)
                self.assertEqual(result.returncode, 2)
                self.assertIn(expected, result.stderr)
                self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
