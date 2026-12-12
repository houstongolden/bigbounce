"""Rational lower and upper bounds, using only the exported interval rows."""
import json
import sys
from fractions import Fraction as F
from pathlib import Path
from itertools import product


def bounds(text):
    if ' +/- ' not in text:
        return F(text),F(text)
    mid,rad = map(F,text.strip('[]').split(' +/- '))
    return mid-rad,mid+rad


def plus(*args):
    return tuple(map(sum,zip(*args,strict=True)))


def neg(x):
    return -x[1],-x[0]


def mul(x,y):
    endpoints = [a*b for a,b in product(x,y)]
    return min(endpoints),max(endpoints)


def cross(a,b):
    return plus(mul(a[1],b[2]),neg(mul(a[2],b[1])))


def evaluate(row,input_values):
    return plus(row[0],*(mul(c,(x,x)) for c,x in zip(row[1:],input_values,strict=True)))


if not __debug__:
    raise RuntimeError('Assertions required')
data = json.loads(Path(sys.argv[1]).read_text().splitlines()[-1])
maps = [[[bounds(c) for c in row] for row in block] for block in data]
for f,k,e in maps:
    assert all(x==(0,0) for x in k[3:]+e[3:])
a = [neg(x) for x in maps[0][2]]
b = maps[1][2]
c = [plus(x,neg(y)) for x,y in zip(b,maps[1][1],strict=True)]
weights = [cross(b,c),cross(c,a),cross(a,b)]
if weights[0][1]<0:
    weights = [neg(w) for w in weights]
assert all(w[0]>0 for w in weights)
# Translate the scalar origin to keep interval products well conditioned.
origin = [F('-.03575246'),F('.07779450'),F(0),F(0)]
num = plus(*(mul(w,evaluate(r,origin)) for w,r in zip(weights,[a,b,c],strict=True)))
lower = num[0]/(2*plus(*weights)[1])
assert lower>F('8.90e-14')
witness = next(line for line in Path(sys.argv[2]).read_text().splitlines()
               if line.startswith('decimal witness '))
inputs = list(map(F,witness.split()[2:]))
upper = F(0)
for f,k,e in maps:
    y = evaluate(f,inputs)
    for signal in (y,plus(y,evaluate(k,inputs)),plus(y,evaluate(e,inputs))):
        upper = max(upper,*map(abs,signal))
assert lower <= upper < F('8.93e-14')
print('PASS exact comparisons: 8.90e-14 < optimum < 8.93e-14')
print('rounded bounds',float(lower),float(upper))

# For independent absolute input errors |dx_i| <= r, the worst absolute
# value in a single output row grows by r times the row's one-norm.
def magnitude(a):
    lo,hi = a
    return (F(0) if lo<=0<=hi else min(abs(lo),abs(hi)),max(abs(lo),abs(hi)))


norms = []
for f,k,e in maps:
    for row in [f]+[[plus(x,y) for x,y in zip(f,r,strict=True)] for r in (k,e)]:
        norms.append(plus(*(magnitude(c) for c in row[1:])))
small = min(x[0] for x in norms)
large = max(x[1] for x in norms)
assert F('10.72') < small <= large < F('10.74')
print('row norm bounds',float(small),float(large))
print('radius equal to ideal error scale',float(lower/large),float(upper/small))
for r in map(F,['1e-15','1e-14','1e-12','1e-9']):
    print('input radius',float(r),'robust lower and upper',float(lower+r*small),float(upper+r*large))
