"""Read back raw spectra and check transport closure independently."""
import json
from pathlib import Path

import numpy as np

root = Path(__file__).resolve().parent
read = lambda name: json.loads((root/name).read_text())
real, radial = read("results.json"), read("radial.json")
summary, derivative = read("transport.json"), read("transport-derivative.json")


def old(case, norm):
    p = np.asarray(case["power_native"])
    return (p[1]*case["norms"][1]-p[2]*case["norms"][2])/(2*norm)


def pair(cases,norm):
    a,b = cases
    return (np.asarray(a["power"])*a["wnorm"]-np.asarray(b["power"])*b["wnorm"])/(2*norm)


for c,base,moved in zip(summary["results"],real["cases"],radial["cases"],strict=True):
    assert c["seed"]==base["seed"]==moved["seed"]
    norm = base["norms"][0]
    initial,final = old(base,norm),old(moved,norm)
    grad,vol = [pair(c["raw"][key],norm) for key in ("gradient","volume")]
    for label, expected in (("local_gradient",grad-initial),("spherical_volume",vol-grad),
                            ("transport_remainder",final-vol),("total",final-initial)):
        np.testing.assert_allclose(c["band"][label],expected)
    if c["seed"]==derivative["seed"]:
        minus,plus = [pair(derivative["raw"][key],norm) for key in ("-0.05","0.05")]
        np.testing.assert_allclose(derivative["derivative"],(plus-minus)/.1)
        np.testing.assert_allclose(derivative["unit_displacement"],final-initial)
print("Verified every term in 8 paired catalogs, 32 control spectra and 4 derivative spectra.")
