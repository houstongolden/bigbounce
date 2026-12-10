# A smooth ADM transition to the sheared Case 1 interior

A family of four smooth transitions connects the tuned canonical exterior to the reconstructed sheared Case 1 interior. The Hubble rate stays negative and the scalar clock stays forward throughout each transition. The principal kinetic check and the angular gradient minimum pass at 401 clock samples per transition. A 19-direction eigenvalue grid provides a sampled speed margin. The smallest sampled squared speed is **0.8159**, occurring in the widest example. This establishes a linear candidate transition for this specified family of ADM actions.

The fixed axial mode transfers from `φ = −5.1` to the outgoing `g = 1` slice. Its classical test-state amplitude ratio is approximately **11.116** for all four widths. The observed variation across widths is about two parts per million. The complex input uses unit coordinate amplitude and `P = −i V ω` in the canonical axial pair, with no quantum normalization. Selecting the interacting vacuum and incoming cubic state requires a separate calculation.

![The minimum sampled squared characteristic speed stays positive through every transition. The four axial amplitude ratios differ by about two parts per million.](smooth-exterior-bridge.png)

## Constructing the action

Write `α = ln a` for the mean log scale, `y = dφ/dt` for the scalar velocity and `s` for the axial shear. Use the unitary ADM kinetic metric term from Case 1, local matter pressure `P = A(φ)X + B(φ)X² − U(φ)`, the braiding term `Γ(φ)y³ tr(K)/3`, and intrinsic-curvature multiplier `F = 1 + 2×10⁶ w(φ) X³`. Here `X = y²/2` in proper time, and its lapse dependence is retained in the ADM action. The switch `w` is smooth and flat at its endpoints. `B = 5w` and `Γ = 0.003w` give the exact exterior and interior prescriptions at the edges.

Blend the two Hubble rates with the switch. Blend their log scalar velocities and add a compact bump `4c w(1−w)`. Solve for `c` by matching the required change in `α` through `dα/dφ = H/y`. That keeps both endpoint volumes and matches the conserved shear normalization `s = s_b exp(−3α)`. Match the axial spatial scale to the original interior at the right edge. Outside the interval use the original exterior and interior trajectories, including the constant exterior axial coordinate normalization set by the transition.

For `b = Γ y³`, the free matter coefficients follow from the metric Euler and lapse equations,

```text
A y² = −2 dH/dt + (db/dt)/3 − B y⁴ − 3 H b − 6 s²
U = 3(H²−s²) − A y²/2 − 3 B y⁴/4 − 3 H b.
```

At positive `y`, the scalar Euler equation follows from the background identity. Independent fourth-order finite differences check the trace metric and scalar Euler equations. Across both reconstruction solvers the largest sampled relative Euler residual is below `2×10⁻⁸`. The right endpoint reproduces the Case 1 coefficients and principal action to integration accuracy. This construction specifies a time-dependent ADM action for the interpolation. A covariant completion and its strong-coupling scale require separate verification.

## Linear screen and transfer

At each sampled clock value, project onto 19 physical angles between the symmetry axis and transverse plane. Use the existing coupled principal action with total derivatives of the lapse-dependent curvature coefficient and braid. With `D = (3H−l−b)/2` and `δ` the transverse rate splitting, the even gradient block has diagonal entries `L = (lG + dG/dt)D − G dD/dt − FD²` and `F`, and off-diagonal entry `−Gδ`. Here `l` is the directional expansion rate and `G = F−2X F_X`. The derivatives include both explicit clock dependence and the evolving background. The even determinant is quadratic in `cos²θ`. Evaluate its endpoints and any interior minimum to check all angles at each sampled time. The scalar kinetic numerator and odd gradient are positive, and the constraint divisor stays negative in the sampled transition range. The exterior endpoint recovers unit characteristic speeds and the interior endpoint reproduces the existing Case 1 calculation.

The axial tensor evolution uses the actual changing volume and proper axial wavelength. In the canonical pair `(h_t, P)`, the equations are `dh_t/dt = P/V` and `dP/dt = −VF K² h_t`. Both solvers propagate across the whole bounce with a fixed comoving wavenumber and a fixed canonical momentum unit. This calculation tests one linear wavenumber and one family of transition profiles.

## One coupled mode through the bounce

For the half-width 0.01 transition, start an initially 45° mode with the same physical wavenumber magnitude as the axial test at the input slice. Evolve all three linear mode pairs with the local quadratic ADM action. The regular lapse and shift solve yields a finite generator at the constraint-coordinate zero near `φ = 0.000796`. Convert the raw matrices to the fixed endpoint momentum convention before comparing solutions. The DOP853 symplectic defect is approximately `1.4×10⁻⁷`. The relative matrix norm discrepancy is approximately `3.6×10⁻⁸` on one shared background and `6.9×10⁻⁶` when the exterior and bridge backgrounds are independently integrated. This comparison separates transfer-integration precision from sensitivity to the reconstructed background. The independent-background comparison is the applicable cross-solver precision for this receipt.

The angles are continuous only in the principal polynomial test at sampled time slices. A certified bound between time samples, the covariant extension, and the strong-coupling scale remain open. This calculation supplies linear transfer for a specified ADM completion and initial state. Higher-order evolution and state statistics still determine the outgoing cubic observable.

## Reproduce

Run on CPU with Python 3.14.4, NumPy 2.5.5 and SciPy 1.18.1.

```sh
OPENBLAS_NUM_THREADS=1 python -B smooth_exterior_bridge.py > bridge-replay.json
cmp smooth-exterior-bridge.json bridge-replay.json
python -B plot_smooth_exterior_bridge.py  # Matplotlib 3.11.2
```

The numerical receipt records the exact fits, all minima, and transfer matrices. The previous [canonical exterior screen](CANONICAL-EXTERIOR-SCREEN.md) establishes the input history. Background reconstruction and the perturbation equations were independently checked with Codex/Astra. Claude Code Sonnet 5.5 reviewed the sampled-stability and transfer claim boundaries. The quadratic ADM extraction preserves 338 original Case 1 matrix evaluations exactly.

Sources: [Ilyas et al., DHOST Bounce](https://arxiv.org/abs/2002.08269) · [Gleyzes et al., ADM scalar–tensor construction](https://arxiv.org/abs/1404.6495).
