"""Check the worklist, file, baseline, and executable binding."""
import hashlib
import hmac
from pathlib import Path
import sys
import tempfile
import unittest

from intake import SCHEMA, encode
from paint_work import REQUIRED_INPUTS, bind_inputs, bind_painter, resolve_job
from verify_banks import GRID


def sha(data):
    return hashlib.sha256(data).hexdigest()


class PaintInputsTests(unittest.TestCase):
    def test_commitment_and_seed(self):
        key = bytes(range(32))
        job = {"seed": 100, "cap": "north"}
        worklist = {"schema": SCHEMA, "work_items": [job]}
        receipt = {"schema": SCHEMA, "commitment": hmac.digest(
            key, encode([SCHEMA, "private-worklist", worklist]), "sha256",
        ).hex()}
        self.assertEqual(resolve_job(worklist, receipt, key, 100), job)
        with self.assertRaisesRegex(ValueError, "assigned seed"):
            resolve_job(worklist, receipt, key, 101)
        with self.assertRaisesRegex(ValueError, "commitment"):
            resolve_job(worklist, receipt, bytes(32), 100)

    def test_catalogue_and_baseline_binding(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as scratch:
            root = Path(scratch)
            files = {}
            for name in REQUIRED_INPUTS:
                data = name.encode()
                (root / name).write_bytes(data)
                files[name] = {"path": name, "sha256": sha(data)}
            baseline = {
                "spectra_inputs_sha256": {role: files[role]["sha256"] for role in REQUIRED_INPUTS[:4]},
                "k": GRID, "mode_counts": [2] * 9, "alpha": [1, 2],
                "baseline_raw": [1] * 9, "baseline_peak": 1,
            }
            manifest = {"schema": SCHEMA, "family": "test-family", "realization": 12, "cap": "north",
                        "files": files, "baseline": baseline}
            file = root / "cap.json"
            job = {"realization": 12, "cap": "north", "catalog_sha256": files["LRG_tracer"]["sha256"]}

            def run():
                raw = encode(manifest)
                file.write_bytes(raw)
                return bind_inputs({**job, "input_manifest_sha256": sha(raw)}, "test-family", root, file)

            paths, models, saved, _ = run()
            self.assertEqual(paths[0]["tracer"], root / "QSO_tracer")
            self.assertEqual(paths[1]["random"], root / "LRG_random")
            self.assertEqual(models, [root / "QSO_density", root / "LRG_density"])
            self.assertEqual(saved["alpha"], [1, 2])
            baseline["spectra_inputs_sha256"]["QSO_tracer"] = sha(b"other mock")
            with self.assertRaisesRegex(ValueError, "Baseline input lineage"):
                run()
            baseline["spectra_inputs_sha256"]["QSO_tracer"] = files["QSO_tracer"]["sha256"]
            manifest["realization"] = 13
            with self.assertRaisesRegex(ValueError, "Input manifest"):
                run()
            manifest["realization"] = 12
            (root / "QSO_random").write_bytes(b"mutated")
            with self.assertRaisesRegex(ValueError, "Bound file hash"):
                run()

    def test_painter_binding(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as scratch:
            root = Path(scratch)
            (root / "painter").mkdir()
            allocation = root / "painter" / "allocation.py"
            allocation.write_bytes(b"# synthetic painter\n")
            document = {"python_sha256": sha(Path(sys.executable).read_bytes()), "files": [
                {"path": "painter/allocation.py", "sha256": sha(allocation.read_bytes())},
            ]}
            manifest = root / "bundle.json"
            raw = encode(document)
            manifest.write_bytes(raw)
            self.assertEqual(bind_painter(root, manifest, sha(raw)), allocation)
            (root / "painter" / "unbound.py").touch()
            with self.assertRaisesRegex(ValueError, "local Python source"):
                bind_painter(root, manifest, sha(raw))
            allocation.write_bytes(b"# modified\n")
            with self.assertRaisesRegex(ValueError, "Bound file hash"):
                bind_painter(root, manifest, sha(raw))


if __name__ == "__main__":
    unittest.main()
