"""Exact odd-mode factorization plus a numerical envelope on the central seed."""
import sympy as s
import direction_adm as a
odd=(a.L+a.gradient).subs(dict.fromkeys([a.z,a.c,a.u,a.v,a.a,a.x,a.r],0))
assert s.expand(odd.diff(a.t).subs(a.t,4*a.m*a.o))==0
odd=s.expand(odd.subs(a.t,4*a.m*a.o))
assert s.expand(odd-a.w**2+(a.F*a.k**2-4*a.d**2+2*a.m**2)*a.o**2)==0
H,S,z,v,dF=s.symbols('H S z v dF')
r=3*S*z
dr=-3*H*r+18*S**2*z*(1-z)
mass=2*9*S**2*z*(1-z)-4*(3*S*z/2)**2
assert s.expand(mass-dr-3*H*r+r**2)==0
ell=H+(2-3*z)*S
acc=-3*H*a.w-(a.F*a.k**2+mass)*a.o
dv=(acc+dr*a.o+r*a.w).subs(a.w,v-r*a.o)
energy=v**2+a.F*a.k**2*a.o**2
rate=energy.diff(v)*dv+energy.diff(a.F)*dF-energy.diff(a.k)*ell*a.k+energy.diff(a.o)*(v-r*a.o)
target=-2*(3*H-r)*v**2+(dF-2*(H+2*S)*a.F)*a.k**2*a.o**2
assert s.expand(rate-target)==0
assert s.expand(rate.subs(dF,0)-target)!=0
print('Exact mass, first-order factorization and energy identity passed.')

if __name__=='__main__':
    from proper_replay import start,end,left,right,background,seed
    import numpy as np
    from math import exp,sqrt
    from scipy.integrate import quad,solve_ivp
    def coefficients(t):
        state=(left if t<0 else right)(t)
        phi,y,H,N,L=state
        S=seed*exp(-3*N)
        F=1+2e6*(y*y/2)**3
        dy=background(t,state)[1]
        return 3*(F-1)*dy/(F*y)-H-2*S,-3*H,S,F,N,L
    def high(t):
        A,B,S,*_=coefficients(t)
        return max(A,B+3*S)
    def low(t):
        A,B,*_=coefficients(t)
        return min(A,B)
    def integral(f):
        return quad(f,start,end,points=[0],epsabs=1e-11,epsrel=1e-11,limit=200)[0]
    minimum,maximum=exp(integral(low)),exp(integral(high))
    print('Numerical amplitude envelope',minimum,maximum)
    _,_,Hin,Ni,Li=left(start)
    print('incoming z, ratio, smaller and larger amplitude singular values')
    for zi in (0.,.5,1.):
        for ratio in (0.,.05,50.,5000.,1e5):
            def generator(t):
                A,B,S,F,N,L=coefficients(t)
                radial=zi*exp(2*(L-Li))
                axial=(1-zi)*exp(-4*(L-Li))
                z=radial/(radial+axial)
                q=ratio*abs(Hin)*exp(Ni-N)*sqrt(F*(radial+axial))
                return np.array([[A,q],[-q,B+3*S*z]])
            def rhs(t,Y):
                return (generator(t)@Y.reshape(2,2)).ravel()
            result=solve_ivp(rhs,(start,end),np.eye(2).ravel(),method='DOP853',rtol=1e-11,atol=1e-13)
            assert result.success
            M=result.y[:,-1].reshape(2,2)
            hi,lo=np.linalg.svd(M,compute_uv=False)
            assert minimum-1e-8<=lo<=hi<=maximum+1e-8
            assert abs(np.linalg.det(M)-exp(integral(lambda t:np.trace(generator(t)))))<1e-8
            print(zi,ratio,'%.10g %.10g'%(lo,hi))
