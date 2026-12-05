import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

from covariance_package import ORDER, build, load, vector_hash
from estimate import HERE, POLICY, checksum
from native_rows import ACQUISITION, ROSTER, ROW, serialize


def digest(label):
    return hashlib.sha256(label.encode()).hexdigest()


class NativeRows(unittest.TestCase):
    def test_mock1_archive(self):
        obj=json.loads((HERE/"mock1-native-bandpowers.json").read_text())
        archive=json.loads((HERE.parent/"fit-dev/fft-full.json").read_text())
        expected=[archive["splits"][cap+"_"+side][f"P{ell}"][i] for side in ("low","high")
                  for cap in ("NGC","SGC") for ell in (0,2) for i in range(9)]
        self.assertEqual(obj["values"],expected)
        self.assertEqual(obj["vector_sha256"],vector_hash(expected))
        self.assertEqual(obj["catalog_manifest_sha256"],checksum(HERE/"mock1.manifest.json"))

    def test_native_roster(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            manifest=dict(version=ROSTER,measurement_policy_sha256=POLICY,acquisition_sha256=ACQUISITION,
                          provenance="synthetic regression only",rows=[])
            with (HERE/"synthetic-fixture/training.csv").open() as stream:
                reader=csv.reader(stream)
                self.assertEqual(next(reader),["realization",*ORDER])
                for i,(name,*vals) in enumerate(reader):
                    vals=list(map(float,vals))
                    catalogs={cap:{"tracer":digest(cap+name),"random":digest(cap+"random")} for cap in ("NGC","SGC")}
                    row=dict(version=ROW,realization=name,measurement_policy_sha256=POLICY,acquisition_sha256=ACQUISITION,
                             catalog_manifest_sha256=digest(name),catalog_sha256=catalogs,values=vals,coordinates=ORDER,
                             vector_sha256=vector_hash(vals))
                    path=root/f"{i}.json"
                    path.write_bytes(serialize(row))
                    manifest["rows"].append(dict(realization=name,catalog_manifest_sha256=digest(name),
                                                 row=dict(path=path.name,sha256=checksum(path))))
            roster=root/"roster.json"; roster.write_bytes(serialize(manifest))
            output=root/"cov.json"
            for _ in range(2):
                subprocess.run([sys.executable,str(HERE/"covariance_package.py"),str(roster),str(output)],check=True)
            artifact=json.loads(output.read_text())
            fixture=json.loads((HERE/"synthetic-fixture/covariance.json").read_text())
            np.testing.assert_array_equal(artifact["covariance"],fixture["covariance"])
            self.assertEqual(artifact["training_vector_sha256"],fixture["training_vector_sha256"])
            with self.assertRaisesRegex(ValueError,"fit tracer overlaps"):
                load(root,dict(path=output.name,sha256=checksum(output)),"renamed",[digest("NGC"+name)])
            for problem in ("order","tracer","manifest"):
                source=json.loads(path.read_text())
                if problem=="order": source["coordinates"]=source["coordinates"][::-1]
                if problem=="tracer": source["catalog_sha256"]["NGC"]["tracer"]=digest("NGC"+manifest["rows"][0]["realization"])
                if problem=="manifest": source["catalog_manifest_sha256"]="0"*64
                altered=root/"altered.json";altered.write_bytes(serialize(source))
                manifest["rows"][-1]["row"]=dict(path=altered.name,sha256=checksum(altered))
                roster.write_bytes(serialize(manifest))
                with self.assertRaises(ValueError):
                    build(roster)
