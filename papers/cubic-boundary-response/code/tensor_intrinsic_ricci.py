"""Compare transverse induced Ricci eigenvalues on the outgoing scalar slice."""


def curvature_amplitudes(linear, fundamental, third, axial, scalar):
    actual = (fundamental - 2 * linear * scalar, 9 * third + 2 * linear * scalar)
    return actual, (actual[0] - 2 * axial * linear, actual[1])
