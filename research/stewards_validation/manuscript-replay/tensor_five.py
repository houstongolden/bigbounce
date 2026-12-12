"""Absolute fifth-order standing tensor in the Table III convention."""
from functools import lru_cache
import numpy as np
from scipy.integrate import solve_ivp
from fourth_flow import stage, response, project
from volume_four import rates
from paper_check import d

modes = np.array([1.,3.,5.])
even = np.array([2.,4.])


@lru_cache(None)
def mesh(count):
    assert count >= 16
    phase = np.outer(np.arange(1,6),np.arange(count)*2*np.pi/count)
    return np.cos(phase),np.sin(phase)


def fields(t,x,count):
    # 0:20 follows quintic.py. 20:24 is the fourth-order mean. The last
    # pairs 24:26 and 26:28 are fifth-order tensor modes one and five.
    lower,mean_lapse = rates(t,np.r_[x[:14],x[20:24]],count)
    args,params = stage(t,x)
    D,B,C,delta,F,G,q,unit,y=params
    P,L,X,g,V,b,_,w,E,a0,a2,xi,Z,zd,wd,ed,v,p1,p3,A,t1,t3=args
    src=project(args)
    scalar=response(x[14:18],src,params)
    div=x[15:18:2]*unit+scalar[:4:2]-B*scalar[4:]-src[:,2]
    c,s=mesh(count)
    co,so,ce,se=c[::2],s[::2],c[1::2],s[1::2]
    h=w+2*Z*c[1]
    r=h-2*E
    alpha=a0+a2*c[1]
    beta=mean_lapse+scalar[4:]@ce
    H4=x[20]+2*x[14:18:2]@ce
    R4=H4-2*x[21]
    shift=xi*s[1]/2
    shift4=(div/even)@se
    U,T=v*c[0],-A*s[0]
    U3,T3=p1*c[0]+p3*c[2],-t1*s[0]-3*t3*s[2]
    coords=x[[24,18,26]]
    momenta=x[[25,19,27]]
    U5,T5=unit*momenta@co,-(modes*coords)@so
    velocity=U5+(alpha-h)*U3+(beta-H4+h*h/2-alpha*h)*U+shift*T3+shift4*T
    grad=F*T5+(F*r+G*alpha)*T3+(F*(R4+r*r/2)+G*(beta+alpha*r)+15*(F-1)*alpha**2)*T
    flux=q*grad+shift*U3+shift4*U
    du=2*(co@velocity)/count
    dp=2*modes*(so@flux)/(unit*count)
    tensor=np.column_stack([du,dp])/y
    result=np.r_[lower[:14],scalar[:4]/y,tensor[1],lower[14:],tensor[0],tensor[2]]
    return locals()


def audit(env,old):
    def get(keys):
        return [env[k] for k in keys.split()]
    t,x,result,du,dp,co,so,unit,q,X,E = get('t x result du dp co so unit q X E')
    h,H4,alpha,beta,shift,shift4,U,U3,U5,T,T3,T5 = get('h H4 alpha beta shift shift4 U U3 U5 T T3 T5')
    np.testing.assert_allclose(result[:20],old(t,x[:20]),rtol=1e-9,atol=2e-14)
    z=.2*np.exp(2j*np.pi*np.arange(32)[:,None]/32)
    N=1+z*alpha+z*z*beta
    W=z*h+z*z*H4
    S=z*shift+z*z*shift4
    axial=z*E+z*z*x[21]
    assert np.max(abs(N-1))<.5
    u=U+z*U3+z*z*U5
    g=T+z*T3+z*z*T5
    vel=N*np.exp(-W)*u+S*g
    current=q*np.exp(W-2*axial)*(N+2e6*X**3/N**5)*g+S*u
    exact=np.array([2*np.mean(vel/z**2,axis=0)@co.T/co.shape[1],
                    2*modes*(np.mean(current/z**2,axis=0)@so.T)/(unit*so.shape[1])])
    np.testing.assert_allclose(exact,[du,dp],rtol=1e-7,atol=2e-17)


def check(shoot,old,read,cut,end):
    from pathlib import Path
    prior=Path(__file__).with_name("exit-budget.txt").read_text().splitlines()
    runs=[]
    for method,count in [('DOP853',16),('Radau',32)]:
        def solve(lo,hi,start):
            ans=solve_ivp(lambda t,x:fields(t,x,count)['result'],(lo,hi),start,
                          method=method,rtol=2e-10,atol=2e-18,dense_output=True)
            assert ans.success
            for t in np.r_[np.linspace(lo,hi,9),[0.] if lo<0<hi else []]:
                audit(fields(t,ans.sol(t),count),old)
            return ans.y[:,-1]
        initial,ref,k=shoot(method,0.,'kinetic')
        _,_,e=shoot(method,0.,'expansion')
        incoming=solve(d['early_phi'],cut,np.r_[initial,np.zeros(8)])
        np.testing.assert_allclose(incoming[:20],ref,rtol=1e-7,atol=5e-13)
        # Change only mode four and verify its exact harmonic selection.
        trial=np.r_[k,incoming[20:]]
        before=fields(cut,trial,count)
        after=fields(cut,np.r_[e,incoming[20:]],count)
        np.testing.assert_array_equal(e[:17],k[:17])
        dbeta=after["scalar"][5]-before["scalar"][5]
        dj=after["div"][1]-before["div"][1]
        A,v,q,G=(before[key] for key in ("A","v","q","G"))
        for key,predicted in [('du',v*dbeta/2+A*dj/8),
                              ('dp',5*(-q*A*G*dbeta/2+v*dj/8)/before["unit"])]:
            change=after[key]-before[key]
            np.testing.assert_allclose(change[[0,2]],[0.,predicted],rtol=1e-8,atol=1e-18)
        rows=[]
        for label,state in [('C',ref),('K',k),('E',e)]:
            out=solve(cut,end,np.r_[state,incoming[20:]])
            row=np.r_[out[24:26],out[18:20],out[26:28],read(end,out[:20])[2:]]
            print(method,count,label,*row,flush=True)
            rows.append(row)
        np.testing.assert_allclose((rows[2]-rows[1])[-2:],[-3.88398656e-12,2.834435596e-6],
                                   rtol=1e-7,atol=1e-15)
        np.testing.assert_allclose(rows[1][:2],rows[2][:2],rtol=1e-9,atol=1e-19)
        assert abs(rows[2][4]-rows[1][4])>1e-11
        start=prior.index(next(line for line in prior if line.startswith(method+' Q0')))+1
        targets=np.array([line.split()[-2:] for line in prior[start:start+3]],float)
        np.testing.assert_allclose(np.array(rows)[:,-2:],targets,rtol=0.,atol=1e-15)
        runs.append(rows)
    np.testing.assert_allclose(*runs,rtol=2e-6,atol=2e-14)
