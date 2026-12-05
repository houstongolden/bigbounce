"""Compute matched FFT survey window and first-order wide-angle multipole convolution."""
from pathlib import Path
import json
import time

import numpy as np
from pypower import CatalogSmoothWindow, PowerSpectrumSmoothWindowMatrix
from pypower.wide_angle import PowerSpectrumOddWideAngleMatrix

ROOT = Path(__file__).resolve().parent


def calculate(sample,cap,side,p,r,rw):
    start = time.monotonic()
    parent = json.loads((ROOT/("fft-observed.json" if sample=="observed" else "fft-full.json")).read_text())
    if side == "full":
        halves = [parent["splits"][cap+"_"+key] for key in ("low","high")]
        previous = {key: sum(row[key] for row in halves)
                    for key in ("n_data", "n_random", "sum_data", "sum_random")}
        assert len(r) == previous["n_random"]
        np.testing.assert_allclose([rw.sum(), p.attrs["sum_data_weights1"]],
                                   [previous["sum_random"],previous["sum_data"]],rtol=1e-12)
        np.testing.assert_allclose(p.k,halves[0]["k"],atol=1e-14)
        np.testing.assert_array_equal(p.nmodes,halves[0]["nmodes"])
    else:
        previous = parent["splits"][cap+"_"+side]
        for actual,key in [(p.power.real[0],"P0"),(p.power.real[1],"P2"),(p.k,"k"),(p.nmodes,"nmodes"),(p.wnorm,"wnorm")]:
            np.testing.assert_allclose(actual,previous[key],rtol=1e-12)
    stamp = "window-"+sample+"-"+cap+"-"+side
    p.save(str(ROOT/(stamp+"-reference.npy")))
    even = [(0,0),(2,0),(4,0)]
    inputs = even + PowerSpectrumOddWideAngleMatrix.propose_out(even,wa_orders=1)
    q, qprojs, edges, expected = measure_geometry(p,r,rw)
    q.save(str(ROOT/(stamp+"-geometry.npy")))
    return build_matrix(stamp,p,q,start,parent,previous,qprojs,inputs,edges,expected)


def measure_geometry(p,r,rw):
    qprojs = [(ell,0) for ell in (0,2,4,6)] + [(ell,1) for ell in (1,3,5,7)]
    edges = np.linspace(0,np.pi*96/9000,49)
    q = CatalogSmoothWindow(randoms_positions1=r,randoms_weights1=rw,position_type="pos",
                            power_ref=p,edges=edges,projs=qprojs).poles
    expected = p.wnorm * (rw.sum()/p.attrs["sum_data_weights1"])**2
    np.testing.assert_allclose(q.wnorm,expected,rtol=1e-10)
    np.testing.assert_allclose(q.wnorm_ref,p.wnorm,rtol=1e-12)
    return q,qprojs,edges,expected


def build_matrix(stamp,p,q,start,parent,previous,qprojs,inputs,edges,expected):
    sep = np.geomspace(.01,20000,2048)
    matrix = PowerSpectrumSmoothWindowMatrix(kout=p,projsin=inputs,projsout=[(0,None),(2,None)],
        window=q,sep=sep,kin_lim=(.0001,.20),default_zero=False)
    matrix.resum_input_odd_wide_angle(los="firstpoint")
    for x,w in zip(matrix.xout,matrix.weightsout):
        np.testing.assert_allclose(x,p.k)
        np.testing.assert_array_equal(w,p.nmodes)
    assert np.isfinite(matrix.value).all()
    block_norms = {f"{pin.ell}_to_{pout.ell}":float(np.linalg.norm(block))
        for pin,row in zip(matrix.projsin,matrix.unpacked())
        for pout,block in zip(matrix.projsout,row)}
    assert len(block_norms)==6 and min(block_norms.values())>0
    matrix.save(str(ROOT/(stamp+"-matrix.npy")))
    out = dict(label=stamp,n_data=previous["n_data"],n_random=previous["n_random"],sum_random=previous["sum_random"],
        sum_data=previous["sum_data"],source_sha256={k:v for k,v in parent["checksum_sha256"].items() if stamp.split("-")[-2] in k},
        reference_wnorm=float(p.wnorm),expected_window_wnorm=float(expected),actual_window_wnorm=q.wnorm.tolist(),
        reference_random_index=0,window_projections=qprojs,q_edges=edges.tolist(),
        separation_grid=[float(sep[0]),float(sep[-1]),len(sep)],input_k_limits=[.0001,.20],
        output_k=p.k.tolist(),output_nmodes=p.nmodes.tolist(),shape=matrix.value.shape,
        block_frobenius_norms=block_norms,ordered_input_ells=[x.ell for x in matrix.projsin],
        ordered_output_ells=[x.ell for x in matrix.projsout],wide_angle="firstpoint, order 1 resummed",
        ic="Global, radial and angular integral-constraint operators omitted",
        status="Development-only, single random; resolution, normalization convergence and IC recovery untested",
        wall_seconds=time.monotonic()-start)
    (ROOT/(stamp+".json")).write_text(json.dumps(out,indent=2)+"\n")
    return dict(label=stamp,shape=matrix.value.shape,seconds=out["wall_seconds"])
