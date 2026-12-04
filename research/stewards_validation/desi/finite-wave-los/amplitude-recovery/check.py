"""Independent dense-grid loss readback for both estimators and the mismatch control."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.stats import t

p=Path(__file__).resolve().parent
info=json.loads((p/'input.json').read_text())
r=json.loads((p/'recovery.json').read_text())
v=np.load(p/'powers.npz',allow_pickle=False)['coeff']
fits=np.load(p/'fits.npz',allow_pickle=False)
truth=np.array(r['truth_low_high'])
# 0.1 fNL spacing gives an independent global likelihood scout including endpoints.
grid=np.arange(-2000,2001)/10
monomial=np.array([np.ones(len(grid)),grid/100,(grid/100)**2]).T
errors=[]
for key,(ic,io) in {'field_joint':(0,0),'comparator_joint':(1,1),'mismatch_joint':(0,1)}.items():
    est=fits[key]
    for region in (0,1):
        train=v[:64,region,ic].reshape(64,3,18)
        template=train.mean(axis=0)
        weight=1/train[:,0].var(axis=0,ddof=1)
        candidates=monomial@template
        for case,f in enumerate(truth[:,region]):
            for seed in (0,17,47,95):
                y=np.array([1,f/100,(f/100)**2])@v[64+seed,region,io].reshape(3,18)
                ref=est[case,seed,region]
                loss=lambda spectrum:np.sum(weight*(spectrum-y)**2,axis=-1)
                at=loss(candidates);z=grid[np.argmin(at)]
                best=loss(np.array([1,ref/100,(ref/100)**2])@template)
                assert best<=at.min()+1e-9 and abs(z-ref)<=.051
                errors.append(abs(z-ref))
    paired=((est[1,:,1]-est[1,:,0])-(est[2,:,1]-est[2,:,0]))/2
    ci=paired.mean()+np.array([-1,1])*t.ppf(.975,95)*np.std(paired,ddof=1)/np.sqrt(96)
    np.testing.assert_allclose(ci,r['report'][key]['conditional_ci'])
assert max(info['closure_relative_max'])<2e-12
print('Independent global-loss readback:',len(errors),'fits; largest dense-grid distance',max(errors))
