"""Reverse the eigenvalue pattern at the same shear fraction."""
from certify import B, entry, certify

windows = {
    False: [('0.45599633','0.45599636'), ('0.38233262','0.38233265')],
    True: [('0.43315407','0.43315410'), ('0.36692915','0.36692918')],
}

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions')
    center, radius = B('1.7725099365127051e-6'), B('3e-22')
    for sign in (-1, 1):
        assert sign*(entry(-(center+sign*radius))[1]-B('.01')) > 0
    seed = -(center+B(0, radius))
    initial, frac = entry(seed)
    assert frac.contains(B('.01')) and initial[2] < 0
    for kinetic, brackets in windows.items():
        certify(initial, seed, kinetic, brackets)
    print('PASS negative shear, both clocks')
