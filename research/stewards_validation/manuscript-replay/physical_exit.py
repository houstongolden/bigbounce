"""Match sixth-order data against the carried state and replay from early time."""
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
from paper_check import d
from absolute_exit import evolve,measure
from tensor_five import fields,even
from sixth_modes import transfer


def local_fields(env):
    def get(keys):
        return [env[k] for k in keys.split()]
    P,L,low,high,H6,gamma,div6,rates,ce,count=get('P L low high H6 gamma div6 rates ce count')
    h,E,a,S,D,z,_,u,v=low
    H,e,b,T,J,w,_,U,V=high
    A,B=h-E,H-e
    area=H6+A*B+A**3/6
    kinetic=-2*gamma+6*a*b-4*a**3
    j0=2*P+L
    j2=2*u+v-D
    j4=2*(U-S*z)+V-J
    j6=(2*rates[:4:2]-div6)@ce-2*(S*w+T*z)
    expansion=j6-a*j4+(a*a-b)*j2+(2*a*b-a**3-gamma)*j0
    r=.4*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
    lapse=1+r*a+r**2*b+r**3*gamma
    assert np.max(abs(lapse-1))<.4
    perp=P+r*u+r**2*U+r**3*(rates[:4:2]@ce)-(r*S+r*r*T)*(r*z+r*r*w)
    axial=L+r*(v-D)+r*r*(V-J)-r**3*(div6@ce)
    sample=np.array([np.exp(r*A+r*r*B+r**3*H6),lapse**-2,(2*perp+axial)/lapse])
    target=np.array([area,kinetic,expansion])
    np.testing.assert_allclose(np.mean(sample/r**3,axis=1),target,atol=1e-14,rtol=1e-8)
    return 2*target@ce.T/count


def check(shoot,read,cut,end):
    early=d['early_phi']
    baseline=Path(__file__).with_name('absolute-exit.txt').read_text().splitlines()
    runs=[]
    for idx,(method,count) in enumerate([('DOP853',16),('Radau',32)]):
        other='Radau' if idx==0 else 'DOP853'
        def solve(lo,hi,x,solver):
            ans=solve_ivp(lambda t,z:evolve(t,z,count),(lo,hi),x,method=solver,
                          rtol=2e-11,atol=2e-19,dense_output=True)
            assert ans.success
            return ans.sol
        initial,ref,k=shoot(method,0.,'kinetic')
        _,_,e=shoot(method,0.,'expansion')
        seed=np.r_[initial,np.zeros(14)]
        carried=solve(early,end,seed,method)
        incoming=carried(cut)
        def obs(x):
            return evolve(cut,x,count,observables=True)
        target=obs(incoming)
        aim=measure(cut,incoming,count)
        mat=transfer([end],cut,incoming,other)[0]
        rows=[]
        for i,(label,state) in enumerate([('C',ref),('K',k),('E',e)]):
            if i==0:
                path=carried
            else:
                start=np.r_[state,incoming[20:]]
                f=fields(cut,start[:28],count)
                gain=f['D']*f['unit']/f['C']
                slope=-2*gain if i==1 else -f['unit']-1.5*f['b']*gain
                start[28:32:2]+=(target[0]-obs(start)[0])/2
                start[29:32:2]+=(target[i]-obs(start)[i])/slope
                err=np.max(abs((obs(start)-target)[[0,i]]))
                assert err<1e-16
                start[32]+=(aim[0]-measure(cut,start,count)[0])/9
                start[33]+=(aim[1]-measure(cut,start,count)[1])*np.sqrt(f['F']*f['q'])/(3*f['unit'])
                back=solve(cut,early,start,other)(early)
                path=solve(early,end,back,method)
                actual=path(cut)
                np.testing.assert_allclose(actual,start,rtol=2e-6,atol=2e-12)
                residual=np.max(abs((obs(actual)-target)[[0,i]]))
                signal=np.max(abs(measure(cut,actual,count)-aim))
                print(method,label,'cut change',*(start[28:32]-incoming[28:32]),
                      'early',*back[28:34],'residual',residual,signal,flush=True,file=sys.stderr)
                assert max(residual,signal)<1e-12
                np.testing.assert_allclose(read(cut,actual[:20]),read(cut,incoming[:20]),atol=1e-12,rtol=0)
            out=path(end)
            evolve(0.,path(0.),count,True)
            row=np.r_[out[28:32],read(end,out[:20]),measure(end,out,count)]
            old=np.array(baseline[4*idx+i].split()[-2:],float)
            predicted=old+(mat@(start[28:32]-incoming[28:32]) if i else 0.)
            np.testing.assert_allclose(row[-2:],predicted,rtol=1e-6,atol=1e-14)
            print(method,count,label,*row,flush=True)
            rows.append(row)
        c,u,v=np.array(rows)[:,4:].reshape(3,3,2)
        def coeff(a):
            n=a[0]@a[0]
            r=a[0]@a[1]/n
            return r,a[0]@a[2]/n+(a[1]@a[1]/n-r*r)/2
        r,b=coeff(c)
        results=[]
        for p in (u,v):
            q=np.linalg.norm(p[0]-c[0])/np.linalg.norm(c[0])
            l,j=coeff(p-c)
            results.append([q,q*(l-r),q*(j-b-r*(l-r))])
        print(method,'Q0 slope quadratic K then E',*np.ravel(results),flush=True)
        runs.append(np.r_[np.ravel(rows),np.ravel(results)])
    np.testing.assert_allclose(*runs,rtol=3e-6,atol=1e-14)
