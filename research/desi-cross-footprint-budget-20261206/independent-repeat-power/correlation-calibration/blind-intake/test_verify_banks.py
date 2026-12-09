"""Check bank binding and blinded output using fabricated paint data."""
import copy
import fcntl
import hashlib
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from pathlib import Path

from intake import SCHEMA, allocate, encode
from test_intake import fixtures, sha
from verify_banks import ALLOCATIONS, GRID, REGIONS, ratio, verify, verify_raw


class ReplayTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key = bytes(range(32))
        cls.worklist, cls.receipt = allocate(*fixtures(), 2000, cls.key, {"inventory": sha("inventory")})
        cls.archive = {}
        cls.painter = sha("painter bundle")
        cls.history = {"fingerprints": [sha("prior")]}
        cls.history_pin = hashlib.sha256(encode(cls.history)).hexdigest()
        density = {"fixture-density": sha("fixture density")}
        seen = []
        for job in cls.worklist["work_items"]:
            seed = job["seed"]
            n = job["bank"]
            cap_factor = 1 if job["cap"] == "north" else 2
            data = {
                "seed": seed, "region": REGIONS[job["cap"]], "tracers": ["QSO", "LRG"],
                "allocations": ALLOCATIONS, "k_h_mpc": GRID, "native_error": 0, "closure_error": 0,
                "input_density_sha256": density,
                "fingerprints": [[sha(f"{seed}-{index}") for index in range(start, end)]
                                 for start, end in ((0, 48), (48, 80))],
                "counts_minus_fkp_points": [
                    [[0] * 8 + [n + (n**2 * cap_factor if q >= 32 else 0)] for _ in range(32)]
                    for q in range(48)
                ],
            }
            raw = encode(data)
            cls.archive[seed] = raw
            seen.append({**job, "painter_bundle_sha256": cls.painter, "input_density_sha256": density,
                         "raw_sha256": hashlib.sha256(raw).hexdigest(),
                         "historical_fingerprints_sha256": cls.history_pin})
        cls.completions = {"schema": SCHEMA, "commitment": cls.receipt["commitment"], "banks": seen}

    def run_verifier(self, *, worklist=None, completions=None, history=None, archive=None):
        return verify(
            self.worklist if worklist is None else worklist, self.receipt, self.key,
            self.completions if completions is None else completions,
            self.history if history is None else history,
            (self.archive if archive is None else archive).__getitem__, self.painter,
            historical_pin=self.history_pin,
        )

    def test_pipeline_consumes_exact_design(self):
        result = self.run_verifier()
        reducer = Path(__file__).resolve().parents[1] / "cross-mock-pilot-diagnostics" / "pilot-diagnostics.py"
        summary = runpy.run_path(str(reducer))["summarize"](result)
        self.assertEqual(summary["verified_distinct_digest_count"], 320)
        self.assertEqual(summary["cross_batch_covariance"], 0)
        self.assertEqual(summary["average_within_mock_variance_proxy"], 0)
        expected = ratio([(n + n**2 / 3, n) for n in range(1, 11)])
        self.assertAlmostEqual(result["mocks"][0]["batches"][0]["north"]["log_sd_ratio"], expected)
        encoded = json.dumps(result)
        for private_field in ("realization", "seed", "input_density", "painter_bundle", "historical_fingerprints"):
            self.assertNotIn(private_field, encoded)

    def test_all_completion_ledgers_must_match_before_opening_a_bank(self):
        for index, ledger in product((0, -1), (None, sha("another ledger"))):
            with self.subTest(index=index, ledger=ledger):
                completions = copy.deepcopy(self.completions)
                bank = completions["banks"][index]
                if ledger is None:
                    del bank["historical_fingerprints_sha256"]
                else:
                    bank["historical_fingerprints_sha256"] = ledger
                with self.assertRaisesRegex(ValueError, "historical fingerprint ledger"):
                    self.run_verifier(completions=completions, archive={})

    def test_untrusted_result_failures(self):
        for case in ("changed worklist", "missing completion", "duplicate completion", "wrong painter",
                     "wrong manifest", "wrong cap", "wrong slot", "wrong density", "wrong bytes"):
            with self.subTest(case=case):
                work = copy.deepcopy(self.worklist)
                completions = copy.deepcopy(self.completions)
                archive = self.archive.copy()
                first = completions["banks"][0]
                if case == "changed worklist":
                    work["work_items"][0]["seed"] += 10000
                elif case == "missing completion":
                    completions["banks"].pop()
                elif case == "duplicate completion":
                    completions["banks"][-1] = first
                elif case == "wrong painter":
                    first["painter_bundle_sha256"] = sha("other")
                elif case == "wrong manifest":
                    first["input_manifest_sha256"] = sha("other")
                elif case == "wrong cap":
                    first["cap"] = "south"
                elif case == "wrong slot":
                    first["bank"] += 1
                elif case == "wrong density":
                    first["input_density_sha256"] = {}
                elif case == "wrong bytes":
                    archive[first["seed"]] += b" "
                with self.assertRaises(ValueError):
                    self.run_verifier(worklist=work, completions=completions, archive=archive)

    def test_invalid_archive_content(self):
        original = json.loads(self.archive[2000])
        for change in (
            {"region": "SGC_high"}, {"seed": 2001}, {"k_h_mpc": GRID[::-1]},
            {"tracers": ["LRG", "QSO"]}, {"native_error": -1}, {"closure_error": 1e-8},
            {"counts_minus_fkp_points": [[[float("nan")]]]},
            {"fingerprints": [original["fingerprints"][0], original["fingerprints"][0][:32]]},
        ):
            with self.subTest(field=next(iter(change))):
                raw = json.dumps({**original, **change}).encode()
                with self.assertRaises(ValueError):
                    verify_raw(raw, hashlib.sha256(raw).hexdigest(), 2000, "north", set())

    def test_reject_draw_reuse_and_degenerate_sd(self):
        first = json.loads(self.archive[2000])["fingerprints"][0][0]
        with self.assertRaisesRegex(ValueError, "fingerprint reused"):
            self.run_verifier(history={"fingerprints": [first]})
        with self.assertRaisesRegex(ValueError, "sample SD"):
            ratio([(n, 0) for n in range(10)])

    def test_cli_archive_and_pin(self):
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory(dir=root) as scratch:
            folder = Path(scratch)
            args = [sys.executable, "-B", str(root / "verify_banks.py"), "--archive", scratch,
                    "--painter-bundle-sha256", self.painter]
            for name, raw in {
                "worklist": encode(self.worklist), "receipt": encode(self.receipt),
                "custody-key": self.key, "historical": encode(self.history),
            }.items():
                path = folder / name
                path.write_bytes(raw)
                args += ["--" + name, str(path)]
                if name == "historical":
                    args += ["--historical-sha256", self.history_pin]
            for completion in self.completions["banks"]:
                seed = completion["seed"]
                bank = folder / str(seed)
                bank.mkdir()
                (bank / "raw.json").write_bytes(self.archive[seed])
                (bank / "completion.json").write_bytes(encode(completion))
            assembler = [sys.executable, "-B", str(root / "assemble_bank_index.py"),
                         "--archive", scratch, "--private-out", str(folder / "completions"),
                         "--painter-bundle-sha256", self.painter, "--historical-sha256", self.history_pin]
            for name in ("worklist", "receipt", "custody-key"):
                assembler.extend(("--" + name, str(folder / name)))

            with (folder / ".writer.lock").open("a") as writer:
                fcntl.flock(writer, fcntl.LOCK_EX | fcntl.LOCK_NB)
                busy = subprocess.run(assembler, capture_output=True, text=True)
                self.assertEqual(busy.returncode, 2)
                self.assertFalse((folder / "completions").exists())

            first = self.completions["banks"][0]
            first_raw = folder / str(first["seed"]) / "raw.json"
            first_raw.unlink()
            missing = subprocess.run(assembler, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 2)
            self.assertFalse((folder / "completions").exists())
            first_raw.write_bytes(self.archive[first["seed"]])
            first_path = folder / str(first["seed"]) / "completion.json"
            first_path.write_bytes(encode({**first, "historical_fingerprints_sha256": sha("other history")}))
            rejected = subprocess.run(assembler, capture_output=True, text=True)
            self.assertEqual(rejected.returncode, 2)
            self.assertEqual(rejected.stdout, "")
            self.assertFalse((folder / "completions").exists())
            first_path.write_bytes(encode(first))

            assembled = subprocess.run(assembler, capture_output=True, text=True, check=True)
            proof = json.loads(assembled.stdout)
            payload = (folder / "completions").read_bytes()
            self.assertEqual(proof, {"banks": 320, "index_sha256": hashlib.sha256(payload).hexdigest()})
            self.assertEqual(json.loads(payload), self.completions)
            self.assertEqual((folder / "completions").stat().st_mode & 0o777, 0o600)
            duplicate = subprocess.run(assembler, capture_output=True, text=True)
            self.assertEqual(duplicate.returncode, 2)
            self.assertEqual((folder / "completions").read_bytes(), payload)
            args.extend(("--completions", str(folder / "completions"), "--completions-sha256", proof["index_sha256"]))
            success = subprocess.run(args, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(success.stdout), self.run_verifier())
            missing_bank = folder / str(next(reversed(self.archive))) / "raw.json"
            missing_bank.unlink()
            failure = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(failure.returncode, 2)
            self.assertEqual(failure.stdout, "")
            with (folder / "completions").open("ab") as file:
                file.write(b" ")
            bad_pin = subprocess.run(args, capture_output=True, text=True)
            self.assertEqual(bad_pin.returncode, 2)
            self.assertEqual(bad_pin.stdout, "")


if __name__ == "__main__":
    unittest.main()
