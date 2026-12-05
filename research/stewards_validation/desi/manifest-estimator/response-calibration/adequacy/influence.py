"""Localize and refit the response-product discrepancy on measured mock-1 bands."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag
from evaluate import Region, load_model, P

HERE=Path(__file__).resolve().parent


def weights(tables):
    d=block_diag(*(table[:5].T for table in tables))
    scales=np.linalg.norm(d,axis=0)
    assert np.all(scales>0)
    u,s,vh=np.linalg.svd(d/scales,full_matrices=False)
    rank=int(np.sum(s>s[0]*1e-10))
    t=np.zeros(10)
    t[[4,9]]=[-1,1]
    target=t/scales
    null_fraction=np.linalg.norm(vh[rank:]@target)/np.linalg.norm(target)
    info=dict(rank=rank,null_fraction=float(null_fraction),
              condition=float(s[0]/s[rank-1]))
    if null_fraction>1e-8:
        return None,info
    h=((vh[:rank]@target)/s[:rank])@u[:,:rank].T
    np.testing.assert_allclose(h@d,t,atol=1e-8,rtol=0)
    return h,info


def evaluate():
    tables,y,grid,windows=load_model()
    base=np.r_[tables[0][5],tables[1][5]]
    fixture=HERE.parents[1]/'synthetic-fixture/receipt.json'
    fit=json.loads(fixture.read_bytes())['identity']
    products=[]; means=[]
    for side,table in zip(['low','high'],tables):
        b,f=fit[side]['b'],fit[side]['fnl']
        v=f*(b-P)
        products.append(v)
        means.append(np.array([b*b,b*v,v*v,b,v,1.])@table)
    h,full=weights(tables)
    residual=y-np.concatenate(means)
    influence=h*residual
    gap=(h@(y-base))-(products[1]-products[0])
    np.testing.assert_allclose(influence.sum(),gap,atol=1e-9)
    axes={'latitude':np.array([r[0] for r in grid]),'cap':np.array([r[1] for r in grid]),
          'multipole':np.array([r[2] for r in grid]),'bin':np.arange(len(grid))%9}
    training=np.loadtxt(HERE.parents[1]/'synthetic-fixture/training.csv',delimiter=',',skiprows=1,usecols=range(1,73))
    groups={}; refits={}
    for kind,labels in axes.items():
        groups[kind]={}
        for key in np.unique(labels):
            mask=labels==key
            groups[kind][str(key)]=dict(signed=float(influence[mask].sum()),
                absolute_share=float(np.abs(influence[mask]).sum()/np.abs(influence).sum()))
            if kind=='latitude':
                continue
            keep=~mask
            subset=[t[:,part] for t,part in zip(tables,np.split(keep,2))]
            w,info=weights(subset)
            if w is not None:
                obs=(y-base)[keep]
                info['relaxed']=float(w@obs)
                info['relaxed_sd_synthetic']=float(np.std(training[:,keep]@w,ddof=1))
                if info['rank']!=10:
                    raise RuntimeError('estimable partial-rank fit requires reduced QR')
                physical=[]
                errors=[]
                for t,sub in zip(subset,np.split(obs,2)):
                    r=Region(t)
                    product,_,error=r.fit(r.q.T@sub/1e4,audit=True)
                    physical.append(product);errors.append(error)
                info['physical']=float(physical[1]-physical[0])
                info['gap']=info['relaxed']-info['physical']
                info['reference_solver_difference']=max(errors)
            refits[f'{kind}:{key}']=info
    with (HERE/'band-influence.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['latitude','cap','multipole','bin','k','residual','contrast_weight','contribution'])
        for i,(side,cap,ell,k) in enumerate(grid):
            writer.writerow([side,cap,ell,i%9,k,residual[i],h[i],influence[i]])
    return dict(protocol='43938f1c',window_sha256=windows,full=full,gap=gap,
                absolute_sum=float(np.abs(influence).sum()),by_group=groups,refits=refits)


if __name__=='__main__':
    d=evaluate()
    (HERE/'influence.json').write_text(json.dumps(d,indent=2,allow_nan=False)+'\n')
    print(d['by_group'])
    print({k:(r['rank'],r.get('gap')) for k,r in d['refits'].items()})
