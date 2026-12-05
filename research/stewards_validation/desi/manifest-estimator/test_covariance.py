import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from covariance_package import build, load, validate
from covariance_replay import generate
from estimate import checksum


class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        generate(cls.root)
        cls.ref = json.loads((cls.root/"fit.json").read_text())["covariance"]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_train_target_disjoint(self):
        self.assertEqual(load(self.root,self.ref,"mock1")[0].shape,(72,72))
        with self.assertRaisesRegex(ValueError,"overlaps"):
            load(self.root,self.ref,"synthetic-training-003")

    def test_relabelled_target_vector(self):
        from covariance_package import vector_hash
        from estimate import FIT,fit_bands
        bands = json.loads((FIT/"fft-full.json").read_text())["splits"]
        vec = np.concatenate([bands[cap+"_"+side]["P"+ell] for side in ("low","high")
                              for cap in ("NGC","SGC") for ell in ("0","2")])
        with self.assertRaisesRegex(ValueError,"overlap"):
            fit_bands(bands,np.eye(72),[vector_hash(vec)])

    def test_corrupt_package(self):
        with self.assertRaisesRegex(ValueError,"checksum"):
            load(self.root,dict(self.ref,sha256="0"*64),"mock1")

    def test_training_order(self):
        rows=(self.root/"training.csv").read_text().splitlines()
        header=rows[0].split(",")
        header[1],header[-1]=header[-1],header[1]
        table=self.root/"swapped.csv"
        table.write_text("\n".join([",".join(header),*rows[1:]])+"\n")
        manifest=json.loads((self.root/"training.json").read_text())
        manifest["ensemble"]=dict(path=table.name,sha256=checksum(table))
        path=self.root/"swapped.json"
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError,"order"):
            build(path)

    def test_invalid_covariance(self):
        for mode in ("singular","indefinite","asymmetric","nonfinite"):
            m=np.eye(72)
            if mode=="singular": m[0,0]=0
            if mode=="indefinite": m[0,0]=-1
            if mode=="asymmetric": m[0,1]=.1
            if mode=="nonfinite": m[1,0]=np.nan
            with self.subTest(mode=mode), self.assertRaises((ValueError,np.linalg.LinAlgError)):
                validate(m)
