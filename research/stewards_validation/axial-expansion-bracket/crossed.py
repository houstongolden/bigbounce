"""Change only one endpoint clock at the fixed reference events."""
from proper_band import BAND, system
from certify import B, entry, bounce, evolve, boundary, ENTRY, EXIT

CASES = [(a, c, B(r)-B('1e-7'), B(r)+B('1e-7'), incoming)
         for a, c, r, incoming in (
             (300, 600000, '.42794636', False),
             (300, 600000, '.46182381', True),
             (0, 2000000, '.36334781', False),
             (0, 2000000, '.38619114', True))]


def check():
    seed = B('1.7725099365127051e-6')+B(0, B('3e-22'))
    z, fraction = entry(seed)
    assert fraction.contains(B('.01'))
    scale = -z[0]/z[2]
    for case in CASES:
        incoming = case[4]
        for x in (BAND, case[2]**2, case[3]**2):
            z.extend([B(1), boundary(ENTRY, z, scale, case, x, incoming)[0], B(0)])
        z.extend([B(0), boundary(ENTRY, z, scale, case, BAND, incoming)[1], B(0)])
    rhs = system(scale, CASES)
    mid = evolve(rhs, ENTRY, B(0), z, 1)
    assert all(u.overlaps(v) for u, v in zip(mid[:3], bounce(seed)))
    mid[:3] = bounce(seed)
    out = evolve(rhs, B(0), EXIT, mid, 1)
    for j, case in enumerate(CASES):
        a, c, lo, hi, incoming = case
        i = 4+12*j
        u, v = out[i:i+2]
        du, dv = out[i+9:i+11]
        target, derivative, _ = boundary(EXIT, out, scale, case, BAND, not incoming)
        slope = dv-derivative*u-target*du
        residual = []
        for k, r in enumerate((lo, hi), 1):
            u, v = out[i+3*k:i+3*k+2]
            target = boundary(EXIT, out, scale, case, r*r, not incoming)[0]
            residual.append(v-target*u)
        print(a, c, 'X to field' if incoming else 'field to X', lo.str(10), hi.str(10),
              'slope', slope.str(7), 'edges', *(v.str(6) for v in residual), flush=True)
        assert slope > 0 and residual[0] < 0 < residual[1]
    print('PASS: one simple root for each crossed pair on the full band')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    check()
