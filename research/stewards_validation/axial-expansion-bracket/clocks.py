"""Check the clock determinant identity and verify the endpoint signs."""
import sympy as S
from direct import A, background, endpoint, models, s0, walk


def algebra():
    ai, bi, ao, bo, pi, po, lf, lx = S.symbols('a_i b_i a_o b_o p_i p_o lf lx')
    f, g, x, z = S.symbols('f g x z')
    field, kinetic = S.Matrix([f, g]), S.Matrix([x, z])
    def wedge(u, v):
        return S.Matrix.hstack(u, v).det()
    incoming = (ai*field+bi*pi*kinetic)/(ai+bi*pi)
    outgoing = (ao*lf*field+bo*po*lx*kinetic)/(ao+bo*po)
    factor = (ai*bo*po*lx-ao*bi*pi*lf)/((ai+bi*pi)*(ao+bo*po))
    assert S.cancel(wedge(incoming, outgoing)-factor*wedge(field, kinetic)) == 0
    assert S.cancel(factor.subs({ao:ai, bo:bi}) -
                    ai*bi*(po*lx-pi*lf)/((ai+bi*pi)*(ai+bi*po))) == 0
    # A deliberately tuned, globally monotonic nonlinear clock.
    wi, wo = S.symbols('wi wo')
    tuned = factor.subs({ai:1-wi, bi:wi/pi, ao:1-wo, bo:wo/po})
    assert S.cancel(tuned.subs(wo, wi*lf/((1-wi)*lx+wi*lf))) == 0
    # With unrestricted finite endpoint gradients any nonzero gain is possible.
    target = S.Symbol('target', nonzero=True)
    first = (1/target-1/lf)/(1/lx-1/lf)
    last = target*first/lx
    match = ((1-last)*lf*field+last*lx*kinetic -
             target*((1-first)*field+first*kinetic))
    assert match.applyfunc(S.cancel).is_zero_matrix
    assert S.cancel(tuned.subs({wi:first, wo:last})) == 0
    print('PASS: general, affine, tuned and arbitrary nonzero gain identities', flush=True)


def guarded(p, z):
    rates, aux = background(p, z)
    if isinstance(p, A):
        assert abs(aux[-1]) < 1
    return rates


def signs():
    start = endpoint('-.02039252800916616066999136772133', -1)
    finish = endpoint('.09314315886078981021481795370149', 1)
    y = ((A('.1')+(A('.01')+60*(A('1e-8')-3*s0*s0)).sqrt())/15).sqrt()
    base = [A(0), y, A(0), A(0)]
    left = walk(A(0), base, start, -1, guarded)
    pi = background(start, left)[1][-1]
    print('entry ydot', pi.str(10), flush=True)
    assert A('.19') < pi < A('.20')
    t, state = A(0), base
    for a, c, _, offset in models:
        end = finish+offset+A(0, A('1e-9'))
        state = walk(t, state, end, 1, guarded)
        t = end
        po = background(end, state)[1][-1]
        print('model', a, c, 'exit ydot', po.str(10), flush=True)
        assert A('-.25') < po < A('-.23')
        # Conservative hull of the two direct gain intervals in DIRECT.md.
        gain = A('.99958').union(A('.99961'))
        ratio = (po*gain-pi*gain)/((1+pi)*(1+po))
        print('normalized wedge for phi + X', ratio.str(10), flush=True)
        assert A('-.50') < ratio < A('-.45')
    print('PASS: monotonic phi + X, opposite signs and nonzero normalized wedge')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    algebra()
    signs()
