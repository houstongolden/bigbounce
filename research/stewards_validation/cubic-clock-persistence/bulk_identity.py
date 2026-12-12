"""Local normal-frame identity before symmetry restriction, signature +---."""
import sympy as s
from action import trial

if not __debug__:
    raise RuntimeError('Assertions required')
B,W,f,fx,gamma = s.symbols('B W f f_X gamma',nonzero=True)
d = s.Matrix(s.symbols('dx dy dz'))
xx,yy,zz,xy,xz,yz = s.symbols('xx yy zz xy xz yz')
K = s.Matrix([[xx,xy,xz],[xy,yy,yz],[xz,yz,zz]])
tr = K.trace()
U = (K*K).trace()-tr**2
metric = s.diag(1,-1,-1,-1)
n = s.Matrix([1,0,0,0])
grad = B*n
H = s.Matrix([[W,*d],*[list(row) for row in d.row_join(-B*K).tolist()]])
box = (metric*H).trace()
L1 = (metric*H*metric*H).trace()
L2 = box**2
L3 = box*(grad.T*H*grad)[0]
L4 = (grad.T*H*metric*H*grad)[0]
X = B**2/2
J = -f/(2*X)
A = (f-2*X*fx)/(2*X**2)
# Integrate the Gauss-Codazzi divergence by parts. Acceleration^i = -d_i/B.
gradF = fx*B*s.Matrix([W,*d])
current = s.Matrix([tr,*(d/B)])
extra = f*U/2 - gradF.dot(current)
terms = [J*(L1-L2)/2,A*(L4-L3)/2]
assert s.expand(extra+sum(terms))==0
assert s.expand(gamma*X*box-gamma*B**3*tr/3-gamma*(3*B**2*W+B**3*tr)/6)==0
for omitted in range(2):
    assert s.expand(extra+terms[1-omitted])!=0
print('PASS general symmetric K, spatial derivatives, both omissions and Q divergence')
for a,c in [(300,600000),(0,2000000)]:
    for seed in range(12):
        trial(seed,a,c)
    print('PASS',a,c,'12 direct coordinate jets, boundary and bare-action negative controls')
