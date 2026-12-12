"""Fixed-position response from the metric action. Use assertions."""
import sympy as sp
import direction_adm as a
U,W=sp.symbols('U W')
d,b,p,l,m=a.d,a.b,a.p,a.ell,a.m
D=p-b/2
B=p+l-b
C=a.C
# At fixed position the homogeneous block gives the differential.
alpha=(D*U+d*W)/C
rates=sp.Matrix([D*alpha,W+d*alpha,0,alpha,U+(D-B)*alpha,-2*m*alpha,0])
assert (a.M*rates-sp.Matrix([U,W,0,0,0,0,0])).applyfunc(sp.cancel)==sp.zeros(7,1)
# Linear variation of tr(K), deleting all position terms.
trace=a.K1.trace().subs({a.z:0,a.c:0,a.o:0})
assert sp.expand(trace-2*a.u+a.x+(2*p+l)*a.a)==0
expansion=trace.subs(dict(zip([a.u,a.v,a.w,a.a,a.x,a.r,a.t],rates,strict=True)),simultaneous=True)
assert sp.cancel(expansion+U+3*b*alpha/2)==0
J=sp.Matrix([expansion,rates[1]]).jacobian([U,W])
assert sp.cancel(J.det()+1+(d*d+3*b*D/2)/C)==0
assert sp.cancel(J.det().subs(d,0).subs(p,b/2)+1)==0
assert sp.cancel(sp.diff(expansion,U).subs(p,b/2)+1)==0
assert sp.cancel(sp.diff(rates[0],U).subs(p,b/2))==0
print('Full momentum response, expansion trace, oblique determinant and axial crossing passed.')
