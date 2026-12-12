"""Fit the early-data transfer and isolate roots of its rounded homogeneous forms."""
import sys
from pathlib import Path
import numpy as np
import sympy as sp

if not __debug__:
    raise RuntimeError('Assertions required')


def basis(t,degree):
    powers = np.arange(degree+1)
    return np.cos(t[...,None])**(degree-powers)*np.sin(t[...,None])**powers


def records(path):
    data = {}
    for line in Path(path).read_text().splitlines():
        method,angle,order,*rest = line.split()
        t = float(angle)
        if order=='base':
            base = np.array(rest,float)
            key = method,t
            assert key not in data
            data[key] = {}
        else:
            assert key==(method,t)
            fourth,*values = rest
            p,p4,gap,slope,*y = map(float,values)
            diff = np.array(y)-base
            np.testing.assert_allclose(np.linalg.norm(diff[:2]),gap,rtol=1e-9)
            np.testing.assert_allclose(diff[:2]@diff[2:]/gap,slope,rtol=1e-9)
            label = order[0]+fourth[0]
            assert label not in data[key]
            data[key][label] = np.r_[p,diff]
    assert all(len(rows)==4 for rows in data.values())
    return data


def roots(coefficients):
    # tan(theta) removes the strictly positive even power of cos(theta).
    t = sp.Symbol('t')
    c = [sp.Rational(format(x,'.12g')) for x in coefficients]
    assert c[-1] and c[0]
    f = sp.Poly(sum(a*t**i for i,a in enumerate(c)),t)
    brackets = f.intervals(eps=sp.Rational(1,10**14))
    assert all(mult==1 for _,mult in brackets)
    return sorted(float(np.arctan(float((lo+hi)/2))%np.pi) for (lo,hi),_ in brackets)


def fit(data,method):
    angles = np.array([t for m,t in data if m==method][:6])
    assert len(angles)==6
    if method=='DOP853':
        np.testing.assert_allclose(angles,np.arange(6)*np.pi/6)
    print('Fit',method,'condition',np.linalg.cond(basis(angles,5)))
    intervals = {}
    forms = {}
    for label in ('kk','ke','ek','ee'):
        y = np.array([data[method,t][label] for t in angles])
        p = np.linalg.lstsq(basis(angles,2),y[:,0],rcond=None)[0]
        L = np.linalg.lstsq(y[:,0,None]*basis(angles,1),y[:,1:3],rcond=None)[0]
        W = np.linalg.solve(basis(angles,5),y[:,3:])
        product = sum(np.convolve(a,b) for a,b in zip(L.T,W.T))
        assert abs(np.linalg.det(L))>1e-10
        def predict(t):
            t = np.asarray(t)
            momentum = basis(t,2)@p
            return np.r_[momentum,momentum*(basis(t,1)@L),basis(t,5)@W]
        error = np.max([np.abs(predict(t)-rows[label]) for (_,t),rows in data.items()],axis=0)
        print(label,'p zeros',roots(p),'projection zeros',roots(product),'max error',error)
        assert max(error)<1e-10
        for (m,t),rows in data.items():
            actual = rows[label][1:3]@rows[label][3:]
            model = (basis(np.asarray(t),2)@p)*(basis(np.asarray(t),6)@product)
            assert actual*model>0
        forms[label] = p,product
    for first,second in [('kk','ke'),('ek','ee'),('kk','ee')]:
        a,b = forms[first],forms[second]
        polynomials = [a[1],b[1]] if first[0]==second[0] else [*a,*b]
        cuts = sorted([0.,np.pi]+[t for poly in polynomials for t in roots(poly)])
        intervals[first,second] = []
        total = 0.
        for lo,hi in zip(cuts,cuts[1:]):
            mid = np.asarray((lo+hi)/2)
            if np.prod([basis(mid,len(poly)-1)@poly for poly in polynomials])<0:
                print(first,second,'opposite',lo,hi)
                if hi-lo>1e-5:
                    assert any(lo<t<hi for _,t in data), (first,second,lo,hi)
                intervals[first,second].append((lo,hi))
                total += hi-lo
        print(first,second,'angular fraction',total/np.pi)


    return intervals


def run(path):
    data = records(path)
    assert len(data)==19
    a,b = [fit(data,m) for m in ('DOP853','Radau')]
    for key in a:
        np.testing.assert_allclose(a[key],b[key],atol=2e-7,rtol=0)
    return a


if __name__=='__main__':
    run(sys.argv[1])
