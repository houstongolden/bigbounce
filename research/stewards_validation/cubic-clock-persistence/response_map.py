"""Validated affine maps from (Z,Pz,a3,P3) to signals at two surfaces."""
import json
from paper_wave import B,prepare,integrate,coefficients,entry,exit_phi,requested_seed


def rows(z,x):
    field,k,e,tilt,dy,C,D,L,q,G = coefficients(z,x[:13])
    s,A = x[2],x[4]
    cols = [(field,k,e)]
    for i in (15,20):
        Z,u,h,a,p = x[i:i+5]
        alpha = (D*u-((L-D)*3*s+4*G*q)*Z)/C
        cols.append((9*a+2*A*Z,alpha*tilt/dy,h*tilt))
    cols.extend([(9*x[j],B(0),B(0)) for j in (11,13)])
    return [[v.str(55) for v in row] for row in zip(*cols,strict=True)]


initial,ratio = prepare(requested_seed())
unit = B('1.094606789093913e-5')*ratio
initial += [B(0),unit,B(1),B(0),B(0),B(0),B(0),B(0),unit,B(0),B(0),B(0)]
bounce = integrate(entry,initial,B(0),1)
end = integrate(B(0),bounce,exit_phi,1)
print(json.dumps([rows(B(0),bounce),rows(exit_phi,end)]))
