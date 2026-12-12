"""Validate the paper's fixed entry preparation on its nominal shear branch."""
from sync_bound import B,step,constrain,shoot,K

import sys
entry = B('-.16')


def requested_seed():
    if sys.argv[1:] not in ([],['calibrated']):
        raise ValueError('optional argument: calibrated')
    return bool(sys.argv[1:])


def integrate(t,x,target,d):
    h = B(d)/1024
    low_y = low_C = B(1)
    steps = 0
    for count in range(5000):
        end = d*(t+h-target) > 0
        trial = target-t if end else h
        result = step(t,x,trial)
        if result is None:
            h /= 2
            if abs(h)<B('1e-11'):
                raise ArithmeticError(t,x)
            continue
        x,c,y,e = result
        steps += 1
        low_y,low_C = min(low_y,y),min(low_C,c)
        t += trial
        constrain(t,x)
        if count%200 == 0 or end:
            print(count,t.str(7),x[1].str(7),x[-1].str(7),flush=True)
        if end:
            assert t.contains(target) and low_y>0 and low_C>0
            print('steps',steps,'min y',low_y.str(8),'min C',low_C.str(8))
            return x
        if e<B('1e-23'):
            h *= 2
    raise ArithmeticError('target not reached')


def prepare(calibrated=False):
    seed = B('1.772509936512713e-6','5e-21') if calibrated else B('1.7725104203235656e-6')
    print('seed',seed.str(18))
    X = (B('.1')+(B('.01')-60*(3*seed*seed-B('1e-8'))).sqrt())/30
    x = [B(0),(2*X).sqrt(),seed]+[B(0)]*6
    start = integrate(B(0),x,entry,-1)
    print('background',[a.str(12) for a in start[:4]],flush=True)
    v = -B('0.46656965309535636')*B('1.094606789093913e-5')*start[2]/seed
    initial = start[:4]+[B('0.8192279148168076'),v]+[B(0)]*5+[B(1),B(0)]
    return initial, start[2]/seed


def coefficients(z,state):
    H,y,s,l,A,v,Z,u,h,a,p,U,W = state
    (_,dy,_),C = shoot.field(z,H,y,s)
    X = y*y/2
    b = B('.003')*y**3
    D,L = H-s-b/2,2*H+s-b
    q = K.real**2*(-2*l).exp()
    G = 1-10000000*X**3
    alpha = (D*u-((L-D)*3*s+4*G*q)*Z+(v*v-G*q*A*A)/4+(L-D)*v*A/4)/C
    assert 0 not in dy
    field = 9*a+2*A*Z
    tilt = 9*v/2+(2*(H-s)-9*(H+2*s)/4)*A
    delta_k = alpha*tilt/dy  # dy is dy/dphi
    delta_e = h*tilt
    return field,delta_k,delta_e,tilt,dy,C,D,L,q,G


def signals(z,state):
    A,v,U = state[4],state[5],state[11]
    field,delta_k,delta_e,*_ = coefficients(z,state)
    assert U > 0
    optimum = -(2*field+delta_k+delta_e)/(18*U)
    for label,value in [('gain',9*U),('optimal displacement',optimum),('v/A',v/A),('field',field),('kinetic',field+delta_k),
                        ('elapsed',field+delta_e),('kinetic shift',delta_k),
                        ('elapsed shift',delta_e),('half range',(delta_e-delta_k)/2)]:
        print(label,value.lower().str(14),value.upper().str(14),flush=True)
    assert B("5.98e-6") < (delta_e-delta_k)/2 < B("5.99e-6") if z>0 else True
    assert v/A < 0 and field+delta_k > 0 and delta_k < 0 < delta_e


exit_phi = B('0.0931431588607898')
if __name__ == '__main__':
    initial,_ = prepare(requested_seed())
    bounce = integrate(entry,initial,B(0),1)
    print('bounce',[a.str(10) for a in bounce])
    signals(B(0),bounce)
    end = integrate(B(0),bounce,exit_phi,1)
    signals(exit_phi,end)
