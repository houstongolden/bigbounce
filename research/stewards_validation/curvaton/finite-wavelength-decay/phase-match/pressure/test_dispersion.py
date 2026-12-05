"""Check the subhorizon gradient term and the Jeans threshold separately."""
import numpy as np
from scipy.linalg import eigvals

for x in (.001,.01552,.022):
    cs2=x*x/(4+x*x)
    for gravity in (0.,.5*x*x*cs2,2*x*x*cs2):
        # Static local patch: continuity, Euler and Poisson for potential flow.
        system=np.array([[0.,-x*x],[cs2-gravity/x**2,0.]])
        omega2=-eigvals(system)**2
        np.testing.assert_allclose(omega2,x*x*cs2-gravity,rtol=1e-13)
    exact=x*x/(1+np.hypot(1,x))
    assert abs(x*np.sqrt(cs2)/exact-1)<x*x/7
print("Free beat and gravitational Jeans sign passed for three momenta")
