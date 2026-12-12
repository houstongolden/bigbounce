"""Solve the two local roots of the truncated expansion level without a time Taylor series."""
from epoch_check import z,clocks,axis,local
from clock_epoch import partner,turn,end,sol
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from clock_phase import d
def sample(q):
    h,y,s,time,log=sol(q)
    w=z(q)
    _,_,_,_,_,A,v,_,(Z,a,x),_,zd,_=local(q,w)
    return time,3*(h-sol(end)[0]),2*zd-x-3*h*a,A,w[12],Z,axis(q),(3*log-axis(q))/2,a,x
def check(n,N):
    table=np.array([sample(q) for q in np.linspace(.09,.0946,n)])
    f=CubicSpline(table[:,0],table[:,1:])
    lo,hi=table[0,0],table[-1,0]
    mid=sol(turn)[3]
    def peak(e):
        def derivative(t):
            a,b=f(t,1)[:2]
            return a-e**2*b
        t=brentq(derivative,lo,hi)
        a,b=f(t)[:2]
        return a-e**2*b
    assert min(table[:,2])>0
    critical=brentq(peak,.01,.2)
    print('grid, angles, fold amplitude at cos2u=-1',n,N,critical)
    u=2*np.pi*np.arange(N)/N
    c=np.cos(2*u)
    freq=np.fft.fftfreq(N,1/N)
    def deriv(a):
        return np.fft.ifft(1j*freq*np.fft.fft(a)).real
    def project(e,side):
        left=np.full(N,lo if side==1 else mid)
        right=np.full(N,mid if side==1 else hi)
        def level(t):
            a,b=f(t).T[:2]
            return side*(a+e**2*b*c)
        assert np.all(level(left)<0) and np.all(level(right)>0)
        for _ in range(52):
            t=(left+right)/2
            lower=level(t)<0
            left=np.where(lower,t,left)
            right=np.where(lower,right,t)
        assert np.max(abs(level(t)))<1e-20
        _,_,A,a3,Z,L,B,alpha,xi=f(t).T
        nshift=e**2*xi*np.sin(2*u)/2
        dt=deriv(t)
        length=np.sqrt(np.exp(2*L)*(1+nshift*dt)**2-(d['fixed_k']*(1+e**2*alpha)*dt)**2)
        weight=length/length.mean()
        integral=np.fft.fft(weight)
        integral[0]=0
        integral[1:]/=1j*freq[1:]
        U=u+np.fft.ifft(integral).real
        tensor=A*np.cos(u)+e**2*a3*np.cos(3*u)
        Tu=deriv(tensor)/weight
        return 2*np.mean((-deriv(Tu)-2*deriv(B+e**2*Z*c)*Tu)*np.cos(3*U))/e**2
    results=[]
    for side,q in [(1,partner),(-1,end)]:
        pred=clocks(q,z(q))[1]
        for e in [.1,.08,.04,.02,.01]:
            value=project(e,side)
            print(q,e,value,'relative difference',value/pred-1)
            results.append(value)
    return np.r_[critical,results]
a=check(501,128)
b=check(1001,256)
print('relative refinement',np.max(abs(a/b-1)))
assert np.max(abs(a/b-1))<1e-6
assert .121<b[0]<.122
for j,q in [(1,partner),(6,end)]:
    pred=clocks(q,z(q))[1]
    err=abs(b[j:j+5]/pred-1)
    assert err[-1]<.01 and np.all(np.diff(err)<0)
    assert np.allclose(err[-3:-1]/err[-2:],4,rtol=.03)
