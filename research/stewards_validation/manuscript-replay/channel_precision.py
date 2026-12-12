"""Change relative channel precision, refit, and enforce selected incoming data."""
import numpy as np


def evaluate(method,factor,label,M,entry):
    # Columns 0,1 and 4,5 span the free fifth and seventh tensor pairs.
    # Column 2 is mode-six momentum, 3 its warp, and 6 the target.
    H = [0,1,4,5]
    V = M.reshape(-1,4,7)
    # Only mode six can source channel seven here. The raw target has
    # exactly zero support in that channel before eliminating any columns.
    np.testing.assert_array_equal(V[:,2:,[0,1,6]],0.)
    np.testing.assert_array_equal(V[:,:2,[4,5]],0.)
    assert np.linalg.matrix_rank(entry[:,H])==4
    def channel(rows,cols):
        x = V[:,rows,:].reshape(-1,7)
        Q,_ = np.linalg.qr(x[:,cols],mode='reduced')
        return x-Q@(Q.T@x)
    fifth = channel(slice(0,2),[0,1])
    seventh = channel(slice(2,4),[4,5])
    np.testing.assert_allclose(seventh[:,6],0,atol=1e-15)
    y,a,b = fifth[:,6],fifth[:,2],seventh[:,2]
    alpha = a@y/(a@a)
    ratio = np.linalg.norm(b)/np.linalg.norm(a)
    mass = np.linalg.norm(M[:,6])
    floor = np.linalg.norm(y-alpha*a)/mass
    span = np.linalg.norm(alpha*a)/mass
    kin = np.linalg.solve(entry[:,H],entry[:,[2,6]])
    for weight in (0.,.001,.01,.03,.1,.3,1.,3.):
        W = (V*np.array([1.,1.,weight,weight])[None,:,None]).reshape(-1,7)
        np.testing.assert_allclose(np.linalg.norm(W[:,6]),mass,rtol=1e-14,atol=0)
        basis = H if weight else H[:2]
        def fit(cols):
            x,_,rank,sv = np.linalg.lstsq(W[:,cols],W[:,6],rcond=None)
            assert rank==len(cols)
            return np.linalg.norm(W[:,6]-W[:,cols]@x)/mass,x,sv[0]/sv[-1]
        d,p,cond = fit(basis+[2])
        broad,unrestricted,_ = fit(basis+[2,3])
        t = weight*ratio
        expected = np.hypot(floor,span*t/np.hypot(1.,t))
        np.testing.assert_allclose([d,p[-1]],[expected,alpha/(1+t*t)],rtol=1e-7,atol=1e-13)
        # Eliminate free tensors by requiring both incoming pairs to match.
        z,wave = (W[:,[2,6]]-W[:,H]@kin).T
        r = z@wave/(z@z)
        h = kin[:,1]-r*kin[:,0]
        np.testing.assert_allclose(entry[:,H]@h+entry[:,2]*r,entry[:,6],rtol=1e-11,atol=1e-13)
        matched = np.linalg.norm(wave-z*r)/mass
        fixed = fit([2])[0]
        print(method,factor,label,weight,d,broad,matched,fixed,floor,span,ratio,alpha,
              p[-1],cond,np.linalg.norm(unrestricted),flush=True)
