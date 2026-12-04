# FPV one-pivot covariance check

Run check.py with Python, NumPy and SciPy. result.json records tolerances 2e-10 and 2e-11 in order. All times and wave numbers use unreduced Planck units, a at the bounce equals one. The source is [FPV v1](https://arxiv.org/pdf/2509.06148v1), Tables I–II, Eqs. 25–34, 43, 48, 54–55 and Fig. 9. The reference notebook supplies the unrounded pivot 5.437100977647855e-29. Initialization and readout occur at cosmic times -1e12 and +1e12. The input Hankel solution at this finite time extrapolates the quasi-dust vacuum to k|eta_eff|=1.3921e-22. An initially subhorizon evolution of this mode is outside this test.

Independent implementation, using piecewise linear cosmic time, local velocity rescaling, a 45-degree orthogonal vacuum basis, Hankel recurrence and separately evolved real position and velocity responses. The normalized initial imaginary logarithmic velocity follows from the canonical Wronskian, -1/(2 a^3 |Q|^2), after a common initial rephasing. Background, dressed-metric equations, inverse-momentum prescriptions, finite-time vacuum, inputs and SciPy DOP853 family are shared. The mixed coefficient 9 (diagonal 18) and distinct inverse-momentum and inverse-square substitutions follow the printed equations.

A single coherent equal-amplitude input gives 2.116691676e-9, within 0.062% of the quoted 2.118e-9. Independent equal-variance oscillators give 1.382182425e-9. In the original field basis the coherent interference is twice the real transfer product 3.672546256e-10. With the independent input covariance the expectation of that interference is zero. The physical outgoing fields can still be correlated. Rotated seed powers also sum to the same trace. The relative transfer phase in the common Hankel convention is bounded by 3e-67 rad from the sum of the two imaginary-to-real amplitude ratios. A rephasing of initial oscillators changes the coherent superposition convention. No inference across pivots or constraints on the observed sky follows from this calculation.

![One-pivot curvature power for the separate fields, independent sum, interference and coherent sum.](powers.png)

| Contribution | Dimensionless curvature power in units of 1e-9 |
|---|---:|
| First field alone | 0.105659 |
| Second field alone | 1.276524 |
| Independent seeds | 1.382182 |
| Coherent interference | 0.734509 |
| Coherent seeds | 2.116692 |

At fixed pivot and epoch, equal-phase coherent excitation adds the two amplitudes before squaring. Independent vacuum oscillators contribute the sum of their powers. Interference accounts for the entire difference. Tightening solver tolerance tenfold changed the independent power by 2.15 parts per billion or less.

[Machine-readable powers](powers.csv) · [Plot source](plot.py) · [Full numerical results](result.json) · [Original authors’ notebook revision](https://github.com/EFrion/Quasi-Dust-Ekpyrotic-Bouncing-Model/tree/59aacf3139232cb057f04fbb81ad052b6ed015db)
