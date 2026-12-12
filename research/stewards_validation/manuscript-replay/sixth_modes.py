"""Independent linear response of the seventh-order readout to free scalar pairs."""
import numpy as np
from scipy.integrate import solve_ivp
from fourth_flow import stage


def transfer(times,early,initial,method):
    # Columns excite z2, p2, z4, p4 at order six. No Fourier grid or higher-order sources.
    def rhs(t,state):
        A,p = state[:2]
        args,params = stage(t,np.r_[A,p,np.zeros(12)])
        D,B,C,delta,F,G,q,unit,y = params
        v = p*unit
        z2,p2,z4,p4,h,k = state[2:].reshape(6,4)
        dh = unit*k
        dk = -9*F*q*h/unit
        parts = []
        for n,z,r,sign in [(2,z2,p2,1),(4,z4,p4,-1)]:
            lapse = (D*r*unit-((B-D)*delta+G*n*n*q)*z)/C
            rate = delta*z+D*lapse
            div = r*unit+rate-B*lapse
            parts.extend([rate,(n*n*q*(F*z+G*lapse)-delta*div)/unit])
            dh = dh + v*(lapse-2*z)/2 + sign*A*div/(2*n)
            dk = dk + 3*(-sign*q*A*(2*F*z+G*lapse)/2+div*v/(2*n))/unit
        return np.r_[v,-F*q*A/unit,np.array([*parts,dh,dk]).ravel()]/y

    def read(t,state):
        params = stage(t,np.zeros(14))[1]
        freq = 3*np.sqrt(params[4]*params[6])
        z = np.stack([state,rhs(t,state)*params[-1]/freq])
        fields = z[:,2:].reshape(2,6,4)
        warp = fields[:,0]-2*fields[:,2]
        out = 9*fields[:,4]+2*state[0]*warp
        out[1] += 2*z[1,0]*warp[0]
        return out

    state = np.r_[initial[:2],np.eye(4).ravel(),np.zeros(8)]
    state[-8:-4] -= read(early,state)[0]/9
    pars = stage(early,np.zeros(14))[1]
    state[-4:] -= read(early,state)[1]*np.sqrt(pars[4]*pars[6])/(3*pars[7])
    np.testing.assert_allclose(read(early,state),0.,atol=1e-12)
    ans = solve_ivp(rhs,(early,times[-1]),state,method=method,t_eval=times,rtol=3e-12,atol=2e-19)
    assert ans.success
    return np.stack([read(t,x) for t,x in zip(times,ans.y.T,strict=True)])


def challenge(theta,second,state,method,early,times,integrate,values,cache):
    if theta not in cache:
        cache[theta] = transfer(times,early,state,method)
    matrix = cache[theta]
    for label,indices in [('pair',[0,2]),('triple',[0,1,2])]:
        T = matrix[indices].reshape(-1,4)
        target = values[indices,2:].ravel()
        h,_,rank,sv = np.linalg.lstsq(T,-target,rcond=None)
        trial = state.copy()
        trial[24:28] = h
        after = integrate(trial)
        predicted = values[:,2:]+matrix@h
        error = np.max(np.abs(predicted-after[:,2:]))
        old = np.linalg.norm(target)
        new = np.linalg.norm(after[indices,2:])
        print(method,theta,second,label,rank,sv[0]/sv[-1],*h,old,new,
              np.linalg.norm(after[1,2:]),error,flush=True)
        assert rank==4 and error<1e-10
        np.testing.assert_allclose(after[:,:2],values[:,:2],rtol=0,atol=1e-12)


def replay(theta,second,state,method,times,integrate,values):
    from pathlib import Path
    for line in Path(__file__).with_name('modes-fits.txt').read_text().splitlines():
        row = line.split()
        if row[0]!='DOP853' or float(row[1])!=theta or row[2]!=second:
            continue
        trial = state.copy()
        trial[24:28] = np.array(row[6:10],float)
        after = integrate(trial)
        np.testing.assert_allclose(after[:,:2],values[:,:2],rtol=0,atol=1e-12)
        for t,x,z in zip(times,values,after,strict=True):
            print(method,theta,second,row[3],t,*z[2:],np.linalg.norm(z[:2]),
                  np.linalg.norm(x[2:]),flush=True)
