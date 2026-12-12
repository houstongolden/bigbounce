"""Verify both background integrations and the geometric obstruction criterion."""
from pathlib import Path
import numpy as np

rows = [line.split() for line in Path(__file__).with_name('phase-family.txt').read_text().splitlines()]
assert len(rows)==156
samples = {}
for start in range(0,len(rows),13):
    header,*block = rows[start:start+13]
    assert header[0]=='background'
    method = header[1]
    factor,s,y,residual,direction,origin,L,ratio = map(float,header[2:])
    assert s==factor*1.7725104203235656e-6 and y>0 and residual<2e-15
    assert L>3 and ratio>0
    for lower in ('kinetic','expansion'):
        node,root,*near = [r for r in block if r[2]==lower]
        assert node[0]=='node' and root[0]=='singular'
        theta,A,g2,g4,r4,offset = map(float,[root[1],*root[3:]])
        assert abs(A)>.01 and abs(g2)<1e-13
        np.testing.assert_allclose((theta+origin)%np.pi,direction,atol=2e-14,rtol=0)
        np.testing.assert_allclose(g4,-A*ratio*L/3,rtol=1e-12,atol=0)
        np.testing.assert_allclose(offset,g4*r4,rtol=1e-11,atol=0)
        assert offset>7e-6 if lower=='kinetic' else offset< -1e-7
        assert all(r[0]=='near' for r in near)
        a = np.array([r[3:] for r in near],float)
        np.testing.assert_array_equal(a[:,0],[-1e-5,-1e-6,1e-6,1e-5])
        np.testing.assert_allclose(a[:,1]*a[:,4],-a[:,2]*a[:,3],rtol=1e-12,atol=0)
        product = a[:,0]*a[:,4]
        np.testing.assert_allclose(product,product.mean(),rtol=.004,atol=0)
        samples[method,factor,lower] = np.r_[theta,direction,g4,r4,offset,product]
errors = []
for f in (-1,0,.5,1,1.5,2):
    for lower in ('kinetic','expansion'):
        x,z = [samples[m,f,lower] for m in ('DOP853','Radau')]
        np.testing.assert_allclose(x,z,rtol=1e-7,atol=0)
        errors.append(abs(x-z))
print('Largest solver differences in angle, direction, g4, r4, offset and scaled near-root tests')
print(np.max(errors,axis=0))
