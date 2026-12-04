"""Python 3, standard library only. Densities in units of 3 Mpl^2 m^2."""
from math import exp, log, sqrt

s0 = 0.02
radiation = 1 - s0**2 / 6
gamma = 1.924693363427238e-9

def expansion(s, steps, end, decay_rate=gamma):
    # Fixed initial a and radiation on the flat slice. Local H is allowed to vary.
    sigma = s*s / 6
    def rhs(n, u, rad):
        matter = sigma * exp(n-u)  # rho_sigma * a^4
        rate = decay_rate * exp(2*n) / sqrt(rad + matter)
        return rate, rate * matter

    u, rad = 0., radiation
    h = end / steps
    for i in range(steps):
        n = i*h
        k1, l1 = rhs(n, u, rad)
        k2, l2 = rhs(n+h/2, u+h*k1/2, rad+h*l1/2)
        k3, l3 = rhs(n+h/2, u+h*k2/2, rad+h*l2/2)
        k4, l4 = rhs(n+h, u+h*k3, rad+h*l3)
        u += h*(k1+2*k2+2*k3+k4)/6
        rad += h*(l1+2*l2+2*l3+l4)/6
    # Final uniform-density slice in the radiation era, up to a common constant.
    return log(rad)/4, sigma * exp(end-u)/rad

def check(steps, fractional_step, end, decay_rate=gamma):
    h = s0*fractional_step
    vals = [expansion(s0+i*h, steps, end, decay_rate) for i in (-2,-1,0,1,2)]
    a,b,c,d,e = [v[0] for v in vals]
    prime = (a-8*b+8*d-e)/(12*h)
    second = (-a+16*b-30*c+16*d-e)/(12*h*h)
    return 1.5*s0*prime, 5*second/(6*prime**2), max(v[1] for v in vals)

if __name__ == '__main__':
    print('steps  fractional_step  N_end  r_eff  fNL_conversion  final_matter/radiation_max')
    for case in [(1200,.004,12),(2400,.004,12),(2400,.002,12),(4800,.002,12.5),(4800,.001,12.5),(9600,.002,13)]:
        print(*case, *check(*case))
