"""Observed NGC low, one-change-at-a-time development convergence of convolved spectra."""
import hashlib
import json
from pathlib import Path
import resource
import time

from astropy.coordinates import SkyCoord
from astropy.io import fits
import numpy as np
from pypower import CatalogSmoothWindow, PowerSpectrumMultipoles, PowerSpectrumSmoothWindow, PowerSpectrumSmoothWindowMatrix
from pypower.wide_angle import PowerSpectrumOddWideAngleMatrix

ROOT = Path(__file__).resolve().parent
STEM = 'window-observed-NGC-low'
META = json.loads((ROOT/(STEM+'.json')).read_text())
EVEN = [(0,0),(2,0),(4,0)]
INPUTS = EVEN + PowerSpectrumOddWideAngleMatrix.propose_out(EVEN,wa_orders=1)


def refined_window(p):
    name = 'QSO_NGC_0_clustering.ran.fits'
    path = ROOT.parent/'observed-modes'/name
    with path.open('rb') as fp:
        assert hashlib.file_digest(fp,'sha256').hexdigest()==META['source_sha256'][name]
    pos = np.empty((META['n_random'],3))
    wt = np.empty(len(pos))
    zgrid = np.linspace(0,2.1,21001)
    inv = 2997.92458/np.sqrt(.315*(1+zgrid)**3+.685)
    rgrid = np.r_[0.,np.cumsum((inv[1:]+inv[:-1])*np.diff(zgrid)/2)]
    i=0
    with fits.open(path,memmap=True) as hdus:
        table = hdus[1].data
        for off in range(0,len(table),200000):
            rows = table[off:off+200000]
            sky = SkyCoord(rows['RA'],rows['DEC'],unit='deg')
            z = rows['Z']
            keep = (abs(sky.galactic.b.deg)<=40)&(z>.8)&(z<2.1)
            end = i + keep.sum()
            pos[i:end] = np.interp(z[keep],zgrid,rgrid)[:,None] * sky[keep].cartesian.xyz.value.T
            wt[i:end] = rows['WEIGHT'][keep].astype(float)*rows['WEIGHT_FKP'][keep].astype(float)
            i=end
    assert i==len(pos)
    np.testing.assert_allclose(wt.sum(),META['sum_random'],rtol=1e-12)
    edges = np.arange(65)*(np.pi*96/9000/48)
    q = CatalogSmoothWindow(randoms_positions1=pos,randoms_weights1=wt,position_type='pos',
        power_ref=p,nmesh=128,edges=edges,projs=META['window_projections']).poles
    np.testing.assert_allclose(q.wnorm,META['expected_window_wnorm'],rtol=1e-10)
    q.save(str(ROOT/'convergence-mesh128-geometry.npy'))
    return q


def make_matrix(q,p,sep):
    m = PowerSpectrumSmoothWindowMatrix(kout=p,projsin=INPUTS,projsout=[(0,None),(2,None)],
            window=q,sep=sep,kin_lim=(.0001,.20),default_zero=False)
    m.resum_input_odd_wide_angle(los='firstpoint')
    for k,counts in zip(m.xout,m.weightsout):
        np.testing.assert_array_equal(k,p.k)
        np.testing.assert_array_equal(counts,p.nmodes)
    assert np.isfinite(m.value).all()
    return m


def theory(k,ell,kind):
    # Smooth BBKS CDM transfer, zero-baryon shape proxy. All amplitudes are diagnostic.
    x = k/(.315*.6736)
    transfer = np.log1p(2.34*x)/(2.34*x)*(1+3.89*x+(16.1*x)**2+(5.46*x)**3+(6.71*x)**4)**(-.25)
    pk = 1e6*k**.9649*transfer**2
    b,f = 2.4,.93
    if kind=='kaiser':
        return pk*{0:b*b+2*b*f/3+f*f/5,2:4*b*f/3+4*f*f/7,4:8*f*f/35}[ell]
    return pk*(.01/k)**2/transfer*{0:2*b+2*f/3,2:4*f/3,4:0.}[ell]


def predictions(matrix):
    return {kind:np.stack(matrix.dot([theory(k,p.ell,kind) for p,k in zip(matrix.projsin,matrix.xin)],unpack=True))
        for kind in ('kaiser','scale_dependent_bias_derivative')}


def main():
    start=time.monotonic()
    p=PowerSpectrumMultipoles.load(str(ROOT/(STEM+'-reference.npy')))
    old=PowerSpectrumSmoothWindow.load(str(ROOT/(STEM+'-geometry.npy')))
    baseline=PowerSpectrumSmoothWindowMatrix.load(str(ROOT/(STEM+'-matrix.npy')))
    new=refined_window(p)
    sep=np.geomspace(.01,20000,2048)
    base_pred=predictions(baseline)
    runs={'baseline':base_pred}
    for name,q,s in [('mesh128_fixed_q',new[:47],sep),('mesh128_full_q',new,sep),
          ('fftlog4096',old,np.geomspace(.01,20000,4096)),
          ('separation_max40000',old,np.geomspace(.01,40000,2146))]:
        if q is not old and q is not new:
            np.testing.assert_array_equal(q.volume,new.volume[:len(q.k)])
            np.testing.assert_array_equal(q.edges[0],old.edges[0][:-1])
            assert old.nmodes[-1]==0 and np.all(old.nmodes[:-1]>0)
            assert q.nmodes.sum()==old.nmodes.sum()
        runs[name]=predictions(make_matrix(q,p,s))
    comparisons={}
    for a,b in [('baseline','mesh128_fixed_q'),('mesh128_fixed_q','mesh128_full_q'),
                ('baseline','fftlog4096'),('baseline','separation_max40000')]:
        pair={}
        for kind in base_pred:
            ref,other=runs[a][kind],runs[b][kind]
            assert np.all(np.abs(ref)>1.e-12)
            pct=100*(other-ref)/np.abs(ref)
            pair[kind]={'signed_percent_by_ell':pct.tolist(),
                'max_abs_pct_per_ell':np.max(abs(pct),axis=1).tolist(),
                'rms_diff_over_rms_ref_percent':(100*np.sqrt(np.sum((other-ref)**2,axis=1)/np.sum(ref**2,axis=1))).tolist()}
        comparisons[a+'__'+b]=pair
    result=dict(subset=STEM,output_ell=[0,2],k=p.k.tolist(),nmodes=p.nmodes.tolist(),
        sample_sha256=META['source_sha256'],random_index=0,n_random=META['n_random'],
        reference_wnorm=float(p.wnorm),window_wnorm=float(new.wnorm[0]),
        baseline_window_kmax=float(old.edges[0][-2]),refined_window_kmax=float(new.edges[0][-2]),
        baseline_window_modes=int(old.nmodes.sum()),fixed_q_refined_window_modes=int(new.nmodes[:47].sum()),
        baseline_refined_mode_redistributions=(new.nmodes[:47]-old.nmodes[:-1]).tolist(),
        predictions={name:{kind:arr.tolist() for kind,arr in preds.items()} for name,preds in runs.items()},
        comparisons=comparisons,wall_seconds=time.monotonic()-start,peak_rss_macos_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (ROOT/'convergence.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
