"""Which fifth-order terms affect the local minimax value?"""
import json
from pathlib import Path
from flint import arb as B, arb_mat, ctx
import sympy as sp

if not __debug__:
    raise RuntimeError('Assertions required')
ctx.prec = 256
# An extra time displacement of fourth order. Work in normalized proper
# phase w. The inverse axial map adds -H_parallel*D_n*sin(nw)/n to x.
w,A,v,H,L = sp.symbols('w A v H L', real=True)
for n in (2,4,6):
    dt = sp.cos(n*w)
    delta_t = v*dt*sp.cos(w)+A*L*sp.sin(n*w)*sp.sin(w)/n
    delta_z = H*dt
    signal = -delta_t.diff(w,2)-2*delta_z.diff(w)*(A*sp.cos(w)).diff(w)
    fourier = sp.expand(signal.rewrite(sp.exp))
    result = sum(fourier.coeff(sp.exp(i*3*sp.I*w)) for i in (-1,1))
    target = {2:9*v/2+2*A*H-9*A*L/4,4:9*v/2-4*A*H+9*A*L/8,6:0}[n]
    assert sp.expand(result-target)==0
    print('time graph mode',n,'response',result)


def calculate(path):
    data = json.loads(Path(path).read_text().splitlines()[-1])
    signals = []
    for block in data:
        f,k,e = [[B(x) for x in row] for row in block]
        signals.extend([f,[a+b for a,b in zip(f,k,strict=True)],
                        [a+b for a,b in zip(f,e,strict=True)]])
    # Independent five signed active rows, in order Fb, Eb, Fe, Ke, Ee.
    # Signed output equals m, so the last matrix column is -1.
    indices = (0,2,3,4,5)
    signs = (1,-1,-1,-1,1)
    rows = [[s*x for x in signals[i]] for s,i in zip(signs,indices,strict=True)]
    mat = arb_mat([row[1:]+[B(-1)] for row in rows])
    assert 0 not in mat.det()
    solution = mat.solve(arb_mat([[-row[0]] for row in rows]))
    m = solution[4,0]
    dual = mat.transpose().solve(arb_mat([[0],[0],[0],[0],[-1]]))
    assert all(dual[i,0]>0 for i in range(5))
    print(path,'active determinant',mat.det().str(9),'optimum',m.str(8))
    print('signed fifth-order weights',
          *[(dual[i,0]*s).str(9) for i,s in enumerate(signs)])
    weights = [dual[i,0]*s for i,s in enumerate(signs)]
    assert 0 in sum(weights[:2]) and 0 in sum(weights[2:])
    assert sum(abs(weights[i]) for i in (1,3,4)) < B('.548')
    for direction in ((1,1,0,0,0),(0,0,1,1,1),(0,1,0,0,0),(0,0,0,1,0),(0,0,0,0,1)):
        change = mat.solve(arb_mat([[-s*g] for s,g in zip(signs,direction,strict=True)]))
        forecast = sum(w*g for w,g in zip(weights,direction,strict=True))
        assert change[4,0].overlaps(forecast)
    print('PASS common offsets and three individual clock sensitivities')
    # Inactive signal = m + K_b, use the exact equality for F_b.
    k = [B(x) for x in data[0][1]]
    residual = m+k[0]+k[1]*solution[0,0]+k[2]*solution[1,0]
    assert abs(residual)<m
    assert B('8.8e-14')<m<B('9.1e-14')
    print('inactive bounce kinetic',residual.str(8))


for filename in ('response-output.txt','response-calibrated.txt'):
    calculate(filename)
