"""Compare Pascual (arXiv:2503.20886v1) Eqs. 63 and 67 in one normalization."""
import sympy as sp


def check():
    a, pi_a, kappa = sp.symbols("a pi_a kappa", nonzero=True)
    p, r, u, w, k, hessian = sp.symbols("p r u w k hessian", real=True)
    q = (p**2 + r**2) / (a**2 * pi_a**2)
    # Equations 65 and 66. u and w are potential gradients.
    b1 = (3 * a**5 * u / pi_a + 9 * p * q) / kappa
    b2 = (3 * a**5 * w / pi_a + 9 * r * q) / kappa
    e1, e2 = p / 2 - b1 / 3, r / 2 - b2 / 3
    f11, f12, f22 = [3 * product / (a * pi_a) for product in (p*p, p*r, r*r)]

    # Pull out the same overall 1/a^3, counting Q1 Q2 once in both.
    cross63 = -2*kappa*b1*b2/3 + 6*kappa*e1*e2 + f11*f12 + f12*f22
    cross67 = (3*kappa*p*r - 6*a**5*(p*w + r*u)/pi_a) / 2
    difference = sp.factor(cross63 - cross67)
    assert sp.simplify(difference + 9*p*r*q) == 0
    for momentum, gradient, b, e, diagonal in [(p,u,b1,e1,f11), (r,w,b2,e2,f22)]:
        common = a**6 * (hessian + k**2/a**2)
        diagonal63 = -kappa*b**2/3 + 3*kappa*e**2 + (diagonal**2 + f12**2 + common)/2
        diagonal67 = (3*kappa*momentum**2/2 - 6*a**5*momentum*gradient/pi_a
                      - 9*momentum**2*q + common)/2
        assert sp.simplify(diagonal63 - diagonal67) == 0

    # M/H^2 from Eqs. 18, 21, 73 and 74: a finite, nonzero H.
    angle = sp.symbols("theta", real=True)
    direction = [sp.cos(angle), sp.sin(angle)]
    def mass(mixed):
        return sp.Matrix(2, 2, lambda i,j: (
            18 - (18 if i == j else mixed)
        ) * direction[i] * direction[j])
    literal = mass(9)
    repaired = mass(18)
    assert literal.subs(angle, 0) == sp.zeros(2)
    assert repaired == sp.zeros(2)
    assert literal.subs(angle, sp.pi/4).eigenvals() == {
        sp.Rational(-9,2): 1, sp.Rational(9,2): 1
    }
    print("C63 - C67 =", difference)
    print("Diagonal differences = 0, 0")
    print("Eigenvalues of M/H^2 at 45 degrees =", literal.subs(angle, sp.pi/4).eigenvals())
    print("At k/a = H, eigenvalues of (k^2/a^2 I + M)/H^2 =",
          (sp.eye(2) + literal.subs(angle, sp.pi/4)).eigenvals())


if __name__ == "__main__":
    check()
