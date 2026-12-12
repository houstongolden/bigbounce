"""Negative controls for the cubic interval guard at single states."""
import angle_certificate as cert

B = cert.B
origin = cert.bounce(cert.seed)
assert cert.screen(B(0),origin)
# At the equal-shear example the perpendicular gradient has a negative eigenvalue.
assert not cert.screen(B(0),[B(0),(B(1997)/150000).sqrt(),(B(2017)/6000000000).sqrt()])
# A negative speed elsewhere is not required to reject an impossible strict bound.
cert.ceiling = B(1)
assert not cert.screen(B(0),origin)
print("PASS: calibrated origin accepted, equal-shear counterexample and unit ceiling rejected")
