"""Reconstruct the quadratic terms from spatial metric and shift, then test
the three shifts by a second route through the local momentum constraint.
SymPy only. No imported project matrices or solver outputs.
"""
import sympy as s
if not __debug__:
    raise RuntimeError('Assertions required')

ell,p,d,m,b,X,g,V,F,G,k = s.symbols('ell p delta m b X g V F G k')
z,c,o,u,v,w,a,x,r,t = s.symbols('zeta chi psi u v w alpha xi sigma eta')
H=s.Matrix([[ell,m,0],[m,p+d,0],[0,0,p-d]])
I=s.eye(3)
Q=s.Matrix([[0,0,0],[0,z+c,o],[0,o,z-c]])
W=s.Matrix([[0,m,0],[-m,0,0],[0,0,0]])
R=s.Matrix([[0,0,0],[0,u+v,w],[0,w,u-v]])+W*Q-Q*W
S=s.Matrix([x,r,t])*I[0,:]
# Two quadrature points summed, equal to twice the spatial mean at order two.
# At a cosine crest h = exp(2 eps Q). The derivative includes both background
# scale factors and the moving basis. At a node only shift advection survives.
h1=2*Q
h2=2*Q*Q
dh1=H*h1+h1*H+2*R
dh2=H*h2+h2*H+2*(R*Q+Q*R)
L1=dh1-S.T-S
L2=dh2-S.T*h1-h1*S
J1=(L1-h1*2*H)/2
J2=(L2-h1*L1+(h1*h1-h2)*2*H)/2
node=x*Q  # -N^i partial_i h / 2, N^1=xi sin(kx)/k
def form(A,B):
    return ((A*B).trace()-A.trace()*B.trace())/2
# Expand n sqrt(h) times the ADM kinetic and matter terms.
e=s.Symbol('eps')
n=1+e*a
matter=n*((1-g)*X/n**2+5*X**2/n**4-V)
def coef(i):
    return matter.diff(e,i).subs(e,0)/s.factorial(i)
f0=form(H,H)
f1=2*form(H,J1)
f2=form(J1,J1)+2*form(H,J2+node)
l0=f0+b*H.trace()/3+coef(0)
l1=f1-a*f0+b*(J1.trace()-3*a*H.trace())/3+coef(1)
l2=f2-a*f1+a*a*f0+b*((J2+node).trace()-3*a*J1.trace()+6*a*a*H.trace())/3+coef(2)
L=s.expand(l2+Q.trace()*l1+Q.trace()**2*l0/2)
# Independent spatial divergence of K^i_j - K delta^i_j + b delta^i_j/(3n^3).
# Divide all spatial derivatives by -k sin(kx).
def dq(i,j,h):
    return Q[i,j] if h==0 else 0
def gamma(i,j,h):
    return dq(i,h,j)+dq(i,j,h)-dq(j,h,i)
T0=H-I*H.trace()+I*b/3
K1=R+H*Q-Q*H-(S+S.T)/2-a*H
T1=K1-I*K1.trace()-I*b*a
D=p-b/2
expected=[-2*(u-(ell-p)*z+d*c-D*a),2*m*(2*z+c)-r/2-m*a,2*m*o-t/2]
for j,shift in enumerate([x,r,t]):
    div=T1[0,j]+sum(gamma(i,i,h)*T0[h,j]-gamma(h,i,j)*T0[i,h]
                    for i in range(3) for h in range(3))
    assert s.expand(div-expected[j])==0
    assert s.expand(div+L.diff(shift))==0
    if j==0:
        assert s.expand(div+(L-2*form(H,node)-b*node.trace()/3).diff(x))!=0
print('All three shifts match local divergence. Missing advection detected.')
C=X*(1-g)+30*X**2+b*H.trace()+3*b*b/4
M=s.hessian(L,[u,v,w,a,x,r,t])/2
assert s.expand(M.det(method='berkowitz')+C/16)==0
assert s.expand(M[3:,3:].det()+D**2/16)==0
assert s.expand(M.subs(p,b/2).det(method='berkowitz')+C.subs(p,b/2)/16)==0
assert L.diff(w,2)==2 and not any(L.diff(w,h) for h in [x,r,t,a,u,v])
print('Joint determinant -C/16, auxiliary determinant -D^2/16, crossing and odd kinetic checks passed.')

# Direct Ricci contraction. Strip k^2. At the crest the metric derivative
# vanishes, at the node the metric is the identity. Second derivatives of
# cos^2 are -2 and +2 respectively. Gamma is zero at the crest.
def connection(A,i,j,h):
    return (A[i,h]*int(j==0)+A[i,j]*int(h==0)-A[j,h]*int(i==0))/2
def crest1(i,j,h):
    return -connection(h1,i,j,h)
def crest2(i,j,h):
    return -2*connection(h2,i,j,h)-sum(h1[i,l]*crest1(l,j,h) for l in range(3))
def node2(i,j,h):
    return 2*connection(h2,i,j,h)-sum(h1[i,l]*gamma(l,j,h) for l in range(3))
def derivative(func):
    return s.Matrix(3,3,lambda j,h: func(0,j,h)-
                    (sum(func(i,j,i) for i in range(3)) if h==0 else 0))
products=s.Matrix(3,3,lambda j,h: sum(
    gamma(i,i,l)*gamma(l,j,h)-gamma(i,h,l)*gamma(l,j,i)
    for i in range(3) for l in range(3)))
ric1=derivative(crest1)
ric2=derivative(crest2)+derivative(node2)+products
gradient=k**2*(F*(ric2-h1*ric1).trace()+
               (F*Q.trace()+G*a)*ric1.trace())/2
assert s.expand(gradient-k**2*(F*(z*z-c*c-o*o)+2*G*a*z))==0
assert s.expand(gradient.subs(G,F)-gradient)!=0
print('Ricci contraction including odd gradient passed. Missing lapse dependence of F detected.')

# Local lapse equation before projection. The lapse derivative of the
# braiding term at fixed rate numerator is -b tr(K)/n^3.
density=(1-g)*X/n**2+15*X**2/n**4+V
energy=-2*form(H,K1)-b*(K1.trace()-3*a*H.trace())+G*k**2*ric1.trace()/2
energy-=density.diff(e).subs(e,0)
# The action variation is a density, so retain the background constraint.
background=-form(H,H)-b*H.trace()-density.subs(e,0)
assert s.expand((L+gradient).diff(a)-energy-Q.trace()*background)==0
print('Local lapse variation matches off shell, including the volume term.')

# Restore all three spatial gauge directions before the momentum test.
# A coordinate displacement in sine phase has physical amplitude A/k.
# Its coordinate velocity in the physical frame, times k, is B.
# Differentiate the fixed comoving wave covector in the unrotated frame.
A=s.Matrix(s.symbols('A0:3'))
B=s.Matrix(s.symbols('B0:3'))
nu=I[:,0]
def sym(U):
    return (U+U.T)/2
Q=sym(A*nu.T)
dnu=ell*nu-H*nu
def residual(dn):
    rate=sym((H*A+B-ell*A)*nu.T+A*dn.T)
    change=rate+H*Q-Q*H-sym(B*nu.T)
    tensor=change-I*change.trace()
    scalar=2*(Q.trace()-Q[0,0])*k**2
    lapse=-2*form(H,change)-b*change.trace()+G*scalar/2
    return [s.expand(lapse)]+[s.expand(tensor[0,j]+sum(
        gamma(i,i,h)*T0[h,j]-gamma(h,i,j)*T0[i,h]
        for i in range(3) for h in range(3))) for j in range(3)]
assert residual(dnu)==[0,0,0,0]
assert any(residual(s.zeros(3,1)))
print('All three pure spatial gauge directions cancel. Frozen physical direction detected.')
