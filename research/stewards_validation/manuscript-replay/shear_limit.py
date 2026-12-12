"""Small signed shear expansion with explicitly transported elapsed time."""
from axial_calibration import left,right,background,roots,calibrate,np,solve_ivp
if not __debug__: raise RuntimeError('enable assertions')
iso=background(0.,2e-13)
wi=abs(iso(left)[0])
def coeff(q):
    h,_,y,dh,dy,C,_=iso(q)
    X=y*y/2
    D=h-.0015*y**3
    a2=np.repeat([300.,0.],3)
    a3=np.repeat([6e5,2e6],3)
    F=1+X*X*(a2+a3*X)
    G=1-X*X*(3*a2+5*a3*X)
    return h,y,dh,dy,C,D,F,G
def endpoint(q):
    h,y,dh,dy,C,D,F,G=coeff(q)
    B=.0045*y**3-3*dh*y/dy*np.tile([0.,1.,0.],2)
    return B,C,D,G
def residual(a):
    B,C,D,G=endpoint(left)
    P2=B*wi**2*(9+G*a)/(C+B*D)
    P3=P2*B*wi/(C+B*D)
    def rhs(q,state):
        w,I=state[:2]
        P2,P3,T2,T3=state[2:].reshape(4,6)
        h,y,dh,dy,C,D,F,G=coeff(q)
        Q=wi**2*(w/wi)**(2/3)
        J=F*Q*a-27*w*w
        return np.r_[-3*h*w,w,J-3*h*P2,
                     3*I*J-4*I*F*Q*a-3*w*P2-3*h*P3,
                     -lapse(w,I,P2,P3,C,D,G,Q).ravel()]/y
    def lapse(w,I,P2,P3,C,D,G,Q):
        L=9*w*w+G*Q*a
        return np.array([D*P2-L,D*P3-w*P2-3*I*L+4*I*G*Q*a])/C
    state=np.r_[wi,0.,P2,P3,np.zeros(12)]
    for lo,hi in [(left,0.),(0.,right)]:
        run=solve_ivp(rhs,(lo,hi),state,method='DOP853',rtol=3e-13,atol=1e-24,max_step=.0005)
        assert run.success
        state=run.y[:,-1]
    w,I=state[:2]
    P2,P3,T2,T3=state[2:].reshape(4,6)
    B,C,D,G=endpoint(right)
    elapsed=3*iso(right)[3]*np.tile([1.,0.,0.],2)
    return -np.array([P2,P3])-B*lapse(w,I,P2,P3,C,D,G,wi**2*(w/wi)**(2/3))+elapsed*np.array([T2,T3])
base=residual(0.)
grad=residual(1.)-base
a=-base[0]/grad[0]
check=residual(a)
assert np.max(abs(check[0]/grad[0]))<1e-9 and np.min(a)>0
b=-check[1]/grad[0]
print('slope',*grad[0])
print('leading r/sqrt(f)',*np.sqrt(a))
print('signed split/f',* (b/np.sqrt(a)))
for f in [.01,.001,.0001,.00001]:
    seed=calibrate(f)
    plus,minus=[roots(background(sign*seed,2e-13),2e-12,f/.01) for sign in (1,-1)]
    even=(plus+minus)/(2*np.sqrt(f))
    odd=(plus-minus)/f
    print('fraction',f,'even',*even,'odd',*odd,flush=True)
    print('relative errors',max(abs(even/np.sqrt(a)-1)),max(abs(odd*np.sqrt(a)/b-1)),flush=True)
    assert np.all(plus>minus)
    assert max(abs(even/np.sqrt(a)-1))<.52*f
    assert max(abs(odd*np.sqrt(a)/b-1))<1.05*f
