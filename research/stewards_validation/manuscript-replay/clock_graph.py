"""Numerically intersect three clocks with the reconstructed axial metric."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
from axial_dhost import rhs as rates

def compare(ctx):
    sol,axis,end,rhs,local,H,y,s,p,l,record,ricci=[ctx[k] for k in
        'sol axis end rhs local H y s p l record ricci'.split()]
    dh,dy,_=rates(end,H,y,s)
    k=record['fixed_k']
    print('H y dH dy k',H,y,dh,dy,k)
    fine='--fine' in ctx['sys'].argv
    grid=np.linspace(end-1e-4,end+1e-4,321 if fine else 81)
    t0=sol(end)[3]
    time=np.array([sol(q)[3]-t0 for q in grid])
    assert np.all(np.diff(time)>0)
    def data(q,state):
        Hq,yq,_,_,mean=sol(q)
        _,_,_,_,_,A,v,_,(Z,alpha,xi),_,zd,_=local(q,state)
        return [Hq,yq,(3*mean-axis(q))/2,axis(q),A,Z,alpha,xi,state[12]]
    def measure(state,method):
        def evolve(q):
            run=solve_ivp(rhs,(end,q),state,method=method,dense_output=True,rtol=1e-12,atol=1e-17)
            assert run.success
            return run.sol
        legs=[evolve(q) for q in (grid[0],grid[-1])]
        spline=CubicSpline(time,[data(q,legs[int(q>end)](q)) for q in grid])
        _,_,_,_,_,A,v,_,(Z,alpha,xi),_,zd,_=local(end,state)
        slope=9*v/2-9*l*A/4+2*p*A
        delays=np.array([-Z/p,y*alpha/dy,-(2*zd-xi-3*H*alpha)/(3*dh)])
        field=ricci(state)
        analytic=field+slope*delays
        print(method,'delays',*delays,'values',field,*analytic)
        # Recover the tilted graph from reconstructed fields, without using
        # the analytic delay, transformation law or proper-phase correction.
        def project(e,N):
            z=2*np.pi*np.arange(N)/N
            c=np.cos(2*z)
            def deriv(u):
                return np.fft.ifft(1j*np.fft.fftfreq(N,1/N)*np.fft.fft(u)).real
            def geom(t):
                Hq,Y,b,L,Aq,Zq,a,x,third=spline(t).T
                logb=b+e**2*Zq*c
                shift=e**2*x*np.sin(2*z)/2
                lapse=1+e**2*a*c
                tensor=Aq*np.cos(z)+e**2*third*np.cos(3*z)
                return Hq,Y,logb,L,shift,lapse,tensor
            def clocks(t):
                h,Y,B,L,n,Nl,_=geom(t)
                # Expansion of scalar normals uses partial derivatives at
                # fixed field time, before pulling back to the graph.
                _,_,_,_,_,Zq,_,x,_=spline(t).T
                Bdot=e**2*spline(t,1)[:,5]*c
                theta=(3*h+2*Bdot-e**2*x*c+4*n*e**2*Zq*np.sin(2*z))/Nl
                return np.array([B,Y**2/(2*Nl**2),theta])
            target=clocks(np.zeros(N))[:,N//8]
            out=[]
            for j in range(3):
                t=np.zeros(N)
                for _ in range(4):
                    jac=(clocks(t+.0001)[j]-clocks(t-.0001)[j])/.0002
                    t-=(clocks(t)[j]-target[j])/jac
                assert max(abs(t))<min(-time[0],time[-1])
                assert max(abs(clocks(t)[j]-target[j]))<1e-12*abs(target[j])+1e-20,(j,max(abs(clocks(t)[j]-target[j])))
                _,_,B,L,n,Nl,T=geom(t)
                dt=deriv(t)
                length=np.sqrt(np.exp(2*L)*(1+n*dt)**2-(k*Nl*dt)**2)
                weight=length/length.mean()
                freq=np.fft.fftfreq(N,1/N)
                integral=np.fft.fft(weight)
                integral[0]=0
                integral[1:]/=1j*freq[1:]
                U=z+np.fft.ifft(integral).real
                Tu=deriv(T)/weight
                R=-deriv(Tu)-2*deriv(B)*Tu
                out.append(2*np.mean(R*np.cos(3*U))/e**2)
            return np.array(out)
        estimates=[]
        for N in (128,256):
            a,b,c=[project(e,N) for e in ((.02,.01,.005) if fine else (.04,.02,.01))]
            estimates.append((a-20*b+64*c)/45)
        print('graph minus analytic',*(estimates[1]-analytic))
        assert max(abs(estimates[1]-analytic))<(5e-11 if fine else 1e-9)
        assert max(abs(estimates[1]-estimates[0]))<1e-10
        # Different starting graph, same level set to retained order.
        offset=.31
        shifted=9*(state[12]+offset*(v/2-l*A/4))+2*A*(Z+p*offset)
        assert max(abs(shifted+slope*(delays-offset)-analytic))<1e-15
        return np.r_[field,analytic]
    for method,group in ctx['states'].items():
        results=np.array([measure(state,method) for state in group])
        print('carry/reset',*(results[0]/results[1]))
        print('matched minus carry percent',*(100*(results[2]/results[0]-1)))
        assert results[1,3]<0<min(results[1,:3])
        frac=results[2]/results[0]-1
        assert 1.9e-7<frac[2]<2.1e-7 and -.00143<frac[3]<-.00142
        if method=='DOP853':
            first=results
        else:
            np.testing.assert_allclose(first,results,atol=1e-14,rtol=1e-10)
