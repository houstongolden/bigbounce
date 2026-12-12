"""Integrate on the tilted metric rather than transforming its output coefficients."""
import sympy as s
x=s.Symbol('x', real=True)
A,v,Z,a,b,H,L,T,r=s.symbols('A v Z a b H L T r')
# u=x+epsilon^2 r sin(2x). T is the cos(2x) proper-time shift.
# normalized proper distance w has derivative 1+epsilon^2 j.
j=(2*r+L*T)*s.cos(2*x)
w2=(r+L*T/2)*s.sin(2*x)
p2=(Z+H*T)*s.cos(2*x)
t1=A*s.cos(x)
t3=a*s.cos(3*x)+b*s.cos(x)+v*T*s.cos(2*x)*s.cos(x)-A*r*s.sin(2*x)*s.sin(x)
# D_w^2 = (1-2 eps² j) d_x² - eps² j' d_x through second order.
R1=-t1.diff(x,2)
R3=-t3.diff(x,2)+2*j*t1.diff(x,2)+j.diff(x)*t1.diff(x)-2*p2.diff(x)*t1.diff(x)
def third(expr):
    return s.expand_trig(expr).rewrite(s.exp).expand().coeff(s.exp(3*s.I*x))*2
# Integrate R cos(3w) dw/pi at order 3 via constant Laurent coefficient.
def average(expr):
    z=s.Symbol('z')
    e=s.expand(expr.rewrite(s.exp))
    return sum(term for term in s.Add.make_args(e) if not term.has(x))
raw=third(R3)
proper=2*average((R3+j*R1)*s.cos(3*x)-3*w2*R1*s.sin(3*x))
expected=9*a+2*A*Z+T*(9*v/2+(2*H-9*L/4)*A)
assert s.expand(proper-expected)==0
assert s.expand(raw.subs(T,0)-9*a-2*A*Z-A*r/2)==0
print('proper',proper)
print('coordinate',raw)
