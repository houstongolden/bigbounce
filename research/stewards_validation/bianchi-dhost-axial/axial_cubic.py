"""Check the axial DHOST cubic action and regular scalar–tensor vertex."""
from decimal import Decimal, localcontext
from itertools import product
import json
import math
import random

import numpy as np
from scipy.optimize import brentq

from axial_dhost import BETA, COEFFICIENTS, GAMMA, density, integrate, matter
from regular_axial import RATIOS, background


def exact_action(step, fields, parameters):
    """Evaluate e^(2ζ) times the ADM density by constructing the three K eigenvalues."""
    z, dz, ddz, vz, lapse, shift, div, dt, ddt, vt = (step * value for value in fields)
    p, l, b, x, g, potential, beta, f2, f3, ai2 = parameters
    n = 1 + lapse
    scalar_velocity = vz - shift * dz
    tensor_velocity = vt - shift * dt
    eigenvalues = ((p + scalar_velocity + tensor_velocity) / n,
                   (p + scalar_velocity - tensor_velocity) / n, (l - div) / n)
    trace = sum(eigenvalues)
    kinetic = (sum(k*k for k in eigenvalues) - trace*trace) / 2
    # For the two transverse log scale factors, use A''/A = log(A)'' + log(A)'².
    dx, dy = dz + dt, dz - dt
    curvature = -2 * ai2 * ((ddz + ddt + dx*dx) + (ddz - ddt + dy*dy) + dx*dy)
    x_n = x / n**2
    pressure = (1-g)*x_n + beta*x_n*x_n - potential
    return (2*z).exp() * n * (kinetic + b*trace/(3*n**3) + pressure +
                              (1 + f2*x_n**2 + f3*x_n**3)*curvature/2)


def cubic_lagrangian(fields, parameters):
    """Coefficient of ε³ when each perturbation is scaled by ε."""
    z, dz, ddz, vz, a, n, xi, dt, _, vt = fields
    p, l, b, x, g, potential, beta, f2, f3, ai2 = parameters
    u2 = -n*dz
    j0 = -p*p - 2*p*l
    j1 = -2*(p+l)*vz + 2*p*xi
    j2 = vt*vt - vz*vz - 2*(p+l)*u2 + 2*vz*xi
    j3 = -2*n*vt*dt - 2*vz*u2 + 2*u2*xi
    gravity = (j3 + (2*z-a)*j2 + (2*z*z-2*z*a+a*a)*j1 +
               (4*z**3/3-2*z*z*a+2*z*a*a-a**3)*j0)
    braid = b/3 * (2*u2*(2*z-3*a) + (2*vz-xi)*(2*z*z-6*z*a+6*a*a) +
                    (2*p+l)*(4*z**3/3-6*z*z*a+12*z*a*a-10*a**3))
    pressure = (1-g)*x + beta*x*x - potential
    px, pxx = 1-g+2*beta*x, 2*beta
    matter_term = (4*z**3*pressure/3 + 2*z*z*(pressure-2*x*px)*a +
                   2*z*(x*px+2*x*x*pxx)*a*a - (x*px+4*x*x*pxx)*a**3)
    f = 1+f2*x*x+f3*x**3
    fx, fxx = 2*f2*x+3*f3*x*x, 2*f2+6*f3*x
    grad = f-2*x*fx
    r1, r2 = -4*ddz*ai2, -(6*dz*dz+2*dt*dt)*ai2
    curvature = ((2*z*f+grad*a)*r2 +
                 (2*z*z*f+2*z*grad*a+(x*fx+2*x*x*fxx)*a*a)*r1)/2
    return gravity + braid + matter_term + curvature


def difference_checks():
    rng = random.Random(180319)
    with localcontext() as ctx:
        ctx.prec = 65
        step = Decimal("1e-11")
        errors, mixed_errors = [], []
        for _ in range(32):
            fields = [Decimal(rng.randrange(-900,901))/1000 for _ in range(10)]
            params = [Decimal(rng.randrange(170,961))/1000 for _ in range(10)]

            def action(scale, data=fields):
                return exact_action(scale, data, params)

            extracted = (action(2*step)-2*action(step)+2*action(-step)-action(-2*step))/(12*step**3)
            expected = cubic_lagrangian(fields, params)
            errors.append(float(abs(extracted-expected)))
            scalar_only = fields[:7]+[Decimal(0)]*3
            z, _, _, _, a, n, _, dt, _, vt = fields
            _, _, _, x, _, _, _, f2, f3, ai2 = params
            f = 1+f2*x*x+f3*x**3
            grad = f-2*x*(2*f2*x+3*f3*x*x)
            mixed = (2*z-a)*vt**2 - 2*n*vt*dt - (2*f*z+grad*a)*dt**2*ai2
            mixed_errors.append(float(abs(expected-cubic_lagrangian(scalar_only,params)-mixed)))
        assert max(errors) < 2e-18 and max(mixed_errors) < 1e-60
        return {"field_points":len(errors), "decimal_precision":65, "difference_step":str(step),
                "maximum_cubic_density_error":max(errors), "maximum_mixed_projection_error":max(mixed_errors)}


def local_terms(sol, axis, phi, coefficients):
    h,y,s,_,logmean = sol(phi)
    p,l = h-s,h+2*s
    x = y*y/2
    b = GAMMA*y**3
    g = matter(phi)[0]
    d = p-b/2
    sigma = x*(1-g+2*BETA*x)+4*BETA*x*x-p*p-2*p*l+6*h*b
    z = p+l-b
    c = sigma+2*z*d-d*d
    f2,f3 = coefficients
    f = 1+f2*x*x+f3*x**3
    grad = f-2*x*(2*f2*x+3*f3*x*x)
    return d,c,z,l-p,f,grad,math.exp(-2*axis(phi)),math.exp(3*logmean)


def vertex(terms, momenta, scalar, tensor_a, tensor_b):
    d,c,z,delta,f,grad,ai2,_ = terms
    ks,ka,kb = momenta
    curvature,u = scalar
    ta,va = tensor_a
    tb,vb = tensor_b
    latch = (z-d)*delta + grad*ks**2*ai2
    lapse = (d*u-latch*curvature)/c
    div = u+delta*curvature+(d-z)*lapse
    return (-(2*curvature-lapse)*va*vb + div/ks*(kb*va*tb+ka*vb*ta)
            -(2*f*curvature+grad*lapse)*ka*kb*ai2*ta*tb)


def spatial_check(terms, unit, momenta):
    """Compare signed Fourier legs to a direct spatial average of the Hamiltonian."""
    d,c,z,delta,f,grad,ai2,_ = terms
    ks,ka,kb = momenta
    positions = np.arange(64) * (2*np.pi/64)
    # The test harmonics are integer multiples of |ks|/2.
    s, a, b = (np.exp(2j*positions*(k/abs(ks))) for k in (ks,ka,kb))
    curvature,u = .7,1.2*unit
    ta,va = -.3, .8*unit
    tb,vb = +.4,-.5*unit
    latch = (z-d)*delta+grad*ks**2*ai2
    lapse = (d*u-latch*curvature)/c
    div = u+delta*curvature+(d-z)*lapse
    n = div*s/(1j*ks)
    rate = va*a+vb*b
    slope = 1j*(ka*ta*a+kb*tb*b)
    sample = ((lapse-2*curvature)*s*rate*rate + 2*n*rate*slope +
              (2*f*curvature+grad*lapse)*s*slope*slope*ai2)
    # Subtract the single-leg squares. For the balanced pair the two
    # tensor legs have the same momentum and those squares also close.
    for k,coord,vel,mode in ((ka,ta,va,a),(kb,tb,vb,b)):
        rate, slope = vel*mode, 1j*k*coord*mode
        sample -= ((lapse-2*curvature)*s*rate*rate+2*n*rate*slope+
                   (2*f*curvature+grad*lapse)*s*slope*slope*ai2)
    expected = vertex(terms,momenta,(curvature,u),(ta,va),(tb,vb))
    return float(abs(sample.mean()/2-expected))


def crossing_action_check(sol, terms, phi, poly, momenta, momentum):
    """Extract the mixed derivative of the exact local action on the physical branch."""
    h,y,s,_,_ = sol(phi)
    d,c,z,delta,f,grad,ai2,volume = terms(phi)
    ks,ka,kb = momenta
    amplitudes = (.7,1.2*momentum/volume)
    latch = (z-d)*delta+grad*ks**2*ai2
    alpha = (d*amplitudes[1]-latch*amplitudes[0])/c
    vel = delta*amplitudes[0]+d*alpha
    xi = amplitudes[1]+vel-z*alpha
    phase = .37
    cos_s = math.cos(ks*phase/abs(ks))
    sin_s = math.sin(ks*phase/abs(ks))
    zeta = amplitudes[0]*cos_s
    scalar = (zeta,-ks*amplitudes[0]*sin_s,-ks**2*zeta,vel*cos_s,alpha*cos_s,
              xi*sin_s/ks,xi*cos_s)
    sine_a,sine_b = (math.sin(k*phase/abs(ks)) for k in (ka,kb))
    cosine_a,cosine_b = (math.cos(k*phase/abs(ks)) for k in (ka,kb))
    slope = -.4*ka*sine_a+.3*kb*sine_b
    second = -.4*ka**2*cosine_a+.3*kb**2*cosine_b
    rate = momentum/volume*(.8*cosine_a-.5*cosine_b)
    g,_,potential,_ = matter(phi)
    with localcontext() as context:
        context.prec = 65
        e = Decimal("1e-9")
        ds = [Decimal(str(value)) for value in scalar]
        dt = [Decimal(str(value)) for value in (slope,second,rate)]
        parameters = [Decimal(str(value)) for value in
                      (h-s,h+2*s,GAMMA*y**3,y*y/2,g,potential,BETA,*poly,ai2)]

        def evaluate(scalar_scale,tensor_scale):
            return exact_action(e,[scalar_scale*v for v in ds]+[tensor_scale*v for v in dt],parameters)

        plus = evaluate(1,1)+evaluate(1,-1)-2*evaluate(1,0)
        minus = evaluate(-1,1)+evaluate(-1,-1)-2*evaluate(-1,0)
        mixed = (plus-minus)/(4*e**3)
        expected = (2*scalar[0]-scalar[4])*rate**2-2*scalar[5]*rate*slope
        expected -= (2*f*scalar[0]+grad*scalar[4])*ai2*slope**2
        return abs(float(mixed)-expected)


def scan(sol, axis, left, right, poly):
    h0 = abs(sol(left)[0])
    momentum = h0*math.exp(3*sol(left)[4])
    terms = lambda phi: local_terms(sol,axis,phi,poly)
    pole = brentq(lambda phi:terms(phi)[0],left,right,xtol=5e-16)
    full_grid = np.sort(np.r_[np.linspace(left,right,301),pole])
    offsets = (-1e-4,-1e-6,-1e-8,0.,1e-8,1e-6,1e-4)
    values = [terms(phi) for phi in full_grid]
    assert min(value[1] for value in values) > 0
    validations, action_checks, records = [], [], []
    for ratio in RATIOS:
        k = ratio*h0*math.exp(axis(left))/2
        for label,momenta in (("balanced",(-2*k,k,k)),("unequal",(-2*k,3*k,-k))):
            nodes = []
            for delta in offsets:
                v = terms(pole+delta)
                unit = momentum/v[-1]
                basis = [(1.,0.),(0.,unit)]
                kernels = np.array([vertex(v,momenta,scalar,ta,tb)
                                    for scalar,ta,tb in product(basis,repeat=3)])/(h0*h0)
                assert np.isfinite(kernels).all()
                nodes.append(kernels.tolist())
            for v in (values[0],terms(pole),values[-1]):
                validations.append(spatial_check(v,momentum/v[-1],momenta)/(h0*h0))
            if ratio == RATIOS[-1]:
                for delta in (-1e-6,0.,1e-6):
                    action_checks.append(crossing_action_check(sol,terms,pole+delta,poly,momenta,momentum)/(h0*h0))
            records.append({"entry_K_scalar_over_abs_H":ratio,"triad":label,
                            "offset_kernel_values":nodes})
    assert max(validations)<2e-13 and max(action_checks)<2e-13
    track = []
    k = RATIOS[-1]*h0*math.exp(axis(left))/2
    for phi,v in zip(full_grid,values,strict=True):
        unit = momentum/v[-1]
        basis = [(1.,0.),(0.,unit)]
        kernels = [vertex(v,(-2*k,3*k,-k),scalar,ta,tb)/(h0*h0)
                   for scalar,ta,tb in product(basis,repeat=3)]
        track.append([float(phi),v[0],v[1],*kernels])
    return {"phi_crossing":pole,"C_at_crossing":terms(pole)[1],"min_sampled_C":min(v[1] for v in values),
            "D_at_crossing":terms(pole)[0],"offsets":list(offsets),
            "spatial_replay_max_scaled_error":max(validations),
            "physical_background_mixed_derivative_points":len(action_checks),
            "physical_background_mixed_derivative_max_scaled_error":max(action_checks),
            "unequal_triad_track":track,"triads":records}


def main():
    left = brentq(lambda p:matter(p)[0]-1,-.12,0)
    right = brentq(lambda p:matter(p)[0]-1,0,.16)

    def incoming(s):
        h,y,sigma,_,_ = integrate(s)(left)
        return 3*sigma*sigma/density(left,h,y)

    shear = brentq(lambda s:incoming(s)-.01,0,1e-5,xtol=5e-17)
    sol,axis = background(shear,2e-11)
    tighter,tighter_axis = background(shear,5e-13)
    normal = scan(sol,axis,left,right,COEFFICIENTS["x3"])
    refined = scan(tighter,tighter_axis,left,right,COEFFICIENTS["x3"])
    change = max(float(np.max(np.abs(np.array(a["offset_kernel_values"])-b["offset_kernel_values"])))
                 for a,b in zip(normal["triads"],refined["triads"],strict=True))
    assert change<1e-5
    print(json.dumps({"incoming_shear_fraction":incoming(shear),"full_action_checks":difference_checks(),
                      "native_crossing_scan":normal,"max_scaled_solver_delta":change},indent=2,allow_nan=False))


if __name__=="__main__":
    main()
