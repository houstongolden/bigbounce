import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import estimate


class ManifestTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = self.root/"input.json"
        self.doc = json.loads((estimate.HERE/"mock1.manifest.json").read_text())
        self.doc["realization"] = "fixture"
        for rows in self.doc["caps"].values():
            for item in rows.values():
                path = self.root/item["path"]
                path.write_bytes(path.name.encode())
                item["sha256"] = estimate.checksum(path)
        self.save()

    def save(self):
        self.manifest.write_text(json.dumps(self.doc))

    def test_roles_and_corrupt(self):
        self.assertEqual(len(estimate.inputs(self.manifest,self.root)[1]),4)
        roles = self.doc["caps"]["NGC"]
        roles["random"],roles["tracer"] = roles["tracer"],roles["random"]
        self.save()
        with self.assertRaisesRegex(ValueError,"swapped"):
            estimate.inputs(self.manifest,self.root)
        roles["random"],roles["tracer"] = roles["tracer"],roles["random"]
        self.save()
        (self.root/roles["random"]["path"]).write_bytes(b"corrupt")
        out = self.root/"out.csv"
        with patch("sys.argv",["estimate",str(self.manifest),"--catalog-root",str(self.root),"--output",str(out)]):
            with self.assertRaisesRegex(ValueError,"corrupt"):
                estimate.main()
        self.assertFalse(out.exists())

    def test_identity_and_policy(self):
        for key,value in (("realization","mock1"),("realization","=cmd"),("policy_sha256","0"*64)):
            with self.subTest(key=key,value=value):
                saved = self.doc[key]
                self.doc[key] = value
                self.save()
                with self.assertRaises(ValueError):
                    estimate.inputs(self.manifest,self.root)
                self.doc[key] = saved

    def test_mid_reduction_failure(self):
        out = self.root/"out.csv"
        args = ["estimate",str(self.manifest),"--catalog-root",str(self.root),"--output",str(out)]
        with patch("sys.argv",args), patch("catalog_reduction.reduce_catalogs",side_effect=[{}, {}, ValueError("failed cap")]):
            with self.assertRaisesRegex(ValueError,"failed cap"):
                estimate.main()
        self.assertFalse(out.exists())

    def test_released_bandpower_fit(self):
        bands = json.loads((estimate.FIT/"fft-full.json").read_text())["splits"]
        estimate.verify_mock1(bands, estimate.fit_bands(bands))

    def test_atomic_publish(self):
        out = self.root/"out.csv"
        estimate.publish(out,b"first")
        estimate.publish(out,b"first")
        with self.assertRaises(FileExistsError):
            estimate.publish(out,b"second")
        self.assertEqual(out.read_bytes(),b"first")


if __name__ == "__main__":
    unittest.main()
