"""Check the constant momentum shift and radial sensitivity symbolically."""
import sympy as S

D, d, w, C, F, G, Q, r, y, u, v = S.symbols('D d w C F G Q r y u v')
m = v+d*u/w
q = Q*r**2
alpha = (D*w*m-((D+d)*d+G*q)*u)/C
ud = d*u+D*alpha
shift = w*m+ud-(2*D+d)*alpha
md = (F*q*u+G*q*alpha-d*shift)/w
B = d**2+G*q
L, M, J = (d-D*B/C)/y, D**2*w/(C*y), (F*q-3*d**2-B**2/C)/(w*y)
K = S.Matrix([[L, M], [J, -L]])
Lr, Jr = -2*D*G*Q*r/(C*y), (F-2*B*G/C)*2*Q*r/(w*y)
if not __debug__:
    raise RuntimeError('Run with assertions')
assert (K*S.Matrix([u, v])-S.Matrix([ud, md-d*ud/w])/y).applyfunc(S.cancel).is_zero_matrix
assert (K.diff(r)-S.Matrix([[Lr, 0], [Jr, -Lr]])).applyfunc(S.cancel).is_zero_matrix
assert S.cancel(2*ud-shift-3*(D+d/3+S.Symbol('b')/2)*alpha+
                w*v+3*S.Symbol('b')*alpha/2) == 0
print('PASS: shifted generator, radial derivative and field trace')
