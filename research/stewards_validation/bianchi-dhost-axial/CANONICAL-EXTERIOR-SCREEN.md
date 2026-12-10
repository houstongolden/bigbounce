# Canonical exterior matching for the sheared Case 1 bounce

An abrupt junction to a canonical scalar with the original Case 1 potential has one sign-changing constraint root in a scan of 4,097 slices on the connected contracting branch. The two solvers place it at `φ = −0.01797265`. The exterior scalar velocity there is `−1.969 × 10⁻⁴`, while the interior velocity is `+4.293 × 10⁻²`. The root reverses the forward scalar clock. Both solvers find the same sign of mismatch at every sampled cut with a contracting exterior and forward clock.

At `φ = −0.04`, we tune the exterior potential amplitude to **0.07809** of the Case 1 value to enforce the exterior Friedmann constraint on the momentum-matched data. This exterior stays contracting back to `φ = −12`, spanning **4.9783** e-folds to the interface. Its past endpoint approaches the kinetic and shear regime with **ε = 3.0000000026** and **11.42%** normalized shear. The isotropic ekpyrotic scaling solution for the published Case 1 potential has `ε = 10`. This constructs background data for the chosen reduced prescription at one surface. A physical splice and perturbation transfer require a compatible boundary action or a smooth transition.

![Five sampled points of the tuned exterior. The slow-roll parameter approaches three toward the past and the normalized shear rises to 11.42 percent.](canonical-exterior-screen.png)

## Matching calculation

Take the axial Bianchi I convention `a_parallel = a exp(2b)`, `a_perp = a exp(−b)`, `s = db/dt` and `y = dφ/dt`. The reduced Case 1 homogeneous Lagrangian per physical volume in proper time is

```text
L/V = -3H² + 3s² + (1-g)y²/2 + βy⁴/4 - U(φ) + ΓHy³.
```

Its lapse constraint yields the source Friedmann equation with the braiding energy term `3 Γ H y³`. Fix a common induced metric and scalar at the slice and use continuity of the reduced momenta as the junction prescription. The momenta per common volume are `−6H + Γy³`, `6s`, and `(1−g)y + βy³ + 3ΓHy²` for log mean scale factor, shear coordinate, and scalar. The canonical exterior has momenta `−6H_c`, `6s_c`, and `y_c`. These reduced matching assumptions determine the candidate data at each surface,

```text
H_c = H − Γy³/6
s_c = s
y_c = (1−g)y + βy³ + 3ΓHy²
U_required = 3H_c² − 3s_c² − y_c²/2.
```

Compare the required potential with the published potential at the same scalar value. The root check brackets sampled sign changes and checks solver agreement. It does not supply a rigorous bound between sample points. The calculation assumes compatible reduced boundary terms and vanishing shell contributions. The trace of the extrinsic curvature can jump because the braiding term shifts the metric momentum. Testing this reduced prescription does not derive a junction for the full DHOST action. It supplies a precise test of this sharp canonical splice. It leaves other exterior actions and smooth transitions open.

## Why the past matters

For the rescaled negative potential, integrate using `u = y_c/|H_c|`, `r = s_c/|H_c|` as dynamical variables and check the canonical constraint as a numerical residual. Here `ε = u²/2 + 3r²`, `U/H_c² = 3−ε`, and `d ln a/dφ = −1/u`. The two solvers agree on all sampled endpoints.

In a canonical Bianchi I era with negligible anisotropic stress, `s ∝ a⁻³`. Therefore `d ln |r| / d ln a = ε−3`. If nonzero shear is present at the junction and `ε ≥ 3+δ` for a fixed positive `δ` arbitrarily far into the past, normalized shear grows with every backward e-fold. An infinite isotropic ekpyrotic past cannot remain in that regime under those assumptions. A finite ekpyrotic era with a separate earlier preparation remains possible.

A useful next test is a smooth, specified transition that matches the background and linear mode transfer while fixing the higher-order incoming data. The measured cancellation direction in the [full-state calculation](TENSOR-STATE-TRANSPORT.md) makes that higher-order acceptance essential.

## Where the axial mode reaches high frequency

Carry the interior computation's comoving axial wavenumber into the tuned exterior and keep the induced axial scale factor continuous. With `K = k/a_parallel`, the luminal principal frequency obeys `|dK/dt|/K² = |H+2s|/K`. Measure curvature by `R = (R_abcd R^abcd)^(1/4)` from the three directional rates and their time derivatives.

At the interface, `K/R = 0.109` and the principal-frequency drift is `1.55`. On the earlier exterior, both solvers locate the illustrative thresholds `K/R ≥ 100` and `|dK/dt|/K² ≤ 0.01` at **1.9568 e-folds** of contraction before the interface. The drift at the crossing is `0.00118`. This selects a candidate region to prepare a high-frequency axial state in this tuned model. Finite-frequency mass terms, polarization mixing, state selection, and transfer of the higher-order perturbations remain to be checked. Codex/Astra independently checked the directional redshift, curvature invariant, and interpretation of the thresholds.

## Reproduction

On the Pro, Python 3.14.4 with NumPy 2.5.5 and SciPy 1.18.1:

```sh
OPENBLAS_NUM_THREADS=1 python -B canonical_exterior_screen.py > exterior-replay.json
cmp canonical-exterior-screen.json exterior-replay.json
python -B plot_canonical_exterior_screen.py  # Matplotlib 3.11.2
```

The script reuses the existing one-percent-shear background and turnaround integrator. The [numerical receipt](canonical-exterior-screen.json) contains the root, resolved background and momenta, and the exterior trace and constraint residual for DOP853 and Radau.

Primary comparison sources: [Ilyas et al., DHOST Bounce](https://arxiv.org/abs/2002.08269), [Zhu et al., perturbations in a DHOST bounce with specified initial families](https://arxiv.org/abs/2108.01339), [Nishi et al., Horndeski junction conditions](https://arxiv.org/abs/1401.1045), and [Padilla and Sivanesan, variational boundary and junction terms](https://arxiv.org/abs/1206.1258).

Codex evaluated the numerical projection on the Pro. Codex/Astra independently audited the applicability of published matching results. Claude Code Sonnet 5.5 checked the momenta, constraint projection, shear equation and claim scope.
