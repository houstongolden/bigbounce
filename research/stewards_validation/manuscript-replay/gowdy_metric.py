"""Einstein-scalar residual directly from the spacetime metric, no transfer code."""
import sympy as s
from itertools import product
t,z,x,y=s.symbols("t z x y",positive=True)
n=s.symbols("n",real=True)
coords=(t,z,x,y)
a=s.Function("lambda",real=True)(t,z)
w=s.Function("wave")(t,z)
g=[-s.exp(2*a),s.exp(2*a),t*s.exp(2*w),t*s.exp(-2*w)]
ix=range(4)
def derivative(i,j,k):
    return g[i].diff(coords[k]) if i==j else s.S.Zero
Gamma={(i,j,k):s.cancel((derivative(i,k,j)+derivative(i,j,k)-derivative(j,k,i))/(2*g[i]))
       for i,j,k in product(ix,repeat=3)}
def ricci(i,j):
    return s.simplify(sum(Gamma[k,i,j].diff(coords[k])-Gamma[k,i,k].diff(coords[j])+
                sum(Gamma[k,k,l]*Gamma[l,i,j]-Gamma[k,j,l]*Gamma[l,i,k] for l in ix)
                for k in ix))
wt,wz=w.diff(t),w.diff(z)
f=s.Function("scalar")(t,z)
ft,fz=f.diff(t),f.diff(z)
at=-1/(4*t)+t*(wt**2+wz**2+(ft**2+fz**2)/2)
az=t*(2*wt*wz+ft*fz)
waves={u.diff(t,2):u.diff(z,2)-u.diff(t)/t for u in (w,f)}
rules={**waves,a.diff(t):at,a.diff(z):az,
       a.diff(t,2):at.diff(t).subs(waves),
       a.diff(z,2):az.diff(z),a.diff(t,z):at.diff(z)}
assert s.simplify((at.diff(z)-az.diff(t)).subs(waves))==0
for i,j in product(ix,repeat=2):
    target=f.diff(coords[i])*f.diff(coords[j])
    residual=ricci(i,j)-target
    assert s.simplify(residual.xreplace(rules))==0,(i,j)
    if (i,j)==(0,1):
        assert s.simplify(residual.xreplace({**rules,a.diff(z):-az}))!=0
density=s.sqrt(-s.prod(g))
assert s.simplify(sum((density*f.diff(q)/g[i]).diff(q)
                      for i,q in enumerate(coords)).subs(waves))==0
# sqrt(-g) g^tt times d(log t)/dt is constant.
assert s.simplify(s.sqrt(-s.prod(g))/(g[0]*t))==-1
A=s.Function("A")(t)
eps,k=s.symbols("eps k",real=True)
T=eps*A*s.cos(k*z)
L=t*A*A.diff(t)/2
bessel=-A.diff(t)/t-k*k*A
adot=n/t+eps**2*(t*(A.diff(t)**2+k*k*A**2)/2+L.diff(t).subs(A.diff(t,2),bessel)*s.cos(2*k*z))
assert s.trigsimp(adot-(n/t+t*(T.diff(t)**2+T.diff(z)**2)))==0
assert s.trigsimp(-2*k*eps**2*L*s.sin(2*k*z)-2*t*T.diff(t)*T.diff(z))==0
assert s.simplify((T.diff(t,2)-T.diff(z,2)+T.diff(t)/t).subs(A.diff(t,2),bessel))==0
print("PASS 16 Ricci components, scalar equation, integrability, Bessel pair and reversed-gradient control")
