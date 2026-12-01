# P-SU independent numerical check

**Date:** 2026-11-30 · **Paper:** `arxiv/paper_su_criterion/main.tex`, v1S.0.12 (not edited)
**Code and raw output:** `research/psu_independent_check/` (`results/full_run.txt` is the complete console log of the committed run)
**Gate:** PAPER_LINEAGE 2026-11-30 and SCIENCE_AUDIT_2026-12: P-SU goes to JCAP only if an independent numerical check reproduces -5 against -35/16.

## Verdict: REPRODUCED

Every number the paper's central claim rests on came out of code that shares no algebra with `research/theory_audit/`. The gate is met for the matter-like contraction. Two things were not computed and are listed at the end.

## What the paper claims

1. **Linear criterion.** On super-Hubble scales `delta N_c = zeta_f - (1/3) int eps zeta_dot dt = zeta_f (1 - I/3)`. For a constant-eps growing mode `I -> eps`, so `lambda = 1 - eps/3` (1/2 for a matter-like contraction). The standard identification `delta N = zeta` holds only when `I -> 0`.
2. **Headline numbers** (eps = 3/2, c_s = 1). The separate universe gives `f_NL = -5`, isotropic. The in-in bispectrum of zeta gives `-35/16 + (15/16) mu^2`, monopole `-15/8`. The two are related by `f_deltaN = f_inin/lambda + f_map`.

## Method

Four scripts, each a different kind of computation.

| Part | Quantity | How |
|---|---|---|
| 1 | `delta N_c / zeta_f`, linear | A Bunch-Davies Mukhanov-Sasaki mode is integrated through horizon exit (ODE, checked against the Hankel solution). At a super-Hubble time it is converted to flat-slice patch data and each patch is evolved with the nonlinear homogeneous FRW equations to the uniform-phi surface. No shift, no threading identity. |
| 2 | separate-universe `f_NL` | `N(pi_i + delta)` from the nonlinear homogeneous equations, finite-differenced: `f = (5/6) N''/N'^2`. |
| 3 | in-in `f_NL` of zeta | The un-reduced ADM action is expanded to cubic order numerically, so there is no integration by parts, boundary term or field redefinition. Hankel modes, time integral on a rotated contour. |
| 4 | `f_map` and the closure | ADM Hamiltonian and momentum constraints solved numerically at second order, then integrated along the fluid worldline. |

The repo's scripts were read only afterwards. They use the reduced Maldacena action with a field redefinition and a classical super-Hubble solution, all in exact sympy. Part 3 is a full quantum in-in on a different form of the action; part 2 has no perturbation theory in it at all. Part 4 does use the same worldline identity as the paper (`N K = d ln sqrt(h)/dt - d_i N^i`, re-derived here), so it is independent in its algebra but not in its starting point.

## Numbers side by side

### Matter-like contraction, eps = 3/2

| Quantity | Paper | This check | Numerical error |
|---|---|---|---|
| `lambda = delta N_c / zeta_f` | 1/2 | 0.50000610 at growth 1e6 (prediction with the finite initial value: 0.50000050) | 1e-5, set by the k^2 gradient term |
| separate-universe `f_NL` | -5 | -5.00002 | 2e-5 |
| in-in `f_NL`, mu = 0 | -35/16 = -2.18750 | -2.18752 | 5e-5 |
| in-in mu^2 coefficient | 15/16 = 0.93750 | 0.93750 | 1e-4 |
| in-in monopole | -15/8 = -1.87500 | -1.87505 | 5e-5 |
| `f_map` initial label, mu = 0 / 0.5 / 1 | -0.62500 / -1.09375 / -2.50000 | -0.62500 / -1.09375 / -2.50000 | 3e-6 |
| `f_map` final label, mu = 0 / 0.5 / 1 | -1.87500 / -1.40625 / 0 | -1.87500 / -1.40625 / 0.00000 | 3e-6 |
| closure `f_inin/lambda + f_map(init)` at five mu | -5 | -5.0000 to -5.0007 | 7e-4 |
| equilateral `f_NL` | -255/128 (half of Cai et al.'s printed -255/64) | -1.99220 | 2e-5 |
| folded `f_NL` | -9/8 (half of the printed -9/4) | -1.12504 | 4e-5 |

The last two rows confirm the paper's statement that Cai et al. (2009) print amplitudes twice their own shape function.

### Does the criterion predict where the two agree and where they fail?

Yes, in every case tested.

| Background | `I` | `delta N_c / zeta_f` measured | `1 - I/3` | `delta N = zeta`? |
|---|---|---|---|---|
| contraction, eps = 1.2 | 1.2 | 0.60004 | 0.60004 | fails by 40% |
| contraction, eps = 1.5 | 1.5 | 0.50005 | 0.50005 | fails by 50% |
| contraction, eps = 2.0 | 2.0 | 0.33340 | 0.33340 | fails by 67% |
| contraction, eps = 2.5 | 2.5 | 0.16674 | 0.16674 | fails by 83% |
| USR, eps_s = 1e-3, 3 e-folds | 1.2e-7 | 1.00000005 | 0.99999996 | holds |
| USR, eps_s = 0.1, 1 e-fold | 5.1e-3 | 0.998295 | 0.998295 | holds to 0.2% |
| USR-like, eps_s = 1.5, 1 e-fold | 0.128 | 0.957414 | 0.957414 | off by 4%, as predicted |

Rows are at `k|tau_i|` = 1e-3 (contraction, growth 1e4) and `k/aH` = 1e-3 (USR). Agreement between the measured ratio and `1 - I/3` is 6e-7 or better there, and degrades as `k^2`, which is the gradient term the paper says it drops (1.6e-3 at `k|tau_i|` = 0.1).

### General constant eps

| eps | separate-universe `f_NL` | in-in vs the paper's general-(eps, n_s) formula, worst of mu = 0, 0.5, 1 | closure sum |
|---|---|---|---|
| 1.2 | -4.99999 | not computed (double precision insufficient) | not computed |
| 1.25 | | 1e-3 | |
| 1.35 | | 3e-5 | -5.0000 +/- 1e-4 |
| 1.5 | -5.00002 | 7e-5 | -5.0000 to -5.0007 |
| 1.8 | | 5e-5 | -5.000000 +/- 4e-6 |
| 2.0 | -5.00006 | 7e-6 | |
| 2.5 | -5.00005 | 1e-3 | |

The closure sum is isotropic at each eps, so the paper's stronger statement (the -5 holds for every constant eps and every spectral index, with the tilt terms cancelling) is reproduced for eps = 1.35, 1.5 and 1.8. `f_map` matches the paper's closed forms for both labels, tilt term included, to 1.3e-4 or better at those three values.

### Controls

- **Maldacena consistency relation**, power-law inflation, eps = 0.05, 0.1, 0.3, 0.5: part 3 returns `5 eps / (6 (1 - eps))`, isotropic, to 1e-7, 3e-7, 2e-6 and 4e-5. This is exact in eps, so it exercises every term of the cubic vertex.
- **USR**, V = const: part 2 returns `f_NL` = 2.5000 (deviation 1e-8 to 2e-4 across nine runs) against the literature 5/2.
- **Constraints**: the linear lapse and shift used in parts 3 and 4 satisfy the first-order Hamiltonian and momentum constraints to 2e-15.

## Convergence and numerical error

- **Part 1.** Mode ODE against the exact Hankel function: 5e-12. Finite-difference error on `N_phi`, `N_pi`: 1e-9 to 2e-5 (step halving). The residual against `1 - I/3` scales as `(k tau_i)^2`: 1.7e-3, 1.6e-5, 4.8e-7 at 0.1, 0.01, 0.001.
- **Part 2.** The finite-duration correction is `-6.4/growth` and is removed with two run lengths. Step-size spread 5e-5 or less; ODE tolerance 1e-10 to 1e-13 moves the result by 9e-6.
- **Part 3.** For eps = 3/2 at `kS|tau_f|` = 3e-3: Gauss-Legendre order 20/32/48, panel ratio 1.2/1.4, contour length 30/60/120 change the result by at most 2e-5. The late-time correction scales as `(kS tau_f)^2` (1e-2, 9e-4, 1e-4, 1e-5 at 0.1, 0.03, 0.01, 0.003) and is extrapolated away. Squeezing `kL/kS` from 1e-2 to 1e-4 moves it by 6e-5. The result is the imaginary part of a quantity about 1e10 larger, so round-off limits the accuracy to about 5e-5.
- **Part 4.** Changing `kS|tau_i|`, `kS|tau_f|`, panels per decade and quadrature order moves `f_map` by at most 3e-7; `kL/kS` from 1e-3 to 1e-4 by 1e-6.

One feature a referee may ask about: for eps >= 2 the squeezed limit of the in-in result is reached only as `(kL/kS)^(2 nu)` with `2 nu = (3 - eps)/(eps - 1)`, because the `P_S P_S` term of the bispectrum is no longer negligible. At eps = 2.5 and `kL/kS` = 1e-3 the mu = 1 value is still 0.17 away from the paper's formula. This does not affect eps = 3/2, where the correction is `(kL/kS)^3`.

## Not computed

- **USR in-in.** The 5/2 was reproduced on the delta-N side only. The un-reduced action needs an O(eps) cancellation in USR that double precision cannot resolve once eps is small enough for the background to be de Sitter. The paper marks this row "not computed here" as well.
- **eps = 1.2 in-in and closure.** Late-time growth of `tau^-9` exhausts double precision. Values at `kS|tau_f|` = 0.2 to 0.4 sit within 1e-2 of the paper's formula but cannot be extrapolated.
- **Out of scope for this check:** `c_s != 1` and true dust, the uniform-density-slice value `-55/16`, the mixed-admixture kernel of Appendix A5, and open gates S13 and S15. Part 1 does bear on S13: the linear identity was tested from a flat initial slice with `zeta_i != 0` and holds, with `I` integrated from `t_i`.

## What this does and does not establish

The numbers and the change of variable between them are correct. The check says nothing on which variable an observer measures, which the paper leaves open.
