import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from gate import ARTIFACTS, check_protocol, verify


class SyntheticGate(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.args = argparse.Namespace(run="synthetic-test")
        for key in (*ARTIFACTS, "protocol", "receipt", "signature", "witness_key"):
            setattr(self.args, key, self.root / key)
        for role in ARTIFACTS:
            getattr(self.args, role).write_bytes(("toy " + role).encode())
        self.p = dict(version="preaccess/v1", run=self.args.run,
                      artifacts={k: hashlib.sha256(getattr(self.args, k).read_bytes()).hexdigest()
                                 for k in ARTIFACTS},
                      selection=dict(tracer="toy", release="fixture", redshift=[0, 1], endpoints="()",
                                     angular_cut="all synthetic bins", weights=dict(data="one", randoms="one")),
                      grid=dict(k_edges=[0, 1], units="1/Mpc", multipoles=[0], mask_rule="all toy bins"),
                      priors=[dict(parameter="x", parameterization="linear x", distribution="uniform",
                                   parameters={"low": 0, "high": 1})],
                      decision=dict(statistic="toy mean", comparison=">", threshold=0.5, mc_count=2,
                                    mc_rule="two predetermined toy draws"))
        self.args.protocol.write_text(json.dumps(self.p))
        key = self.root / "temporary-test-key"
        self.ssl("genpkey", "-algorithm", "EC", "-pkeyopt", "ec_paramgen_curve:P-256", "-out", key)
        self.ssl("pkey", "-in", key, "-pubout", "-out", self.args.witness_key)
        self.args.receipt.write_text(json.dumps(dict(version="custody-receipt/v1", run=self.args.run,
            protocol_sha256=hashlib.sha256(self.args.protocol.read_bytes()).hexdigest(),
            custody_statement="protocol recorded before first holdout release")))
        self.ssl("dgst", "-sha256", "-sign", key, "-out", self.args.signature, self.args.receipt)

    def ssl(self, *args):
        subprocess.run(["openssl", *args], check=True, capture_output=True)

    def test_exact_match(self):
        verify(self.args)

    def test_each_artifact_mutation_and_absence(self):
        for role in ARTIFACTS:
            path = getattr(self.args, role)
            original = path.read_bytes()
            with self.subTest(role=role):
                path.write_bytes(original + b" ")
                with self.assertRaises(ValueError):
                    verify(self.args)
                path.unlink()
                with self.assertRaises(FileNotFoundError):
                    verify(self.args)
                path.write_bytes(original)

    def test_protocol_whitespace_change(self):
        with self.args.protocol.open("ab") as f:
            f.write(b"\n")
        with self.assertRaisesRegex(ValueError, "protocol bytes"):
            verify(self.args)

    def test_wrong_run_and_changed_receipt(self):
        self.args.run = "other-run"
        with self.assertRaises(ValueError):
            verify(self.args)
        self.args.run = self.p["run"]
        self.args.receipt.write_bytes(self.args.receipt.read_bytes() + b" ")
        with self.assertRaisesRegex(ValueError, "signature"):
            verify(self.args)

    def test_required_analysis_fields(self):
        for section in ("selection", "grid", "decision"):
            for field in self.p[section]:
                altered = json.loads(json.dumps(self.p))
                del altered[section][field]
                with self.subTest(section=section, field=field), self.assertRaises(ValueError):
                    check_protocol(altered)
        self.p["priors"] = []
        with self.assertRaises(ValueError):
            check_protocol(self.p)

    def test_duplicate_manifests(self):
        self.p["artifacts"]["dev_manifest"] = self.p["artifacts"]["holdout_manifest"]
        with self.assertRaises(ValueError):
            check_protocol(self.p)


if __name__ == "__main__":
    unittest.main()
