"""Independently check late partition and the equilibrium null in decimal arithmetic."""
from decimal import Decimal as D, getcontext
from pathlib import Path
import json

getcontext().prec = 70
here = Path(__file__).resolve().parent
data = json.loads((here / "results.json").read_text(), parse_float=D)
parent = json.loads((here.parent / "results.json").read_text(), parse_float=D)
n = D("3.044")
a = D(7)/8 * (D(4)/11)**(D(4)/3)
share = a*n / (1+a*n)
for source, output in zip(parent["rows"], data["rows"], strict=True):
    assert output["model"] == source["model"]
    for key, bounds in output["bounds"].items():
        x = data["thermal_weight"]*source[key]
        shifts = []
        for fraction in (D(0), share, D(1)):
            photons = 1 + (1-fraction)*x
            neutrinos = a*n + fraction*x
            shifts.append(neutrinos/(photons*a)-n)
        assert shifts[0] < 0 < shifts[-1] and abs(shifts[1]) < D("1e-65")
        for exact, label in zip((shifts[0],shifts[-1]),("photon_only_dNeff_per_lnk","neutrino_only_dNeff_per_lnk")):
            assert abs(exact/bounds[label]-1) < D("1e-12")
print("Verified four one-sector brackets and four common-ratio nulls.")
