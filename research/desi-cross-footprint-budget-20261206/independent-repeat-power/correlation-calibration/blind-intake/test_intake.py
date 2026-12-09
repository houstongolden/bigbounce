"""Exercise custodian intake entirely with fabricated metadata."""
import copy
import hashlib
import itertools
import json
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import intake


def sha(value):
    return hashlib.sha256(value.encode()).hexdigest()


def fixtures():
    family = "synthetic-ezmock-family"
    inventory = {"family": family, "development": [
        {"realization": mock, "caps": {
            cap: {"catalog_sha256": sha(f"catalog-{mock}-{cap}"),
                  "input_manifest_sha256": sha(f"input-{mock}-{cap}")}
            for cap in intake.CAPS
        }} for mock in range(101, 109)
    ]}
    reserve = {"family": family, "realizations": [901, 902, 903]}
    history = {"namespace": intake.SEED_NAMESPACE, "seeds": [1000, 1001, 1002]}
    return inventory, reserve, history


class IntakeTests(unittest.TestCase):
    def test_frozen_worklist_and_replay(self):
        inventory, reserve, history = fixtures()
        key = bytes(range(32))
        pins = {name: sha(name) for name in ("inventory", "reserve", "history")}
        private, public = intake.allocate(inventory, reserve, history, 2000, key, pins)
        combinations = itertools.product(public["mock_labels"], range(1, 3), intake.CAPS, range(1, 11))
        work = private["work_items"]
        self.assertEqual([(r["label"], r["batch"], r["cap"], r["bank"]) for r in work], list(combinations))
        self.assertEqual([r["seed"] for r in work], list(range(2000, 2320)))
        self.assertEqual(len({(r["label"], r["realization"]) for r in work}), 8)
        self.assertEqual(public["work_item_count"], 320)
        self.assertEqual(set(public), {
            "schema", "scope", "mock_labels", "batch_count", "caps", "banks_per_cap_per_batch",
            "work_item_count", "commitment",
        })
        self.assertEqual((private, public), intake.allocate(inventory, reserve, history, 2000, key, pins))
        self.assertNotEqual(public["commitment"], intake.allocate(inventory, reserve, history, 2320, key, pins)[1]["commitment"])
        self.assertNotEqual(public["commitment"], intake.allocate(inventory, reserve, history, 2000, bytes(32), pins)[1]["commitment"])
        updated_pins = {**pins, "history": sha("revised history")}
        self.assertNotEqual(public["commitment"], intake.allocate(inventory, reserve, history, 2000, key, updated_pins)[1]["commitment"])

    def test_custody_failures(self):
        for case in ("reserve overlap", "wrong family", "empty reserve", "missing mock",
                     "duplicate identity", "duplicate cap catalogue", "reused cap manifest",
                     "absent cap", "malformed digest", "seed reuse", "wrong namespace",
                     "empty history", "seed overflow", "short key"):
            with self.subTest(case=case):
                inventory, reserve, history = copy.deepcopy(fixtures())
                seed, key = 2000, bytes(range(32))
                rows = inventory["development"]
                if case == "reserve overlap":
                    reserve["realizations"].append(rows[-1]["realization"])
                elif case == "wrong family":
                    reserve["family"] = "other"
                elif case == "empty reserve":
                    reserve["realizations"] = []
                elif case == "missing mock":
                    rows.pop()
                elif case == "duplicate identity":
                    rows[0]["realization"] = rows[1]["realization"]
                elif case == "duplicate cap catalogue":
                    rows[0]["caps"]["north"]["catalog_sha256"] = rows[1]["caps"]["south"]["catalog_sha256"]
                elif case == "reused cap manifest":
                    rows[0]["caps"]["north"]["input_manifest_sha256"] = rows[1]["caps"]["south"]["input_manifest_sha256"]
                elif case == "absent cap":
                    rows[0]["caps"].pop("south")
                elif case == "malformed digest":
                    rows[0]["caps"]["north"]["catalog_sha256"] = "invalid"
                elif case == "seed reuse":
                    history["seeds"].append(2319)
                elif case == "wrong namespace":
                    history["namespace"] = "other"
                elif case == "empty history":
                    history["seeds"] = []
                elif case == "seed overflow":
                    seed = 2**32 - 100
                elif case == "short key":
                    key = bytes(31)
                with self.assertRaises(ValueError):
                    intake.allocate(inventory, reserve, history, seed, key, {})

    def test_cli_pins_privacy_and_no_overwrite(self):
        from test_eligibility import stage_fixture

        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory(dir=root) as scratch:
            folder = Path(scratch)
            out = folder / "private.json"
            key = folder / "key"
            key.write_bytes(bytes(range(32)))
            inventory, reserve, history = fixtures()
            stage_fixture(folder, inventory, reserve, key.read_bytes())
            command = [sys.executable, "-B", str(root / "intake.py"), "--seed-start", "2000",
                       "--custody-key", str(key), "--private-out", str(out),
                       "--eligibility", str(folder / "eligibility.json"), "--requests-dir", str(folder),
                       "--cap-manifests-dir", str(folder)]
            for name, payload in zip(("inventory", "reserve", "history"), (inventory, reserve, history), strict=True):
                path = folder / (name + ".json")
                raw = intake.encode(payload)
                path.write_bytes(raw)
                command += ["--" + name, str(path), "--" + name + "-sha256", hashlib.sha256(raw).hexdigest()]
            original = (folder / "reserve.json").read_bytes()
            (folder / "reserve.json").write_bytes(original + b" ")
            failure = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(failure.returncode, 2)
            self.assertIn("digest mismatch", failure.stderr)
            self.assertEqual(failure.stdout, "")
            self.assertFalse(out.exists())

            (folder / "reserve.json").write_bytes(original)
            successful = subprocess.run(command, capture_output=True, text=True, check=True)
            public = json.loads(successful.stdout)
            self.assertEqual(public["work_item_count"], 320)
            private = out.read_bytes()
            self.assertEqual(stat.S_IMODE(out.stat().st_mode), 0o600)
            for field in ("realization", "seed", "catalog_sha256", "input_pins", "family"):
                self.assertNotIn(field, successful.stdout)
            second = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(second.returncode, 2)
            self.assertEqual(second.stdout, "")
            self.assertEqual(out.read_bytes(), private)


if __name__ == "__main__":
    unittest.main()
