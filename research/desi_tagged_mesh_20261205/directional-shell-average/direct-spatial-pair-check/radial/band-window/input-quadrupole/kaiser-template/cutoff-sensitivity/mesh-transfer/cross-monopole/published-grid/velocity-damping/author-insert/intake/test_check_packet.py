"""Exercise real intake and profile CLI using disposable synthetic arrays."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from check_packet import ARTIFACTS, CASE, PAPER, SCHEMA, sample_precision_scale, verify, verify_release_basis, NUISANCE_ROSTER

ROOT=Path(__file__).resolve().parent
PROFILE=ROOT.parent/"profile_bias.py"
if not PROFILE.is_file():
    PROFILE=ROOT.parent/"desi-fog-bridge/author-insert/profile_bias.py"


class IntakeTest(unittest.TestCase):
    def setUp(self):
        bins=[{"channel":k,"lo":.01,"hi":.02} for k in ("LRG:P0","QSO:P0","QSO:P2","LRGxQSO:P0")]
        covariance=np.eye(4)
        covariance[0,3]=covariance[3,0]=.35
        self.data={
            "data":{"bins":bins,"values":[1,2,3,4]},
            "window":{"input_bins":bins,"output_bins":bins,"matrix":np.eye(4).tolist(),
                      "corrections":["RIC","AIC"]},
            "theory":{"bins":bins,"baseline":[10,11,12,13],"shifted":[10.8,12,12,13.8],
                      "signal":[1,0,0,1],"nuisance_names":["qso-bias"],
                      "nuisances":[[0],[1],[0],[0]]},
            "covariance":{"rows":bins,"columns":bins,"matrix":covariance.tolist(),
                          "kind":"already-effective"},
        }
        self.temp=TemporaryDirectory(dir=ROOT,prefix="fixture-")
        self.addCleanup(self.temp.cleanup)
        self.directory=Path(self.temp.name)

    def pin(self, data):
        hashes={}
        for name in ARTIFACTS:
            raw=json.dumps(data[name]).encode()
            (self.directory/(name+".json")).write_bytes(raw)
            hashes[name]=sha256(raw).hexdigest()
        raw=json.dumps({"schema":SCHEMA,"paper":PAPER,"case":CASE,"kind":"synthetic",
                        "observable":"Fourier-space power-spectrum","k_units":"h/Mpc",
                        "power_units":"(Mpc/h)^3","sha256":hashes}).encode()
        (self.directory/"packet.json").write_bytes(raw)
        return sha256(raw).hexdigest()

    def test_cli_end_to_end_known_injection(self):
        pin=self.pin(self.data)
        result = subprocess.run([sys.executable, ROOT/"check_packet.py", self.directory,
                                "--approved-sha256",pin,"--profile-calculator",PROFILE,"--synthetic"],
                                capture_output=True,check=True,text=True)
        receipt=json.loads(result.stdout)
        self.assertAlmostEqual(receipt["forecast"]["parameter_shift"],.8)
        self.assertEqual(receipt["forecast"]["nuisance_rank"],1)
        self.assertEqual(receipt["data_bins"],4)

    def test_equal_shape_wrong_order_and_wrong_inputs_rejected(self):
        for description, perturb, expected in (
            ("swapped covariance columns", lambda d:d["covariance"]["columns"].reverse(),"ordered bins"),
            ("swapped theory grid", lambda d:d["theory"]["bins"].reverse(),"theory basis"),
            ("no angular correction", lambda d:d["window"].update(corrections=["RIC"]),"angular corrections"),
            ("wrong independence assumption", lambda d:d["covariance"].update(matrix=np.eye(4).tolist()),"Missing LRG"),
            ("fabricated QSO link", lambda d:d["covariance"]["matrix"][1].__setitem__(3,.2),"auto-QSO"),
        ):
            with self.subTest(description):
                modified=deepcopy(self.data)
                # Marshal each fixture independently so mutating a column is not a shared-list edit.
                modified=json.loads(json.dumps(modified))
                perturb(modified)
                pin=self.pin(modified)
                with self.assertRaisesRegex(ValueError,expected):
                    verify(self.directory,pin,synthetic=True)


    def test_released_case_rejects_omitted_bins_and_arbitrary_nuisances(self):
        bins = []
        for channel, count in (("LRG:P0",26),("QSO:P0",29),("QSO:P2",29),("LRGxQSO:P0",26)):
            bins.extend(dict(channel=channel,lo=i,hi=i+1) for i in range(count))
        reference = {"fitted_bins":bins,"nuisance_names":sorted(NUISANCE_ROSTER)}
        labels = [(p["channel"],p["lo"],p["hi"]) for p in bins]
        verify_release_basis(labels,reference["nuisance_names"],reference)
        with self.assertRaisesRegex(ValueError,"Fitted bins differ"):
            verify_release_basis(labels[:-1],reference["nuisance_names"],reference)
        with self.assertRaisesRegex(ValueError,"Exact release nuisance roster"):
            verify_release_basis(labels,["invented"],reference)

    def test_digest_noise_precision_and_scope(self):
        pin=self.pin(self.data)
        with self.assertRaisesRegex(ValueError,"separate explicit modes"):
            verify(self.directory,pin)
        with self.assertRaisesRegex(ValueError,"SHA-256 mismatch: packet"):
            verify(self.directory,"0"*64,synthetic=True)
        (self.directory/"data.json").write_text("{}")
        with self.assertRaisesRegex(ValueError,"SHA-256 mismatch: data"):
            verify(self.directory,pin,synthetic=True)
        knobs=sample_precision_scale(1000,184,13)
        self.assertAlmostEqual(knobs[0],.81,places=2)
        self.assertAlmostEqual(knobs[1],1.19,places=2)
        self.data["covariance"].update(kind="unscaled-ezmock-sample",mock_count=30)
        pin=self.pin(self.data)
        args, receipt=verify(self.directory,pin,synthetic=True)
        factors=receipt["precision_corrections_applied"]
        self.assertAlmostEqual(args["covariance"][0,0],factors["percival"]/factors["hartlap"])


if __name__=="__main__":
    unittest.main(verbosity=2)
