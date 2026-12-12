"""Certify exit cancellation and the joint minimax residual from interval rows."""
from flint import arb as B, arb_mat, ctx
from itertools import combinations, product
from pathlib import Path
import json
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
ctx.prec = 256
source = Path(sys.argv[1])
maps = [[[B(x) for x in row] for row in block]
        for block in json.loads(source.read_text().splitlines()[-1])]
assert len(maps)==2 and all(len(block)==3 for block in maps)
assert all(len(r)==5 for block in maps for r in block)
assert all(r[3]==r[4]==0 for block in maps for r in block[1:])


def solve(mat,rhs):
    M = arb_mat(mat)
    assert 0 not in M.det()
    ans = M.solve(arb_mat([[a] for a in rhs]))
    return [ans[i,0] for i in range(len(mat))]


def value(row,x):
    return row[0]+sum(a*b for a,b in zip(row[1:len(x)+1],x,strict=True))


def show(label,vs):
    print(label,*(x.str(12) for x in vs))


f,k,e = maps[1]
S = [r[1:3] for r in [k,e]]
show('exit scalar determinant',[arb_mat(S).det()])
x = solve(S,[-k[0],-e[0]])
x.extend([-value(f,x)/f[3],B(0)])
show('exit zero input',x)
for name,(f,k,e) in zip(['bounce','exit'],maps,strict=True):
    y = value(f,x)
    show(name,[y,y+value(k,x),y+value(e,x)])
    if name=='exit':
        assert all(0 in value(r,x) for r in [f,k,e])
    else:
        assert any(0 not in value(r,x) for r in [k,e])

T = [f[3:] for f,k,e in maps]
show('tensor determinant',[arb_mat(T).det()])
assert 0 not in arb_mat(T).det()
diffs = []
for f,k,e in maps:
    diffs.extend([k[:3],e[:3],[u-v for u,v in zip(e[:3],k[:3],strict=True)]])


def optimize():
    for ids in combinations(range(6),3):
        for signs in product((-1,1),repeat=3):
            rows = [[s*v for v in diffs[i]] for s,i in zip(signs,ids,strict=True)]
            M = [[a,b,B(-1)] for c,a,b in rows]
            if 0 in arb_mat(M).det():
                continue
            a,b,t = solve(M,[-c for c,_,_ in rows])
            if not t>0:
                continue
            dual = solve(list(map(list,zip(*M,strict=True))),[B(0),B(0),B(-1)])
            if not all(w>0 for w in dual):
                continue
            if not all(abs(value(r,[a,b]))<t for i,r in enumerate(diffs) if i not in ids):
                continue
            print('active differences',ids,signs)
            show('dual weights',dual)
            show('optimum',[t/2])
            x = [a,b]
            goals = []
            for f,k,e in maps:
                u,v = value(k,x),value(e,x)
                lo,hi = B(0).min(u).min(v),B(0).max(u).max(v)
                goals.append(-value(f,x)-(lo+hi)/2)
            x.extend(solve(T,goals))
            show('joint input',x)
            # Independent substitution of a single concrete decimal candidate.
            # This avoids losing dependence between broad optimal input balls.
            def point_solution(A,rhs):
                return solve([[x.mid() for x in row] for row in A],[x.mid() for x in rhs])
            a,b,_ = point_solution(M,[-c for c,_,_ in rows])
            points = [a,b]
            goals = []
            for f,k,e in maps:
                u,v = value(k,points).mid(),value(e,points).mid()
                mid = (B(0).min(u).min(v)+B(0).max(u).max(v))/2
                goals.append(-value(f,points).mid()-mid)
            points.extend(point_solution(T,goals))
            decimals = [v.mid().str(35,radius=False) for v in points]
            print('decimal witness',*decimals)
            points = list(map(B,decimals))
            for f,k,e in maps:
                y = value(f,points)
                out = [y,y+value(k,points),y+value(e,points)]
                show('witness outputs',out)
            return
    raise ArithmeticError('no strict primal and dual certificate')


optimize()
