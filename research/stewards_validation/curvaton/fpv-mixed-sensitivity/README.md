# Mixed mass sensitivity at the released pivot

Premeasurement interpretation: changing the common off-diagonal coefficient from −9 through −13.5 to −18 is a deformation of the published effective mode equations. Matching one low-density classical coefficient supplies no quantum prescription at the bounce. The endpoint, finite-slice Hankel state, pivot, and background are held fixed. Independent columns add in power; simultaneous columns include a signed interference term. The rotated independent state uses equal uncorrelated seeds.

Final dimensionless curvature powers at t = +10¹², in units of 10⁻⁹, for k = 5.437100977647855 × 10⁻²⁹ and preparation at t = −10¹².

| Coefficient | φ column | ψ column | Independent sum | Simultaneous seed | Interference |
|---:|---:|---:|---:|---:|---:|
| −9 | 0.105659 | 1.276524 | 1.382182 | 2.116692 | +0.734509 |
| −13.5 | 0.028292 | 2.626248 | 2.654539 | 3.199702 | +0.545162 |
| −18 | 0.020210 | 5.158921 | 5.179131 | 4.533341 | −0.645790 |

The ψ column dominates throughout. The simultaneous seed interferes constructively at the first two sampled coefficients and destructively at −18. One pivot tests amplitude only. The original coefficient reproduces the prior integrator baseline, which differs from the saved notebook power by 0.084%.

Run `python check.py` with NumPy, SciPy and POSIX patch. The patch shows the only physical intervention and the rotation used for validation against the adjacent SHA-256-pinned solver. The symmetric mass matrix was checked at each RHS call. Tightening relative tolerance from 3×10⁻⁹ to 3×10⁻¹¹ changed any reported state power by at most 2.25×10⁻⁸ fractionally. A fresh propagation of the two seeds rotated by 0.63 radians preserved summed power to 3.8×10⁻¹¹. The same finite background yielded initial density 5.3364×10⁻²⁶ and expanding equality t = 3.63524×10⁶ throughout. See the [baseline](../fpv-reproduction/README.md), [coefficient derivation](../fpv-regular-turnaround/README.md) and [published model](https://doi.org/10.1088/1361-6382/ae3423).

An independent check used the separately coded piecewise cosmic-time integration, a rotated oscillator basis and real position/velocity responses. The coherent and independent totals across all three coefficients agreed with the original implementation to within 7e-10 fractionally. Both integrations use the same effective background, finite-time Hankel initialization and SciPy solver family. Run `python crosscheck.py` to reproduce the [second numerical receipt](crosscheck.json).
