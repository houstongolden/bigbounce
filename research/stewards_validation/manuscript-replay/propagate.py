"""Fifth-order third-harmonic response to a pure fourth-mode scalar momentum."""
import os
import numpy as np
from scipy.integrate import solve_ivp
from fourth_flow import stage


def compare(initial,early,end,method,rhs,read,gains):
    factor = float(os.environ['SHEAR_FACTOR'])
    times = [early,-.02,0.,.02,end-.001,end,end+.001]

    def params(t):
        D,B,C,delta,F,G,q,u,y = stage(t,np.zeros(14))[1]
        return D,B,C,delta,F,G,q,u,y

    # Basis fundamental waves, unit fourth-mode momentum, tensor response,
    # and two independent freely propagated third-harmonic solutions.
    def flow(t,x):
        D,B,C,delta,F,G,q,u,y = params(t)
        A,p = x[:2],x[2:4]
        z,r = x[4:6]
        h,k = x[6:10],x[10:]
        v = p*u
        lapse = (D*r*u-((B-D)*delta+16*G*q)*z)/C
        dz = delta*z+D*lapse
        div = r*u+dz-B*lapse
        dh = u*k
        dk = -9*F*q*h/u
        dh[:2] += v*(lapse-2*z)/2-A*div/8
        dk[:2] += 3*(q*A*(2*F*z+G*lapse)/2+div*v/8)/u
        return np.r_[v,-F*q*A/u,dz,(16*q*(F*z+G*lapse)-delta*div)/u,dh,dk]/y

    start = np.r_[1.,0.,0.,1.,0.,1.,0.,0.,1.,0.,0.,0.,0.,1.]
    if os.environ['SEVENTH_MODE'].endswith(',window'):
        from transport_window import evaluate
        evaluate(initial,early,end,method,rhs,read,gains,params,flow,start,factor)
        return
    result = solve_ivp(flow,(early,times[-1]),start,method=method,t_eval=times,
                       rtol=2e-11,atol=2e-15)
    assert result.success
    response,free = [],[]
    for t,x in zip(times,result.y.T,strict=True):
        _,_,_,_,F,_,q,u,y = params(t)
        a = np.stack([x,flow(t,x)*y/(3*np.sqrt(F*q))])
        obs = 9*a[:,6:10]
        obs[:,:2] -= 4*a[:,:2]*x[4]
        obs[1,:2] -= 4*x[:2]*a[1,4]
        response.append(obs[:,:2])
        free.append(obs[:,2:])
        assert abs(np.linalg.det(np.array([x[8:10],x[12:]]))-1)<1e-8
    # Remove free transport, difference in initial coordinates, then carry
    # each increment to a common exit before adding or comparing it.
    neighbors = np.array(response[-3:])
    times = times[:4]+[end]
    response = response[:4]+[response[-2]]
    free = free[:4]+[free[-2]]
    reduced = np.linalg.solve(np.array(free),np.array(response))
    parts = free[-1]@np.diff(reduced,axis=0,prepend=np.zeros((1,2,2)))
    np.testing.assert_allclose(parts.sum(axis=0),response[-1],rtol=1e-8,atol=1e-10)
    def coeff(theta):
        return gains(early,initial(theta,'kinetic','kinetic'))[0]
    root = np.arctan2(-coeff(0.),coeff(np.pi/2))%np.pi
    F,_,q,u,_ = params(early)[4:]
    origin = np.arctan2(-.46656965309535636*u/np.sqrt(F*q),.8192279148168076)
    for label,theta in [('high',2.3),('low',.6128801228754006),('root',root),
                        ('locked',1.5491208500882307-origin)]:
        for lower in ('kinetic','expansion'):
            a,b = [initial(theta,lower,rule) for rule in ('kinetic','expansion')]
            # Remove the fifth-order curvature retune from both preparations.
            a[18:] = b[18:] = 0.
            np.testing.assert_array_equal(a[:17],b[:17])
            r = a[17]-b[17]
            weight = r*a[:2]
            actual = np.array(response)@weight
            np.testing.assert_allclose(actual[0],read(early,a)[2:]-read(early,b)[2:],
                                       rtol=1e-9,atol=1e-14)
            if factor==1 and lower=='kinetic' and label=='root':
                def direct(data):
                    sol = solve_ivp(rhs,(early,end),data,method=method,t_eval=times,
                                    rtol=2e-10,atol=2e-19)
                    assert sol.success
                    return np.stack([read(t,x)[2:] for t,x in zip(times,sol.y.T,strict=True)])
                error = np.max(abs(direct(a)-direct(b)-actual))
                print('direct',method,error,flush=True)
                assert error<1e-10
            print('wave',method,factor,label,theta,lower,r,*actual.ravel(),
                  *(parts@weight).ravel(),*(neighbors[[0,2]]@weight).ravel(),flush=True)
