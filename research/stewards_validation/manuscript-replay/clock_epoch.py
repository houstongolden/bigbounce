"""Track the reset signal on both local branches of the expansion clock."""
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from clock_phase import sol,params,rhs,flow,early,cut,end,basis,intervals
def rate(q):
    h,y,s,*_=sol(q)
    return rhs(q,h,y,s)[0]
turn=brentq(rate,.092,.093,xtol=1e-15)
partner=brentq(lambda q:sol(q)[0]-sol(end)[0],.08,turn,xtol=1e-15)
assert partner<turn<end
assert abs(sol(partner)[0]-sol(end)[0])<1e-17
print('partner, turn, exit',partner,turn,end)
for q in (partner,turn,end):
    h,y,s,t,*_=sol(q)
    print('phi, proper time, H, dH',q,t,h,rate(q))
print('height above exit',sol(turn)[0]-sol(end)[0])
def trajectory(method,offset):
    theta=offset+np.arange(4)*np.pi/4
    *_,F,G,K,D,B,C,m=params(early)
    scale=K*np.sqrt(F)/m
    a,b=.8192279148168076,-.46656965309535636
    init=np.zeros((6,4))
    init[:2]=[a*np.cos(theta)-b*np.sin(theta)/scale,b*np.cos(theta)+a*np.sin(theta)*scale]
    def leg(start,stop,w):
        out=solve_ivp(flow,(start,stop),w.ravel(),rtol=2e-12,
                     atol=np.repeat([1e-15,1e-18,1e-23,1e-19,1e-24,1e-22],4),
                     method=method,dense_output=True)
        assert out.success
        return out.sol
    seed=leg(early,cut,init)(cut).reshape(6,4)
    seed[2:]=0
    run=leg(cut,.16,seed)
    inverse=np.linalg.inv(basis(theta))
    def read(q):
        H,y,p,l,F,G,k,D,B,C,m=params(q)
        w=run(q)
        A,P,Z,U,a,r=w.reshape(6,4)
        v=P*m
        zd=flow(q,w).reshape(6,4)[2]*y
        alpha=(zd-(l-p)*Z+v*A/4)/D
        xi=U*m+zd-B*alpha
        th=2*zd-xi-3*H*alpha
        R=9*a+2*A*Z
        S=4.5*v-2.25*l*A+2*p*A
        # The numerator is finite at the turn. Never divide there.
        numerator=3*rate(q)*R-S*th
        return inverse@R,inverse@numerator,th,S
    return read
def score(read,q):
    field,num,_,_=read(q)
    assert abs(rate(q))>1e-14
    exp=num/(3*rate(q))
    windows=intervals(field,exp)
    return np.array([field[0],exp[0],sum(hi-lo for lo,hi in windows)/np.pi])
grid=[.08,.09,partner,.092,turn-1e-6,turn+1e-6,.093,end,.094,.095,.1,.11,.12,.14,.16]
def evaluate(method,offset):
    read=trajectory(method,offset)
    a,b,th,S=read(turn)
    print(method,'turn numerator',b[0])
    assert abs(b[0])>1e-15
    rows=np.array([score(read,q) for q in grid])
    if offset==0:
        print('theta0, S0 at turn',th[0],S[0])
        print('phi, Rfield, Rexpansion, opposite fraction')
        for q,row in zip(grid,rows):
            print(q,*row,flush=True)
    return rows
x=evaluate('DOP853',0.)
y=evaluate('Radau',.17)
print('max deviations',*np.max(abs(x-y),axis=0))
np.testing.assert_allclose(x,y,atol=2e-12,rtol=1e-10)
assert .15<x[2,2]<.151 and .831<x[7,2]<.833
assert x[2,1]>0>x[7,1]
assert x[-1,1]>0
# Differentiate H directly on the sampled background rather than using rhs.
def diff(q,step):
    xm,xp=sol(q-step),sol(q+step)
    return (xp[0]-xm[0])/(xp[3]-xm[3])
for step in [2e-6,1e-6,5e-7]:
    left,right=[diff(q,step) for q in [partner,end]]
    mid=brentq(lambda q:diff(q,step),.092,.093)
    print('finite differences',step,left,right,mid)
    assert abs(mid-turn)<3e-9 and left>0>right
    assert max(abs(diff(q,step)/rate(q)-1) for q in [partner,end])<1e-5
for method,offset in [('DOP853',0.),('Radau',.17)]:
    read=trajectory(method,offset)
    zero=brentq(lambda q:read(q)[1][0],.14,.16,xtol=5e-15)
    assert abs(rate(zero))>1e-7
    print(method,'late zero, dH, field',zero,rate(zero),read(zero)[0][0])
    # At the turning point the regular numerator gives one-sided angular limits.
    field,num,_,_=read(turn)
    f=sum(hi-lo for lo,hi in intervals(field,num))/np.pi
    print('formal limits before after',f,1-f)
    assert abs(f-x[4,2])<1e-4 and abs(1-f-x[5,2])<1e-4
