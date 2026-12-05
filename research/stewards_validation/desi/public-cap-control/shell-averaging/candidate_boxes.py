"""Test the two originally proposed cubes and the subsequently inferred release cube."""
import argparse
import hashlib
import json
from pathlib import Path
import h5py
import numpy as np

from reproduce import HERE, grid_modes

if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    args=parser.parse_args()
    release=json.loads((HERE.parent/"result.json").read_text())["inputs"]["GCcomb"]
    p=args.directory/release["filename"]
    assert hashlib.sha256(p.read_bytes()).hexdigest()==release["sha256"]
    with h5py.File(p) as f:
        e=f["0/k_edges"][2:20]; native_edges=np.r_[e[:,0],e[-1,1]]
        counts=f["0/nmodes"][2:20]; k=f["0/k"][2:20]
        powers=[f[ell+"/value"][2:20] for ell in ("0","2")]
    output={}
    for box in (10000,9000,10008):
        modes=grid_modes(box,native_edges)
        n=np.array([len(m) for m in modes])
        means=np.array([m.mean() for m in modes])
        output[box]=dict(count_mismatches=int(np.count_nonzero(n!=counts)),
                         max_abs_count_error=int(np.max(abs(n-counts))),
                         max_abs_mean_k_error=float(np.max(abs(means-k))))
        if box==10008:
            np.testing.assert_array_equal(n,counts)
            np.testing.assert_allclose(means,k,atol=1e-12,rtol=0)
            for ell,v in zip(("0","2"),powers):
                explicit=np.repeat(v,n)
                limits=np.r_[0,np.cumsum(n.reshape(9,2).sum(axis=1))]
                average=np.array([explicit[a:b].mean() for a,b in zip(limits[:-1],limits[1:])])
                rebin=np.average(v.reshape(9,2),axis=1,weights=n.reshape(9,2))
                np.testing.assert_allclose(average,rebin,atol=1e-9,rtol=0)
                d=v.reshape(9,2).mean(axis=1)-rebin
                output[box][ell]=dict(max_abs_error=float(max(abs(d))),rms_error=float(np.sqrt(np.mean(d*d))))
            centers=np.array([np.concatenate(modes[j:j+2]).mean() for j in range(0,18,2)])
            output[box]["mode_mean_minus_edge_midpoint"]=(centers-(native_edges[::2][:-1]+native_edges[::2][1:])/2).tolist()
    print(json.dumps(output,indent=2,allow_nan=False))
