"""Propagate an isotropic canonical Gaussian state in two field frames."""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import block_diag

KAPPA, RHO, AB = 2., 7., 1.3
TB = (3*KAPPA*RHO)**-.5
C = AB**3/TB
I = np.eye(2)
O = np.zeros((2,2))
J = np.block([[O,I],[-I,O]])
X = np.linspace(-1,1,65)


def error(a,b):
    return float(np.max(abs(a-b))/max(1.,np.max(abs(b))))


def solve(k, coeff, rot, cosmic=False, tight=True):
    n = rot[:,0]
    if cosmic:
        momentum = AB**3*np.sqrt(2*RHO)*n
        counts = np.array([[18,coeff],[coeff,18]])
        def rhs(t,y):
            u = t/TB
            scale = AB*(1+u*u)**(1/6)
            H = u/(3*TB*(1+u*u))
            invpi2 = KAPPA**2*(3/(KAPPA*RHO))*(1+u*u)/(36*scale**4)
            M = np.outer(momentum,momentum)*(3*KAPPA/scale**6-counts*(momentum@momentum)*invpi2/scale**8)
            q,v = y.reshape(4,4).reshape(2,2,4)
            return np.vstack([v,-3*H*v-((k*AB/TB/scale)**2*I+M)@q]).ravel()
        t = TB*np.sinh(X)
        a3 = AB**3*np.cosh(X)
        initial = block_diag(I,I/a3[0])
        method, tol = 'RK45', 1e-11
    else:
        L = (18-coeff)/9*n[0]*n[1]*np.array([[0.,1.],[1.,0.]])
        def rhs(x,y):
            q,p = y.reshape(2,2,4)
            return np.vstack([p/C,-C*(k*k*np.cosh(x)**(4/3)*I+L)@q]).ravel()
        t,initial = X,np.eye(4)
        method, tol = 'DOP853', 1e-12 if tight else 1e-10
    sol=solve_ivp(rhs,(t[0],t[-1]),initial.ravel(),t_eval=t,method=method,rtol=tol,atol=tol/100)
    assert sol.success
    mat=sol.y.T.reshape(-1,4,4).copy()
    if cosmic:
        mat[:,2:,:] *= a3[:,None,None]
    return mat


def run():
    report=[]
    checks={k:0. for k in ['symplectic','mode_wronskian','mode_isotropy','full_vs_reduced','tolerance',
                             'initial_physical_covariance','control_frame_covariance']}
    def check(name,val):
        checks[name]=max(checks[name],float(val))
    for k in [.1,1.,3.]:
        omega=k*np.cosh(1.)**(2/3)
        state=np.vstack([I/np.sqrt(2*C*omega),-1j*np.sqrt(C*omega/2)*I])
        for coeff in [9,18]:
            pair=[]
            for angle in [0.,np.pi/4]:
                R=np.array([[np.cos(angle),-np.sin(angle)],[np.sin(angle),np.cos(angle)]])
                R4=block_diag(R,R)
                path=solve(k,coeff,R)
                full=solve(k,coeff,R,cosmic=True)
                coarse=solve(k,coeff,R,tight=False)
                covs=[]
                for T,F,A in zip(path,full,coarse,strict=True):
                    check('full_vs_reduced',error(F,T));check('tolerance',error(A,T))
                    check('symplectic',max(error(S.T@J@S,J) for S in [T,F]))
                    modes=T@R4@state
                    check('mode_wronskian',error(modes.conj().T@J@modes,-1j*I))
                    check('mode_isotropy',error(modes.T@J@modes,O))
                    covs.append(R4.T@(modes@modes.conj().T).real@R4)
                covs=np.array(covs)
                check('initial_physical_covariance',error(covs[0],(state@state.conj().T).real))
                pair.append(covs)
            if coeff==18:check('control_frame_covariance',error(pair[0],pair[1]))
            endpoints=[]
            for covs in pair:
                qcov=covs[-1,:2,:2]
                endpoints.append(dict(trace=np.trace(qcov),longitudinal=qcov[0,0],entropy=qcov[1,1],
                                      eigenvalues=np.linalg.eigvalsh(qcov).tolist()))
            report.append(dict(K=k,mixed=-coeff,aligned=endpoints[0],rotated=endpoints[1],
                fractional_trace_change=endpoints[1]['trace']/endpoints[0]['trace']-1))
    assert max(checks.values())<1e-8
    result=dict(cases=report,checks=checks,noncancellation=any(r['mixed']==-9 and
                abs(r['fractional_trace_change'])>1e-6 for r in report))
    (Path(__file__).parent/'results.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run()
