"""Paired Poisson splits on the frozen mock1 selection. Run from any directory."""
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.stats import t

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fit
import inject


def spectrum(left, right):
    field, mean = left
    other, other_mean = right
    def cross(a, b):
        return (inject.power(a, b) + inject.power(b, a)) / 2
    return inject.shell(np.stack([cross(field - mean, other - other_mean),
                                 cross(field, other) - cross(mean, other_mean)]))


def relative(a, b):
    return float(np.max(abs(a-b)) / np.max(abs(b)))


def run():
    start = time.monotonic()
    geom, metadata = inject.masks()
    n, box = inject.N, inject.BOX
    axis = 2*np.pi*np.fft.fftfreq(n, d=box/n)
    k = np.sqrt(axis[:, None, None]**2 + axis[None, :, None]**2 + axis[None, None, :n//2+1]**2)
    keep = (k > 0) & (k <= inject.KMAX)
    ks, inverse = np.unique(k[keep], return_inverse=True)
    pk, transfer = inject.model.physical_transfer(ks, inject.model.Z)
    kernels = []
    for f in [-30, 70]:
        kernel = np.zeros_like(k)
        kernel[keep] = (np.sqrt(pk/(box/n)**3)*(inject.model.B+f*inject.BPHI/transfer))[inverse]
        kernels.append(kernel)
    archived = np.load(HERE.parent/'powers.npz')
    seeds = archived['seed'][64:96]
    assert np.array_equal(seeds, np.arange(472000,472032))
    coeff = archived['coeff']
    names = ['linear','clipped','cross_1','auto_1','cross_0.1','auto_0.1']
    observations = np.empty((len(names),len(seeds),2,2,2,9))
    counts = np.zeros((len(seeds),2,2,2), dtype=np.int64)
    clipped = np.zeros((len(seeds),2), dtype=np.int64)
    max_linear_error = max_cross_error = 0.
    for j, seed in enumerate(seeds):
        modes = np.fft.rfftn(np.random.default_rng(seed).normal(size=(n,n,n)))
        for region, mesh in enumerate(geom):
            grid = np.fft.irfftn(modes*kernels[region], s=(n,n,n), axes=(0,1,2))
            mark = map_coordinates(grid, ((mesh.pos/box+.5)*n).T, order=3, mode='grid-wrap')
            u = np.maximum(0,1+mark)
            clipped[j,region] = (1+mark<0).sum()
            for index, field in enumerate([mark, u-1]):
                v = inject.measure(mesh,field)
                observations[index,j,region] = spectrum(v,v)
            x = [-.3,.7][region]
            expected = np.einsum('p,epbk->ebk',[1,x,x*x],coeff[64+j,region])
            max_linear_error = max(max_linear_error,relative(observations[0,j,region],expected))
            for h, d in enumerate([1.,.1]):
                halves = []
                for half in range(2):
                    rng = np.random.default_rng(np.random.SeedSequence([seed,region,h,half]))
                    draw = rng.poisson(d*u/2)
                    counts[j,region,h,half] = draw.sum()
                    halves.append(inject.measure(mesh,2*draw/d-1))
                a,b = halves
                cross = spectrum(a,b)
                observations[2+2*h,j,region] = cross
                observations[3+2*h,j,region] = spectrum(a,a)
                if j==0:
                    plus = tuple(x+y for x,y in zip(a,b))
                    minus = tuple(x-y for x,y in zip(a,b))
                    max_cross_error = max(max_cross_error,relative((spectrum(plus,plus)-spectrum(minus,minus))/4,cross))
    assert max(max_linear_error,max_cross_error)<1e-10
    estimates = np.empty((len(names),len(seeds),2,2))
    for index in range(len(names)):
        for region in range(2):
            for method in range(2):
                train = coeff[:64,region,method].reshape(64,3,-1)
                obs = observations[index,:,region,method].reshape(len(seeds),-1)
                estimates[index,:,region,method] = fit.estimate(train,obs)
    report = {}
    for method,label in enumerate(['field','comparator']):
        contrast = estimates[:,:,1,method]-estimates[:,:,0,method]
        rms = np.sqrt(((contrast-100)**2).mean(axis=1))
        report[label] = {}
        for i,name in enumerate(names):
            effect = contrast[i]-contrast[1]
            spread = effect.std(ddof=1)
            ci = effect.mean()+t.ppf([.025,.975],len(effect)-1)*spread/np.sqrt(len(effect))
            hits = int((abs(estimates[i,:,:,method])>=200-1e-8).sum())
            row = dict(mean_contrast=contrast[i].mean(),rmse=rms[i],paired_shift=effect.mean(),
                       paired_ci=ci.tolist(),paired_sd=spread,boundary_hits_of_64=hits)
            if name.startswith('cross'):
                row['passes'] = bool(ci[0]>=-20 and ci[1]<=20 and rms[i]<=1.5*rms[1] and hits/64<=.05)
            report[label][name] = row
    np.savez_compressed(HERE/'draws.npz',names=names,seeds=seeds,estimates=estimates,
                        observations=observations,counts=counts,clipped=clipped)
    (HERE/'results.json').write_text(json.dumps(dict(report=report,selection=metadata,
        clipped_sites=clipped.sum(axis=0).tolist(),mean_pooled_counts=counts.sum(axis=-1).mean(axis=0).tolist(),
        max_linear_error=max_linear_error,max_cross_error=max_cross_error,wall_seconds=time.monotonic()-start,
        process_cpu_seconds=time.process_time(),peak_rss_macos_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
        indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run()
