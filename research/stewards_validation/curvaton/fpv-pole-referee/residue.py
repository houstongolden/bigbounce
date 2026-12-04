"""Dimensionless indicial test at a classical recollapse on the FPV trajectory."""
import numpy as np
from background import run
v=run(2e-12,18)
print("turnaround field velocities",v)
n=v/np.linalg.norm(v)
gr=-2*np.outer(n,n)
fpv=gr.copy()
fpv[0,1]*=.5
fpv[1,0]*=.5
for name,A in [('GR',gr),('FPV printed',fpv)]:
    eig=np.linalg.eigvalsh(A)
    print(name,'eigenvalues',eig,'det',np.linalg.det(A),'pole residual',np.linalg.norm((2*np.eye(2)+A)@n))
    print('indices',[(1+sign*np.sqrt(1-4*eig))/2 for sign in (-1,1)])

assert np.linalg.norm((2*np.eye(2)+gr)@n)<1e-14
assert .26673<np.linalg.norm((2*np.eye(2)+fpv)@n)<.26675
assert np.isclose(np.linalg.det(fpv),3*np.prod(n*n))
