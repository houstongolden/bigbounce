"""Numerical sensitivity of expansion crossings to shear and exit choice."""
import json
import compare as c
from reverse import windows


def scan():
    original = c.right
    for sign in (1,-1):
        c.sol, c.axis = c.background(sign*c.seed, 5.e-13)
        h, _, _, _, vol = c.sol(c.left)
        assert abs(h-c.H0)<1.e-16 and abs(vol-c.lv0)<1.e-14
        for offset in (0., -.001, .001):
            c.right = original+offset
            for kinetic in (False, True):
                for index,(name,lo,hi) in enumerate(c.kinetic_brackets if kinetic else c.brackets):
                    if sign < 0:
                        lo, hi = map(float, windows[kinetic][index])
                    if offset:
                        lo, hi = .15, .75
                    poly = c.COEFFICIENTS[name]
                    def response(r):
                        return c.rows(r,poly,kinetic)[0]
                    assert response(lo)<0<response(hi)
                    root=c.brentq(response,lo,hi,xtol=1.e-12)
                    f, before, after, _ = c.rows(root,poly,kinetic)
                    assert abs(f)<1.e-14
                    print(json.dumps(dict(sign=sign,offset=offset,kinetic=kinetic,
                                         name=name,r=root,gain=float(after[1]/before[1]))),flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    scan()
