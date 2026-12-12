"""Partial order-five clock differences at the nominal joint decimal witness."""
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from paper_check import local, flow, sol, rhs, d, solve_ivp
from clock_graph import x,c1,c2,c3,c4,contrast,kinetic,elapsed

line = next(r for r in Path('two-output.txt').read_text().splitlines() if r.startswith('decimal witness '))
values = list(map(float,line.split()[2:]))
initial = [0.8192279148168076,-0.46656965309535636]+[0.]*15
initial[6:8],initial[12:14] = values[:2],values[2:]


def augmented(phi,state):
    m = local(phi,state[:14])
    a0 = m[7][2]
    _,a2,xi = m[8]
    h2 = state[15]
    j0dot = -(xi*h2+2*m[2]**2*h2**2)/2
    return np.r_[flow(phi,state[:14]),-a0/m[1],-a2/m[1],j0dot/m[1]]


def evaluate(phi,state,step):
    y14 = state[:14]
    H,y,s,*_ = sol(phi)
    Hd,yd,sd = rhs(phi,H,y,s)
    vol,_,K,F,G,A,v,(w,eta,a0),(Z,a2,xi),*_ = local(phi,y14)
    rates = flow(phi,y14)
    dt = rates*y

    def at(offset):
        t = phi+offset
        m = local(t,y14+offset*rates)
        return np.array([m[7][2],m[8][1],rhs(t,*sol(t)[:3])[1]])

    # rhs returns proper-time rates. d(ydot)/dphi = yddot/y already.
    da0,da2,ydd_over_y = (at(-2*step)-8*at(-step)+8*at(step)-at(2*step))/(12*step)
    p = SimpleNamespace(A=A,v=v,acc=-3*H*v-F*K*K*A,eta=eta,etad=dt[3],
                        L=H+2*s,Ld=Hd+2*sd,H=H-s,Hd=Hd-sd,
                        z=(w-eta)/2+Z*c2,zd=(dt[2]-dt[3])/2+dt[6]*c2,
                        a=(state[8]+state[10])*c1+state[12]*c3,
                        da=(dt[8]+dt[10])*c1+dt[12]*c3,alpha=a0+a2*c2,
                        adot=y*(da0+da2*c2),beta=0,r=yd/y,ydd=ydd_over_y,q=K*K,
                        shift=xi*np.sin(2*x)/2,h=state[14]+state[15]*c2,
                        j=state[16]*(1-c4))
    L2 = 4.5*v+(2*p.H-2.25*p.L)*A
    L4 = 4.5*v+(-4*p.H+1.125*p.L)*A
    dk = contrast(p,*kinetic(p))
    de = contrast(p,*elapsed(p))
    assert abs(dk[0]-L2*a2/p.r)<1e-17
    assert abs(de[0]-L2*state[15])<1e-17
    return np.array([dk[1],de[1],L2/p.r,L4/p.r,-L2,-L4])


def replay(method):
    trace = solve_ivp(augmented,(d['early_phi'],d['exit_phi']),initial,method=method,
                      rtol=2e-13,atol=1e-20,t_eval=[0,d['exit_phi']])
    assert trace.success
    results = []
    for t,state in zip(trace.t,trace.y.T,strict=True):
        a,b = [evaluate(t,state,h) for h in (2e-6,1e-6)]
        assert np.allclose(a,b,rtol=1e-6,atol=1e-20)
        print(method,float(t),' '.join('%.11g'%z for z in b),flush=True)
        results.append(b)
    b,e = results
    partial = -.35825153*b[1]+.14174847*e[1]-.04738070*e[0]
    print('partial derivative with rounded weights %.11g'%partial)
    return results


if __name__ == '__main__':
    fast,stiff = [replay(m) for m in ('DOP853','Radau')]
    print('largest absolute difference',np.abs(np.array(fast)-stiff).max())
    assert np.allclose(fast,stiff,rtol=1e-6,atol=1e-19)
