from jet import matrix,column,background,probes,R,acb_mat
from flint import fmpz_mat
from random import Random
def lift(x):
    A,v,Z,u,a,p=x
    return [A**3,A*A*v,A*v*v,v**3,A*Z,A*u,v*Z,v*u,a,p]
E=fmpz_mat([lift(x) for x in probes])
print('probe determinant',E.det())
assert abs(E.det())==2
rng=Random(7198)
def check(x):
    assert 0 in x and abs(x)<R('1e-42').real
for s in [R(0),R('1e-5')]+[R(rng.randrange(10**9))/10**14 for _ in range(4)]:
    for offset in (-1,1):
        k=R('8.906660565627987e-6')+offset*R('1e-18')
        M=matrix(s,k)
        d=M.det().real
        assert d>R('-1.83e-23').real and d<R('-1.28e-23').real
        J=acb_mat(E).inv()*M
        bg=background(s,k)
        x=[rng.randrange(-5,6) for _ in range(6)]
        y=column(bg,x)
        pred=acb_mat([lift(x)])*J
        scaled=column(bg,[a*(-2)**w for a,w in zip(x,[1,1,2,2,3,3])])
        for j in range(10):
            check(pred[0,j]-y[j])
            check(scaled[j]+8*y[j])
print('PASS: 12 seed and k combinations, 240 lift and scaling comparisons')
