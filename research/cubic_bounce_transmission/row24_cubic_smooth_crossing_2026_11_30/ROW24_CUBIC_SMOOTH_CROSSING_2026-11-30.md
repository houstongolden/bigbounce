# Row 24: the raw-ADM cubic term through a smooth zero of Hdot (LQC effective dust, poly)

**Date:** 2026-11-30. **Ledger:** `NEXT_SCIENCE_LEDGER.md` row 24. **Paper:** A3M v3M.1.1, Sec. III C, Table II.
**Venue:** MacBook Air, system Python 3.9.6 (numpy 1.26.4, scipy 1.13.1, sympy 1.14.0), local CPU, $0.
Wall clock: gate script 3.4 s, production run 217 s (10 cores, about 14 CPU-min).
**Artifacts (this directory):** `row24_engine.py`, `row24_gate_quintin.py` -> `gate_quintin.json`, `gate_quintin.log`;
`row24_run.py` -> `results.json`, `row24_run.log`. Manifest:
`reproducibility/manifests/experiments/a3-row24-cubic-smooth-crossing.json`.
Every number below is produced by the committed scripts. Nothing was tuned to a target.

## Result

| background | `f_NL^after`, principal value | time-symmetric family | time-asymmetric direction |
|---|---|---|---|
| Quintin-type (no crossing) | `-1.2488` (`eta* = 50 eta_B`), `-1.2492` (`eta* = 15 eta_B`) | none exists | none exists |
| LQC effective dust | **`-1.2497`** | `[-1.2498, -1.2496]` for `nu` in `[-1, pi]`, while `R` runs `0.34 -> 1.00` | `[-1.2498, -1.2496]` for `|nu_a| <= 1` |
| poly, `a = 1 + eta^2` | **`-1.2496`** | `[-1.2498, -1.2492]` for `nu` in `[-1, 3.02]`, while `R` runs `0.17 -> 1.00` | `f = -1.2496 - 0.381 nu_a`: `[-1.63, -0.87]` for `|nu_a| <= 1` |

(`k eta_B = 1e-3`, squeezed isoceles `k_L/k_S = 0.02`, `eta* = 15 eta_B`.)

In words: the cubic-order amplitude on LQC and poly is `-1.25`, the same as on the Quintin-type background.
It is a Hadamard finite part, not a convergent integral. Along the time-symmetric one-parameter family the
value does not move, although the linear transfer alone moves from `-1.60` to `-0.55` (LQC) and from `-2.54` to
`-0.43` (poly); the cubic term compensates exactly. A time-asymmetric continuation leaves LQC unchanged and
moves poly linearly, slope `-0.381` per unit.

The linear-transfer numbers `-1.094` and `-1.140` were never predictions for `f_NL^after`, and are not.
With them, `Delta = f_NL^after - T (-35/16) = -0.156` (LQC) and `-0.109` (poly) at the principal value. That
split depends on the continuation parameter (`Delta` runs from `+0.36` to `-0.70` on LQC, `+1.29` to `-0.82` on
poly); only the sum is stable.

All three time-symmetric backgrounds give values within `8e-4` of `-5/4` at `eta* = 15 eta_B`. There is no
analytic derivation of that number here. It is not claimed to be exact.

## What was done

**Kernel.** The committed 184-term raw ADM cubic kernel of `../lane9b2_s2_rawadm/lane9b2_s2_rawadm.py`,
imported unmodified, together with its dust-contraction contour. Reading as in row 9b: `a(t)` is given, and the
perturbation is the classical single-scalar continuation on it, `phidot^2 = -2 Hdot`, `V = 3H^2 + Hdot`.

**Chart.** Cosmic-time Bardeen variables `(Phi, P, zeta)` with `P = psi = (Phidot + H Phi)/Hdot`:

```
Phidot = Hdot P - H Phi,   Pdot = -(1 + k^2/(a^2 Hdot)) Phi,   zetadot = k^2 H Phi/(a^2 Hdot)
N1 = zetadot/H = k^2 Phi/(a^2 Hdot),    psi = P,    zeta = Phi - H P
```

The system and the kernel legs are regular at `H = 0`; the only singular coefficient is `1/Hdot`. On the
Quintin-type background `Phi` and `P` are continuous across the `Hdot` jump.

**Power counting at a simple zero of Hdot** (distance `u`): `zeta ~ ln|u|`, `psi ~ ln|u|`, `N1 ~ 1/u`,
`zetadot = H N1`. On the constraint surface `(H + zetadot)/(1 + N1) = H` exactly, which cancels the cubic
pole. What is left:

* a **double pole** from the matter kinetic term, `a^3 Hdot N1^3 -> 6 prod_j(k_j^2 Phi_j)/(a^3 Hddot^2) / u^2`,
  with no logarithm. Measured coefficient vs this formula: agreement to `3e-14` at all four crossings
  (`results.json`, `pole_structure`); cubic-pole coefficient zero to rounding (`4e-15` of the double pole);
* **simple poles** multiplied by `ln^0`, `ln^1` and `ln^2` of `|u|` (no `ln^3`).

So a principal value is not enough: the double pole needs a Hadamard finite part. This answers the question
the ledger row posed.

**Continuation.** Every solution is `y = F(u) + G(u) ln|u|` with `F`, `G` analytic. They are obtained
without a series, from the monodromy of the linear system on a circle `|u| = r` in the complex plane.
Linear continuation: `y(right) = F + G (ln|u| + nu')`, `nu' = 0` the principal value. Row 9b's parameter
`nu` is `nu'_1 = -nu`, `nu'_2 = +nu` (maps into itself under time reversal; reproduces row 9b's `R(nu = pi) = 1`
on LQC and `R(3.0232) = 1` on poly). The other direction is `nu'_1 = nu'_2 = nu_a`.

**Finite part.** The cubic integrand is `sum_m ln^m|u| G_m(u)` with `G_m` meromorphic. Laurent coefficients
are taken on the same circle by FFT, and the integral over `|u| < r` is done in closed form: excise
`(-delta, delta e^{-nu'})` (the interval on which `zeta` is continuous), discard `delta^{-1} ln^j delta`, send
`delta -> 0`. Outside the circle the integral is ordinary Gauss-Legendre quadrature on the real axis.

## Gates

| gate | content | result |
|---|---|---|
| existing pipeline on this machine | `lane9b2_s2_rawadm.py` re-run on the Air | `-1.24883`, identical to the committed value |
| **A** | new chart on the sharp Quintin-type background vs lane 9b-2 | `-1.248829 / -1.245707 / -1.243712` at `k eta_B = 1e-3 / 3e-3 / 1e-2`, difference `2e-7`; `f_before = -2.187275` |
| **B, one-sided** | Quintin jump smoothed over half-width `d` (simple zero of `Hdot`, finite part used), `d = 0.1 ... 0.0125` | `-0.930, -1.2137, -1.24463, -1.24831`; converges as `d^3.07`; Richardson limit `-1.248805`, `2.4e-5` from sharp |
| **B, time-symmetric** | same, with `H(0) = 0` imposed | `-1.248748, -1.248806, -1.248823, -1.248827`; limit `-1.248829`, `1.3e-7` from sharp |
| linear | `R` at the principal value vs row 9b closed forms | `0.499963` vs `1/2`; `0.374993` vs `3/8` |
| circle radius | `r` halved and doubled (moves an O(1) piece between the analytic finite part and the quadrature) | unchanged to `3e-11`, also at `nu = 1` and `nu_a = 0.5` |
| quadrature step, contour | step halved; contour angle doubled; contour points halved | unchanged to `1e-12` |
| dust match point | LQC `t = -500, -2000, -8000`; poly `eta = -200, -400, -800 eta_B` | spread `7e-6` (LQC), `3e-5` (poly) |
| reparametrisation (poly) | excision symmetric in `w`, `eta = w + kappa w^3`, `kappa = 0, 0.3, 1` | unchanged to `3e-11`, also at `nu_a = 0.5` (`-1.4400461` for all three) |

Gate B is the one that tests the new ingredient. Note that the one-sided smoothed background is not
time-symmetric at finite `d` (its two crossings sit at `-0.5155` and `+0.5092` for `d = 0.1`) and its value
is far from `-1.25` there (`-0.93`), while the time-symmetric smoothing sits at `-1.2487` for every `d`.

**Dependence on `k` and on the evaluation time** (principal value):

| `k eta_B` | LQC, `eta*/eta_B = 10, 15, 20, 30` | poly, same |
|---|---|---|
| `1e-3` | `-1.24985, -1.24972, -1.24967, -1.24958` | `-1.24965, -1.24962, -1.24959, -1.24951` |
| `3e-3` | `-1.24966, -1.24933, -1.24903, -1.24821` | `-1.24950, -1.24931, -1.24904, -1.24829` |
| `1e-2` | `-1.24744, -1.24497, -1.24169` | `-1.24787, -1.24576, -1.24282` |

## What is and is not established

Established, by computation: the power counting above; a finite-part value on each background with its
convergence; no dependence on the time-symmetric continuation parameter; no dependence on the asymmetric one
on LQC and a linear dependence on poly.

Not established:

1. **The finite part is a definition.** A divergent term (`2 c_2/delta` per crossing, a total time derivative)
   is discarded. Other cubic-order completions of the linear continuation exist: the linear family is a
   momentum kick at the crossing, and its nonlinear completion is not unique. Only this one was computed.
   Gate B shows it is the completion that a smoothed `Hdot` jump tends to.
2. **LQC.** The cubic action is general relativity's on the given `a(t)`. The effective theory's own cubic
   action was not derived (the double pole comes from the term that uses `phidot^2 = -2 Hdot`, which on this
   background differs from the dust `rho + p`).
3. **Why `-1.25`.** The agreement between three time-symmetric backgrounds, and the independence of `nu`, are
   numerical findings. No derivation is offered, and `-5/4` is not claimed as exact.
4. **Range.** `|nu_a| <= 1` is an illustration of an order-one shift; the parameter is unbounded and nothing
   here fixes it.

## Next step

Derive the common value analytically (candidate: a symmetry argument for time-symmetric backgrounds with a
time-symmetric continuation, with only the dust asymptotics entering), and test it on a time-symmetric bounce
whose expansion phase is not dust.
