"""Estimate the two response products with fixed linear weights on the development bands."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.linalg import block_diag
from scipy.stats import t

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE.parents[1]/'calibration'))
from covariance_package import ORDER, build
from compress_model import load_model


def run():
    fixture=HERE.parent/'synthetic-fixture'
    package=build(fixture/'training.json')
    tables,y,grid,hashes=load_model()
    assert ORDER==[f'{side}.{cap}.P{ell}.bin{i%9}' for i,(side,cap,ell,k) in enumerate(grid)]
    design=block_diag(*(table[:5].T for table in tables))
    base=np.r_[tables[0][5],tables[1][5]]
    scales=np.linalg.norm(design,axis=0)
    scaled=design/scales
    u,s,vh=np.linalg.svd(scaled,full_matrices=False)
    assert s[-1]>1e-10*s[0]
    inverse=(vh.T/s)@u.T/scales[:,None]
    weights=inverse[[4,9]]
    expected=np.eye(10)[[4,9]]
    np.testing.assert_allclose(weights@design,expected,atol=1e-9,rtol=0)
    coeff=np.array([2.3**2,2.3*(-35.),35.**2,2.3,-35.,2.6**2,2.6*50.,50.**2,2.6,50.])
    np.testing.assert_allclose(weights@(design@coeff),[-35.,50.],atol=1e-9)
    estimate=weights@(y-base)
    expanded=inverse@(y-base)
    fits=json.loads((fixture/'receipt.json').read_bytes())['identity']
    constrained=np.array([fits[side]['fnl']*(fits[side]['b']-1.6) for side in ('low','high')])
    relaxed_chi2=float(np.sum(((y-base-design@expanded)/1e4)**2))
    assert relaxed_chi2<=fits['joint_chi2']
    compare=dict(equal_weight_physical_products=constrained.tolist(),physical_chi2=fits['joint_chi2'],
                 relaxed_chi2=relaxed_chi2,physical_contrast=float(constrained[1]-constrained[0]))
    joint=weights@np.asarray(package['covariance'])@weights.T
    draws=np.loadtxt(fixture/'training.csv',delimiter=',',skiprows=1,usecols=range(1,73))
    np.testing.assert_allclose(np.cov(draws@weights.T,rowvar=False),joint,rtol=1e-11)
    df=len(draws)-1
    directions=np.array([[1.,0.],[0.,1.],[-1.,1.]])
    intervals={}
    for name,d in zip(['low','high','high_minus_low'],directions):
        central=float(d@estimate)
        se=float(np.sqrt(d@joint@d))
        half=t.ppf(.975,df)*se
        intervals[name]=dict(estimate=central,noise_sd=se,conditional_95=[central-half,central+half])
    return dict(n=len(draws),training='independent synthetic Gaussian vectors',window_sha256=hashes,
                same_weight_comparison=compare,design_condition=float(s[0]/s[-1]),joint_product_covariance=joint.tolist(),intervals=intervals)


if __name__=='__main__':
    result=run()
    (HERE/'product-contrast.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(result['intervals'])
