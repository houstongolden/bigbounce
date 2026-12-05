"""Independent complex-mode reference for first-point cross-power and its variance."""
import json
from pathlib import Path

import numpy as np

rng = np.random.default_rng(884613)
# Pairs can land in the same nearest grid cell but keep different sight lines.
n = 6
xyz = np.array([[.51,.51,.51],[1.48,.51,1.48],[.51,1.48,1.48],
                [1.4,2.3,.1],[2.2,.6,-1.1],[-.9,-2.1,.55],[.2,-2.,2.1]])
grid = np.rint(xyz).astype(int)
iv = np.array([[1,0,0],[0,1,0],[0,0,1],[1,1,0],[1,0,1],[0,1,1]])
iv = np.concatenate([iv, -iv])
kg = iv/np.linalg.norm(iv,axis=1,keepdims=True)
site = np.exp(-2j*np.pi*(grid@iv.T)/n)
coeff0 = np.tile(np.repeat([.2,-.6],3),2)/6
coeff2 = np.tile(np.repeat([1.1,.9],3),2)/6
w = np.array([.03,.22,.08,.15,.32,.12,.08])
weight = np.array([.3,.9,.6,.5,.8,.14,.25])
rate = np.array([.45,.7,.8,.6,.5,.16,1.14])
noise = weight**2*rate

def quad(points):
    ray = points/np.linalg.norm(points,axis=1,keepdims=True)
    return 2.5*(3*(ray@kg.T)**2-1)*site

def kernel(a,b):
    return np.real((a*coeff0)@a.conj().T + ((b*coeff2)@a.conj().T+(a*coeff2)@b.conj().T)/2)

def var(matrix):
    return noise@(matrix**2)@noise

u = quad(xyz)
p = np.eye(len(w))-np.outer(np.ones(len(w)),w)
centered_site, centered_quad = (p@x for x in [site,u])
k = kernel(centered_site,centered_quad)
np.testing.assert_allclose(k,p@kernel(site,u)@p.T,atol=2e-15)
np.testing.assert_allclose(w@k,0.,atol=1e-15)
expected = var(k)
wrong_orientation = var(p.T@kernel(site,u)@p)
wrong_los = var(kernel(centered_site,p@quad(grid)))

# Evaluate spectra independently of the dense matrix on every draw.
def draws(batch):
    x,y = (weight*(rng.poisson(rate,(batch,len(w)))-rate) for _ in range(2))
    def fields(z):
        raw = z @ site
        statistic = z @ u
        zsum = z.sum(axis=1)[:,None]
        return raw-zsum*(w@site),statistic-zsum*(w@u)
    a,b=fields(x); c,d=fields(y)
    score=np.real((a*c.conj())@coeff0 + ((b*c.conj()+a*d.conj())/2)@coeff2)
    np.testing.assert_allclose(score,np.einsum('ij,jk,ik->i',x,k,y),rtol=1e-12,atol=2e-14)
    return score

samples=np.concatenate([draws(1024) for _ in range(256)])
mc=np.mean(samples**2)
se=np.std(samples**2,ddof=1)/np.sqrt(len(samples))
z=(mc-expected)/se
assert abs(z)<5
assert abs(wrong_los/expected-1)>.02 and abs(wrong_orientation/expected-1)>.02
receipt=dict(seed=884613,n_draws=len(samples),analytic_variance=expected,mc_second_moment=mc,
             mc_second_moment_se=se,z=z,wrong_center_ratio=wrong_orientation/expected,
             wrong_voxel_los_ratio=wrong_los/expected)
print(json.dumps(receipt,indent=2))
