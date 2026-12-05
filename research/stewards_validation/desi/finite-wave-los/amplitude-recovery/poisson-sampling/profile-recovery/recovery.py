"""Project independent noise halves through the original mask and fit each spectrum."""
import json
import resource
import sys
import time
from pathlib import Path

import numpy as np
from scipy.ndimage import map_coordinates
from scipy.stats import poisson

from native import HERE, native_rows
sys.path.insert(0,str(HERE.parent))
from sample import fit, inject, relative, spectrum


def conditional_oracle(mesh):
    # Enumerate both independent Poisson halves for a single active noise site.
    # Their field and template have different LOS dependence and a nonzero realized mean.
    baseline = inject.measure(mesh, np.cos(.001*mesh.pos[:,0]))
    mark = np.zeros(len(mesh.w))
    mark[len(mark)//3] = 1/mesh.w[len(mark)//3]
    direction = inject.measure(mesh,mark)
    rates = [.35, .8]
    terms = []
    for rate in rates:
        n = np.arange(28)
        p = poisson.pmf(n,rate)
        terms.append([p.sum(), p@(n-rate)])
    # Bilinear expansion integrates each cross term without a mesh FFT per count.
    result = sum(terms[0][i]*terms[1][j]*spectrum(a,b)
                 for i,a in enumerate([baseline,direction]) for j,b in enumerate([baseline,direction]))
    return relative(result,spectrum(baseline,baseline))


def fitted_summary(est):
    rng = np.random.default_rng(496174)
    draws = rng.integers(64,size=(4000,64))
    def ci(v):
        return np.percentile(v,[2.5,97.5]).tolist()
    output = {}
    for case,truth in enumerate([0.,100.]):
        for method,label in enumerate(['field','comparator']):
            # axes phase, geometry; the two fits share a continuous phase
            delta = est[:,case,:,1,method]-est[:,case,:,0,method]
            err = delta-truth
            rms = np.sqrt((err**2).mean(axis=0))
            boots = err[draws]
            rms_boot = np.sqrt((boots**2).mean(axis=1))
            rows = {}
            for g,kind in enumerate(['native','support','continuous']):
                bci = ci(boots[:,:,g].mean(axis=1))
                hits = int(np.sum(abs(est[:,case,g,:,method])>=200-1e-8))
                rows[kind] = dict(mean_contrast=delta[:,g].mean(),rmse=rms[g],
                    mean_error_ci=bci,bound_hits_of_128=hits,recovery=bool(bci[0]>=-20 and bci[1]<=20 and hits/128<=.05))
            paired_ci = ci((boots[:,:,0]-boots[:,:,1]).mean(axis=1))
            ratio_ci = ci(rms_boot[:,0]/rms_boot[:,1])
            rows['paired'] = dict(mean_difference=(err[:,0]-err[:,1]).mean(),mean_ci=paired_ci,
                rmse_difference=rms[0]-rms[1],rmse_difference_ci=ci(rms_boot[:,0]-rms_boot[:,1]),
                rmse_ratio=rms[0]/rms[1],rmse_ratio_ci=ratio_ci,
                comparable=bool(paired_ci[0]>=-20 and paired_ci[1]<=20 and ratio_ci[0]>=.8 and ratio_ci[1]<=1.25
                                and max(rows[k]['bound_hits_of_128'] for k in ['native','support'])/128<=.05))
            output[f'{int(truth)}_{label}'] = rows
    return output


def run(cache):
    start = time.monotonic()
    support,_ = inject.masks()
    data = native_rows(cache)
    occ = json.loads((HERE.parent/'occupancy.json').read_text())
    native = []
    for name in ['low','high']:
        rows = data[name]
        assert len(rows)==occ[name]['raw_objects'] and np.isclose(rows[:,3].sum(),occ[name]['data_sum'],rtol=1e-12)
        assert np.isclose(rows[:,3]@rows[:,3],occ[name]['data_squared_sum_inferred'],rtol=1e-10)
        native.append(inject.angular.Mesh(rows))
    oracle = conditional_oracle(support[0]); assert oracle<1e-10
    n,box = inject.N,inject.BOX
    axis=2*np.pi*np.fft.fftfreq(n,d=box/n)
    k=np.sqrt(axis[:,None,None]**2+axis[None,:,None]**2+axis[None,None,:n//2+1]**2)
    keep=(k>0)&(k<=inject.KMAX)
    ks,inv=np.unique(k[keep],return_inverse=True)
    pk,m=inject.model.physical_transfer(ks,inject.model.Z)
    kernels={}
    for f in [0,-30,70]:
        sm=np.zeros_like(k)
        sm[keep]=(np.sqrt(pk/(box/n)**3)*(inject.model.B+f*inject.BPHI/m))[inv]
        kernels[f]=sm
    archived=np.load(HERE.parents[1]/'powers.npz')
    coeff=archived['coeff']
    seeds=np.arange(472000,472064)
    assert np.array_equal(archived['seed'][64:128],seeds)
    targets=np.array([[0,0],[-30,70]])
    # phase, case, geometry, region, estimator, pole, shell
    powers=np.empty((64,2,3,2,2,2,9))
    zero_error=0.; min_intensity=np.inf
    for j,phase in enumerate(seeds):
        modes=np.fft.rfftn(np.random.default_rng(phase).normal(size=(n,n,n)))
        for ci,pair in enumerate(targets):
            for region,f in enumerate(pair):
                mesh=support[region]
                grid=np.fft.irfftn(modes*kernels[f],s=(n,n,n),axes=(0,1,2))
                def interpolate(geometry):
                    return map_coordinates(grid,((geometry.pos/box+.5)*n).T,order=3,mode='grid-wrap')
                delta=interpolate(mesh)
                common=inject.measure(mesh,delta)
                powers[j,ci,2,region]=spectrum(common,common)
                x=f/100
                expect=np.einsum('p,epbk->ebk',[1,x,x*x],coeff[64+j,region])
                zero_error=max(zero_error,relative(powers[j,ci,2,region],expect))
                assert zero_error<1e-10
                d=occ[['low','high'][region]]['d_scalar']
                for g,(geometry,field,density) in enumerate([(native[region],interpolate(native[region]),1.),(mesh,delta,d)]):
                    intensity=1+field
                    min_intensity=min(min_intensity,intensity.min())
                    assert min_intensity>=0
                    mu=density*intensity/2
                    halves=[]
                    for h in range(2):
                        rng=np.random.default_rng(np.random.SeedSequence([496173,phase,ci,region,g,h]))
                        noise=2*(rng.poisson(mu)-mu)/density
                        halves.append((common[0]+geometry.deposit(noise),common[1]+mesh.mask*(geometry.w@noise)))
                    powers[j,ci,g,region]=spectrum(*halves)
    est=np.empty((64,2,3,2,2))
    for region in range(2):
        for method in range(2):
            train=coeff[:64,region,method].reshape(64,3,-1)
            obs=powers[:,:,:,region,method].reshape(-1,18)
            est[:,:,:,region,method]=fit.estimate(train,obs).reshape(64,2,3)
    np.savez_compressed(HERE/'fits.npz',seeds=seeds,targets=targets,powers=powers,estimates=est)
    out=dict(report=fitted_summary(est),max_zero_noise_error=zero_error,conditional_oracle_error=oracle,
             minimum_intensity=min_intensity,n=64,seconds=time.monotonic()-start,
             cpu_seconds=time.process_time(),peak_rss_macos_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    (HERE/'results.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(Path(sys.argv[1]))
