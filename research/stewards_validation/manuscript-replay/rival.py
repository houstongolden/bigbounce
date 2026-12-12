"""Direct Fourier-space check of a frozen weak wave and a competing interaction."""
from pathlib import Path
import os
import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import roots_legendre
from fourth_flow import stage


def experiment(early,end,method):
    factor = float(os.environ['SHEAR_FACTOR'])
    rows = [r.split() for r in Path(__file__).with_name('transport-window.txt').read_text().splitlines()]
    row, = [r for r in rows if r[:7]==['pair','DOP853',str(factor),'0.001','128','locked','kinetic']]
    count = int(os.environ['DIFF_GRID'])
    phase = 2*np.pi*np.arange(count)/count
    c,s = np.cos(phase),np.sin(phase)
    c3,s3 = np.cos(3*phase),np.sin(3*phase)
    n = np.array([2.,4.])[:,None]
    Cn,Sn = np.cos(n*phase),np.sin(n*phase)

    def params(t):
        return stage(t,np.zeros(14))[1]

    def flow(t,state):
        D,B,C,delta,F,G,q,u,y = params(t)
        A,p = state[:2]
        z2,r2,z4,r4,h,k = state[2:].reshape(6,5)
        z,r = np.stack([z2,z4]),np.stack([r2,r4])
        lapse = (D*r*u-((B-D)*delta+G*n*n*q)*z)/C
        dz = delta*z+D*lapse
        div = r*u+dz-B*lapse
        dr = (n*n*q*(F*z+G*lapse)-delta*div)/u
        shift = (div/n).T@Sn
        vel = ((lapse-2*z).T@Cn)*(p*u*c)-shift*A*s
        flux = -q*((2*F*z+G*lapse).T@Cn)*A*s+shift*p*u*c
        dh = u*k+2*(vel@c3)/count
        dk = (-9*F*q*h+6*(flux@s3)/count)/u
        return np.r_[p*u,-F*q*A/u,np.stack([dz[0],dr[0],dz[1],dr[1],dh,dk]).ravel()]/y

    def sample(t,x):
        F,_,q,u,y = params(t)[4:]
        pair = np.stack([x,flow(t,x)*y/(3*np.sqrt(F*q))])
        modes = pair[:,2:].reshape(2,6,5)
        warp = modes[:,0]-2*modes[:,2]
        out = 9*modes[:,4]+2*x[0]*warp
        out[1] += 2*pair[1,0]*warp[0]
        return out,y

    F,_,q,u,_ = params(early)[4:]
    scale = np.sqrt(F*q)/u
    nodes,w = roots_legendre(16)
    offsets = ((nodes[None,:]+1+2*np.arange(8)[:,None])/8-1).ravel()*.001
    weights = np.tile(w,8)
    for label,angle in [('locked',1.5491208500882307),('weak',float(row[-1]))]:
        # Columns are free tensor coordinate, free momentum, scalar mode-two
        # momentum, scalar mode-two coordinate, scalar mode-four momentum.
        initial = np.r_[np.cos(angle),scale*np.sin(angle),np.eye(6)[:,[4,5,1,0,3]].ravel()]
        ans = solve_ivp(flow,(early,end+.005),initial,method=method,dense_output=True,
                        rtol=5e-13,atol=2e-17)
        assert ans.success
        def window(center):
            obs,y = zip(*(sample(t,ans.sol(t)) for t in center+offsets),strict=True)
            wt = weights/np.array(y)
            return (np.sqrt(wt/wt.sum())[:,None,None]*np.array(obs)).reshape(-1,5)
        train = window(end)
        left,right = window(end-.004),window(end+.004)
        entry = sample(early,initial)[0]
        # Force the same initial curvature and scaled slope. Eliminate the
        # free third-harmonic pair from the fit before minimizing the residual.
        h = np.linalg.solve(entry[:,:2],entry[:,2:])
        for rule in ('free','momentum','both','entry','tensor'):
            cols = {'free':2,'momentum':3,'both':4,'entry':3,'tensor':3}[rule]
            if rule in ('entry','tensor'):
                reduced = train[:,2:]-train[:,:2]@h if rule=='entry' else train[:,2:]
                alpha = (reduced[:,0]@reduced[:,2])/(reduced[:,0]@reduced[:,0])
                pair = h[:,2]-alpha*h[:,0] if rule=='entry' else np.zeros(2)
                fit = np.r_[pair,alpha]
                sv = np.ones(1)
                if rule=='entry':
                    np.testing.assert_allclose(entry[:,:3]@fit,entry[:,4],atol=1e-13,rtol=1e-12)
            else:
                fit,_,rank,sv = np.linalg.lstsq(train[:,:cols],train[:,4],rcond=None)
                assert rank==cols
            def norms(M):
                return np.linalg.norm(M[:,4]),np.linalg.norm(M[:,4]-M[:,:cols]@fit)
            target,residual = norms(train)
            expected = float(row[11]) if label=='weak' else float(row[9])/float(row[15])
            print(method,factor,label,rule,angle,expected,sv[0]/sv[-1],target,residual,
                  *norms(left),*norms(right),np.linalg.norm(entry[:,:cols]@fit-entry[:,4]),*fit,flush=True)


def full_check(early,end,method,rhs,read):
    """Subtract full fifth-order histories using fixed DOP853 fit coefficients."""
    F,_,q,u,_ = stage(early,np.zeros(14))[1][4:]
    nodes,w = roots_legendre(16)
    times = end+((nodes[None,:]+1+2*np.arange(8)[:,None])/8-1).ravel()*.001
    wt = np.tile(w,8)/np.array([stage(t,np.zeros(14))[1][-1] for t in times])
    def evolve(state):
        out = solve_ivp(rhs,(early,times[-1]),state,method=method,t_eval=times,
                        rtol=2e-11,atol=1e-17)
        assert out.success
        values = np.stack([read(t,x)[2:] for t,x in zip(times,out.y.T,strict=True)])
        return values*np.sqrt(wt/wt.sum())[:,None]
    for line in Path(__file__).with_name('rival_frozen.txt').read_text().splitlines():
        row = line.split()
        if row[0]!='DOP853' or (row[2],row[3]) not in {
                ('locked','momentum'),('locked','entry'),('weak','free')}:
            continue
        angle = float(row[4])
        base = np.r_[np.cos(angle),np.sin(angle)*np.sqrt(F*q)/u,np.zeros(18)]
        target = base.copy()
        target[17] = 1.
        candidate = base.copy()
        candidate[18:20] = np.array(row[14:16],float)
        if len(row)>16:
            candidate[15] = float(row[16])
        norm = np.linalg.norm(evolve(target)-evolve(candidate))
        print('full',method,row[2],row[3],norm,float(row[8]),flush=True)
