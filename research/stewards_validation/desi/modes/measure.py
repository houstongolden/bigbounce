"""From modes/, run ../pilot/.venv/bin/python measure.py."""
from pathlib import Path
import json
import time

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np

start = time.monotonic()
pilot = Path(__file__).resolve().parents[1] / "pilot"
manifest = json.loads((pilot / "results.json").read_text())["files"]
grid = np.linspace(0., 2.101, 21011)
inv_e = 2997.92458 / np.sqrt(0.315*(1+grid)**3 + 0.685)
chi = np.r_[0., np.cumsum((inv_e[1:]+inv_e[:-1])*np.diff(grid)/2)]
ks = [0., .002, .005, .01]
modes = [(k, axis) for k in ks for axis in (range(3) if k else [0])]
acc = {}
for name, info in manifest.items():
    path = pilot / name
    assert path.stat().st_size == info["size_bytes"]
    kind = "random" if ".ran." in name else "data"
    seen = [0, 0]
    with fits.open(path, memmap=True) as hdus:
        table = hdus[1].data
        for offset in range(0,len(table),100000):
            rows = table[offset:offset+100000]
            z = rows["Z"].astype(float)
            keep = (z > .8) & (z < 2.1)
            ra,dec = [rows[key][keep].astype(float) for key in ("RA","DEC")]
            high = abs(SkyCoord(ra,dec,unit="deg",frame="icrs").galactic.b.deg)>40
            w = rows["WEIGHT"][keep].astype(float)*rows["WEIGHT_FKP"][keep].astype(float)
            radius = np.interp(z[keep],grid,chi)
            ra,dec = np.deg2rad(ra),np.deg2rad(dec)
            xyz = (radius*np.cos(dec)*np.cos(ra),radius*np.cos(dec)*np.sin(ra),radius*np.sin(dec))
            for side,mask in enumerate((~high,high)):
                seen[side] += int(mask.sum())
                weights = w[mask]
                squared = weights**2
                key = (kind,side)
                if key not in acc:
                    acc[key] = np.zeros((len(modes),4),dtype=complex)
                for i,(k,axis) in enumerate(modes):
                    phase = np.exp(1j*k*xyz[axis][mask])
                    acc[key][i] += [weights.sum(),squared.sum(),(weights*phase).sum(),(squared*phase).sum()]
    assert seen == [info["splits"]["2.1"][side]["n"] for side in ("low","high")]
out = []
for i,(k,axis) in enumerate(modes):
    record = dict(k_h_Mpc=k,axis="xyz"[axis])
    for side,label in enumerate(("low","high")):
        d,w2,dp,_ = acc["data",side][i]
        r,r2,rp,rp2 = acc["random",side][i]
        mu = rp/r
        mode = dp/d - mu
        var = (r2.real*(1+abs(mu)**2)-2*(mu.conjugate()*rp2).real)/r.real**2
        record[label] = dict(real=mode.real,imag=mode.imag,abs=float(abs(mode)),
                             iid_random_complex_rms=float(np.sqrt(max(0,var))))
    out.append(record)
elapsed = time.monotonic()-start
Path(__file__).with_name("results.json").write_text(json.dumps(dict(seconds=elapsed,modes=out),indent=2)+"\n")
print(elapsed, out[0], out[1])
