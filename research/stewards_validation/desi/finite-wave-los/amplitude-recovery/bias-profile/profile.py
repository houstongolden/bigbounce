"""Global compact-box fit of two tracer amplitudes to each single-sided spectrum."""
import json
from pathlib import Path
import sys
import numpy as np
from numpy.polynomial import polynomial as P
from scipy.optimize import differential_evolution

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import fit
B0=json.loads((HERE.parent/'input.json').read_text())['b']
def realroots(coef):
    scale=max(abs(coef))
    if scale==0:return []
    co=P.polytrim(coef,tol=2e-14*scale)
    return [v.real for v in P.polyroots(co) if abs(v.imag)<1e-7*(1+abs(v.real))]

def linefit(y,A,B,C,lo,hi):
    r=A-y
    return [lo,hi]+[x for x in realroots(np.array([r@B, B@B+2*(r@C),3*(B@C),2*(C@C)])) if lo<=x<=hi]

def globalfit(y,template,blim):
    # u=b/b0, v=f/100; model u² A + uv B + v² C.
    A,B,C=template
    ulo,uhi=np.array(blim)/B0
    candidates=[]
    for u in (ulo,uhi):
        candidates.extend((u,v) for v in linefit(y,u*u*A,u*B,C,-2,2))
    for v in (-2.,2.):
        candidates.extend((u,v) for u in linefit(y,v*v*C,v*B,A,ulo,uhi))
    # Interior radial profile: z=v/u, u²=N(z)/D(z).
    D=np.array([A@A,2*(A@B),B@B+2*(A@C),2*(B@C),C@C])
    N=template@y
    stationary=P.polysub(2*P.polymul(P.polyder(N),D),P.polymul(N,P.polyder(D)))
    for z in realroots(stationary):
        if abs(z)>2/ulo:continue
        M=A+z*B+z*z*C
        u2=(M@y)/(M@M)
        if u2<=0:continue
        u=np.sqrt(u2);v=u*z
        if ulo<=u<=uhi and abs(v)<=2:candidates.append((u,v))
    u,v=np.array(candidates).T
    pred=u[:,None]**2*A+(u*v)[:,None]*B+v[:,None]**2*C
    loss=np.sum((pred-y)**2,axis=1)
    idx=np.argmin(loss)
    return np.array([u[idx]*B0,v[idx]*100]),loss[idx]

def main():
    inp=np.load(HERE.parent/'powers.npz',allow_pickle=False)
    coeff=inp['coeff']
    assert np.array_equal(inp['seed'],np.r_[471000:471064,472000:472096])
    baseline=np.load(HERE.parent/'fits.npz',allow_pickle=False)
    saved={};reports={};diag={};controls={};largest_loss_gap=0.;fixed_error=0.
    bootrows=np.random.default_rng(474000).integers(96,size=(1000,96))
    for name,(index,_) in list(fit.ANALYSES.items())[:2]:
      for poles in fit.POLES:
        for bounds in ([(1,3.5),(.5,4.5)] if poles=='joint' else [(1,3.5)]):
            key=name+'_'+poles+('_wide' if bounds[0]==.5 else '')
            old=baseline[name+'_'+poles]
            est=np.empty((3,96,2,2))
            for region in range(2):
                train=coeff[:64,region,index,:,fit.POLES[poles],:].reshape(64,3,-1)
                test=coeff[64:,region,index,:,fit.POLES[poles],:].reshape(96,3,-1)
                sd=train[:,0].std(axis=0,ddof=1);T=train.mean(axis=0)/sd
                A,B,C=T
                derivative=np.stack([2*A/B0,B/100],axis=1)
                unit=derivative/np.linalg.norm(derivative,axis=0)
                diag[key+str(region)]=dict(cosine=float(unit[:,0]@unit[:,1]),
                                          unit_column_condition=float(np.linalg.cond(unit)))
                if poles=='P0' and region==0:
                    # First-bin exact level set at the noiseless (b0,0) point.
                    ratios=[]
                    for f in [-30,0,30]:
                        v=f/100
                        roots=realroots(np.array([C[0]*v*v-A[0],B[0]*v,A[0]]))
                        u=next(u for u in roots if 1<=u*B0<=3.5)
                        pred=A[0]*u*u+B[0]*u*v+C[0]*v*v
                        ratios.append([f,u*B0,pred/A[0]])
                    controls[name]=ratios
                for case,truth in enumerate(fit.TRUTHS[:,region]):
                    v=truth/100
                    obs=np.einsum('j,njk->nk',[1,v,v*v],test)/sd
                    for j,y in enumerate(obs):
                        fitpar,loss=globalfit(y,T,bounds);est[case,j,region]=fitpar
                        if case==1 and j in (0,83) and poles=='joint':
                            def cost(x):
                                u=x[0]/B0;v=x[1]/100
                                return np.sum((u*u*A+u*v*B+v*v*C-y)**2)
                            ref=differential_evolution(cost,[bounds,(-200,200)],tol=1e-11,seed=941+j)
                            gap=loss-ref.fun
                            assert abs(gap)<1e-7*(1+loss),(gap,loss)
                            largest_loss_gap=max(largest_loss_gap,abs(gap))
                        vfix=old[case,j,region]/100
                        candidates=linefit(y,A,B,C,-2,2)
                        fx=min(candidates,key=lambda x:np.sum((A+x*B+x*x*C-y)**2))
                        fixed_error=max(fixed_error,abs(fx-vfix)*100)
                        assert loss<=np.sum((A+vfix*B+vfix**2*C-y)**2)+1e-7
            saved[key]=est
            f=est[:,:,:,1];b=est[:,:,:,0]
            ss=fit.summarize(f)
            bhit=np.isclose(b,bounds[0],rtol=0,atol=1e-6)|np.isclose(b,bounds[1],rtol=0,atol=1e-6)
            fhit=np.isclose(abs(f),200,rtol=0,atol=1e-6)
            ss['bias_boundary_count']=bhit.sum(axis=(1,2)).tolist()
            ss['amplitude_boundary_count']=fhit.sum(axis=(1,2)).tolist()
            ss['any_boundary_count']=(bhit|fhit).sum(axis=(1,2)).tolist()
            ss['passes']=bool(ss['passes'] and max(ss['any_boundary_count'])/192<=.05)
            contrast=f[:,:,1]-f[:,:,0];oldcontrast=old[:,:,1]-old[:,:,0]
            target=(fit.TRUTHS[:,1]-fit.TRUTHS[:,0])[:,None]
            sq=(contrast-target)**2;osq=(oldcontrast-target)**2
            rm=np.sqrt(sq.mean(axis=1));orm=np.sqrt(osq.mean(axis=1))
            draws=np.sqrt(sq[:,bootrows].mean(axis=2))-np.sqrt(osq[:,bootrows].mean(axis=2))
            ss.update(contrast_rmse=rm.tolist(),fixed_contrast_rmse=orm.tolist(),rmse_delta=(rm-orm).tolist(),
                      rmse_delta_paired_ci=np.percentile(draws,[2.5,97.5],axis=1).T.tolist(),
                      fitted_bias_mean=b.mean(axis=1).tolist())
            reports[key]=ss
    assert fixed_error<1e-6
    # Multiplying f by λ and dividing bφ by λ preserves the full single-field spectra.
    train=coeff[:64].mean(axis=0);u=1.12
    def general(f,bphi_ratio):
        v=f*bphi_ratio/100
        return u*u*train[:,:,0]+u*v*train[:,:,1]+v*v*train[:,:,2]
    symmetry=float(abs(general(30,1)-general(60,.5)).max())
    assert symmetry==0
    result=dict(reports=reports,derivative_geometry=diag,first_bin_level_sets=controls,
        fixed_slice_max_error_fnl=fixed_error,independent_max_objective_gap=largest_loss_gap,
        product_symmetry_max_power_difference=symmetry)
    np.savez_compressed(HERE/'regional-fits.npz',**saved)
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
