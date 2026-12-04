"""Fit each unknown single-sided spectrum; learn the mean and weights on disjoint seeds."""
import json
from pathlib import Path
import time
import numpy as np
from scipy.stats import t

HERE=Path(__file__).resolve().parent
TRUTHS=np.array([[20,20],[-30,70],[70,-30]])
ANALYSES={'field':(0,0),'comparator':(1,1),'mismatch':(0,1)}
POLES={'joint':slice(None),'P0':slice(0,1),'P2':slice(1,2)}

def estimate(train,obs):
    c0,c1,c2=train.mean(axis=0)
    sd=train[:,0].std(axis=0,ddof=1)
    assert np.all(sd>0)
    r=(c0-obs)/sd
    b,c=c1/sd,c2/sd
    a3=2*(c@c);a2=3*(b@c);a1=b@b+2*(r@c);a0=r@b
    # Global quartic minimum. f/100 is bounded to [-2,2].
    n=len(r)
    companion=np.zeros((n,3,3))
    companion[:,0,0]=-a2/a3;companion[:,0,1]=-a1/a3;companion[:,0,2]=-a0/a3
    companion[:,1,0]=1;companion[:,2,1]=1
    root=np.linalg.eigvals(companion)
    valid=(abs(root.imag)<1e-8)&(abs(root.real)<=2+1e-10)
    x=np.column_stack([np.full(n,-2.),np.full(n,2.),np.where(valid,root.real,0)])
    loss=((r[:,None,:]+x[:,:,None]*b+x[:,:,None]**2*c)**2).sum(axis=-1)
    loss[:,2:]=np.where(valid,loss[:,2:],np.inf)
    chosen=np.argmin(loss,axis=1)
    return 100*x[np.arange(n),chosen]

def recover(train,test,method,poles):
    a,b=ANALYSES[method]
    output=[]
    for region in range(2):
        training=train[:,region,a,:,POLES[poles],:].reshape(len(train),3,-1)
        cases=test[:,region,b,:,POLES[poles],:].reshape(len(test),3,-1)
        truth=TRUTHS[:,region]/100
        y=np.einsum('tc,nck->tnk',np.stack([np.ones(3),truth,truth**2],axis=1),cases)
        output.append(estimate(training,y.reshape(3*len(test),-1)).reshape(3,len(test)))
    return np.stack(output,axis=-1)

def summarize(est):
    common=est.mean(axis=2);contrast=est[:,:,1]-est[:,:,0]
    transfer=(contrast[1]-contrast[2])/2
    mean=transfer.mean();se=transfer.std(ddof=1)/np.sqrt(len(transfer))
    ci=mean+t.ppf([.025,.975],len(transfer)-1)*se
    c_bias=common.mean(axis=1)-TRUTHS.mean(axis=1)
    d_bias=contrast.mean(axis=1)-(TRUTHS[:,1]-TRUTHS[:,0])
    hits=(np.abs(est)>=200-1e-8).mean(axis=(1,2))
    passed=bool(ci[0]>=80 and ci[1]<=120 and max(abs(c_bias))<=20 and max(abs(d_bias))<=20 and max(hits)<=.05)
    out=dict(transfer=float(mean),transfer_mc_se=float(se),conditional_ci=ci.tolist(),passes=passed,
             common_bias=c_bias.tolist(),contrast_bias=d_bias.tolist(),boundary_fraction=hits.tolist())
    for key,x in [('common',common),('contrast',contrast)]:
        out[key]=dict(mean=x.mean(axis=1).tolist(),sd=x.std(axis=1,ddof=1).tolist(),
                      mc_se=(x.std(axis=1,ddof=1)/np.sqrt(x.shape[1])).tolist())
    return out

def main():
    start=time.monotonic()
    inp=np.load(HERE/'powers.npz',allow_pickle=False)
    assert np.array_equal(inp['seed'],np.r_[471000:471064,472000:472096])
    coeff=inp['coeff'];assert coeff.shape==(160,2,2,3,2,9)
    train,test=coeff[:64],coeff[64:]
    report={};fits={}
    for method in ANALYSES:
        for poles in POLES if method!='mismatch' else ['joint']:
            key=method+'_'+poles
            est=recover(train,test,method,poles)
            report[key]=summarize(est);fits[key]=est
    # Joint calibration and evaluation uncertainties with pair membership intact.
    boot={k:[] for k in ANALYSES}
    rng=np.random.default_rng(473000)
    for _ in range(256):
        rows=rng.integers(len(train),size=len(train));draw=rng.integers(len(test),size=len(test))
        for method in ANALYSES:
            est=recover(train[rows],test[draw],method,'joint')
            contrast=est[:,:,1]-est[:,:,0]
            boot[method].append(float((contrast[1]-contrast[2]).mean()/2))
    for method,b in boot.items():
        report[method+'_joint']['two_sample_bootstrap_ci']=np.percentile(b,[2.5,97.5]).tolist()
    np.savez_compressed(HERE/'fits.npz',**fits,**{'bootstrap_'+k:np.asarray(v) for k,v in boot.items()})
    (HERE/'recovery.json').write_text(json.dumps(dict(truth_low_high=TRUTHS.tolist(),
             n_train=len(train),n_eval=len(test),n_boot=256,report=report,wall_seconds=time.monotonic()-start),
             indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
