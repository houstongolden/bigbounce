"""Apply the auditable local delta to a hash-pinned, adjacent baseline."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import numpy as np

here = Path(__file__).resolve().parent
source = (here.parent / "fpv-reproduction/evolve.py").read_bytes()
assert hashlib.sha256(source).hexdigest() == "1e5ec1e796520f97dc6c601a434884e7ddf74ddfb4b4607611b0cb88d9a147c6"
with tempfile.TemporaryDirectory() as tmp:
    staged = Path(tmp) / "evolve.py"
    staged.write_bytes(source)
    subprocess.run(["patch", "-s", str(staged), str(here / "solver.patch")], check=True)
    model = {"__name__": "sensitivity"}
    exec(compile(staged.read_bytes(), str(staged), "exec"), model)

rows = []
for mixed in (9., 13.5, 18.):
    def measure(tol, angle=0.):
        return model["run"](tol, mixed=mixed, angle=angle)
    coarse = measure(3e-9)
    fine = measure(3e-11)
    rotated = measure(3e-11, .63)
    keys = ("phi_column", "psi_column", "independent", "simultaneous")
    convergence = max(abs(coarse[key]/fine[key]-1) for key in keys)
    basis = abs(rotated["independent"]/fine["independent"]-1)
    assert convergence < 5e-6 and basis < 1e-7
    assert max(fine["relative_linearity"], rotated["relative_linearity"]) < 1e-7
    row = {key: fine[key] for key in keys}
    row.update(coefficient=-mixed, convergence=convergence, basis_error=basis,
               cross_power=fine["simultaneous"]-fine["independent"],
               background=[fine[key] for key in ("initial_density", "initial_a", "equality_t")])
    rows.append(row)
assert all(row["background"] == rows[0]["background"] for row in rows)
print(json.dumps(dict(k=model["k"], interval=[-1e12, 1e12], results=rows), indent=2))
