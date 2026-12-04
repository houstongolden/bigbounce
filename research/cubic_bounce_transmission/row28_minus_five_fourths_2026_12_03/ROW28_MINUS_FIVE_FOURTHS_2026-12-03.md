# Row 28: why the post-bounce amplitude is −5/4

Date: 2026-12-03. Lane A3M. Check script: `row28_check.py` (this directory), output `row28_check.log`,
`results.json`. Manifest: `reproducibility/manifests/experiments/a3-row28-minus-five-fourths.json`.

## Result

For a time-symmetric bounce, `a(-t) = a(t)`, crossed with a time-symmetric continuation, the tree-level
squeezed bispectrum of `zeta` after the bounce, in the isosceles configuration `k_2 = k_3` used in row 24, is

```
f_NL^after = (5/6) * (-3/2) = -5/4
```

in the limit `k_S T -> 0`, `k_L/k_S -> 0`, `T/eta_B -> infinity` (in that order). It does not depend on the
shape of `a(t)`, on the asymptotic equation of state, or on the time-symmetric continuation parameter `nu`.
It is not a property of dust. (The same steps give `-(5/12) d` in `d` spatial dimensions; only `d = 3` was checked.)

Three inputs are used: the constant shift of `zeta` is a rescaling of `a` (dilation), time reversal, and the
exchange symmetry of the two short legs. Each step below is checked numerically against the row-24 engine.

What is not fixed by the argument: the dependence on the angle between the long and short wavevectors.
Numerically the full squeezed limit is `f(mu) = -5/4 + (5/4) I mu^2` with `I` background- and
continuation-dependent (Sec. 6). The row-24 number is the `mu = 0` value.

## 1. Setting and the response formula

Conventions as in row 24 and lane 9b-2: raw ADM action in `zeta` gauge, `sqrt(h) = a^3 e^{3 zeta}`,
`eps = -Hdot/H^2`, `L_2 = a^3 eps zetadot^2 - a eps (grad zeta)^2`, canonical momentum
`p = 2 a^3 eps zetadot`. For a real basis `(x, y)` of the linear solutions at wavenumber `k`, the Wronskian is
`W = x p_y - y p_x` (constant; `W = k` for the engine's `(b_1, b_2)` in its normalisation).

The cubic kernel defines a trilinear form on linear solutions, integrated over a time window,

```
R(a; b, c) = int_{-T}^{T} dt K_3[a_L, b_S', c_S](t),
```

first slot the long leg `k_L`, the other two the short legs. The mode function is
`u = (b_1 - i b_2)/sqrt(2k)`. On super-horizon scales in the contracting matter phase the vacuum mode is the
growing solution `G` times a large real number plus `i` times a small multiple of a second solution, so the
tree-level in-in bispectrum `B = -2 Im[ prod u(T) * R(u*, u*, u*) ]` reduces at leading order to a classical
second-order response:

```
f_NL = (5/6) zeta2_S(T) / (zeta_L(T) zeta_S(T)),
zeta2_S(T) = (1/W) [ y(T) R(G; x, G) - x(T) R(G; y, G) ]          (1)
```

for any real basis `(x, y)` of the short leg. Check: the script evaluates (1) with the raw window integrals
and reproduces the engine's window term to all printed digits (`classical response with raw integrals` vs
`engine window`, e.g. −1.302021 both on LQC).

The window is `[-T, T]` with `eta_B << T << 1/k_S`. The contributions from before `-T` are small and vanish
as `T` grows (LQC: +0.052 at `T = 15 eta_B`, +0.0011 at `T = 60 eta_B`); see Sec. 5.

## 2. Time-reversal eigenbasis

On a time-symmetric background the linear equation is invariant under `t -> -t`, so each leg has one even
and one odd solution, `e(-t) = e(t)`, `o(-t) = -o(t)`. As `k -> 0`,

```
e -> 1,        o(t) -> c_o * FP int_0^t dt'/(a^3 eps),        a^3 eps odot = c_o,
```

normalised to `e(T) = o(T) = 1`, so `o(-T) = -1` and `W(e, o) = 2 c_o`. (`FP`: the finite part through the
zeros of `Hdot`; the principal value or any member of row 9b's time-symmetric family.)

The growing mode of the contracting phase is the solution that vanishes on the far contracting side (it
falls as `|eta|^-3` there) and tends to a constant after the bounce. Hence, up to `O((eta_B/T)^3)`,

```
G = (e + o)/2,      G(-T) = 0,      G(T) = 1                        (2)
```

on each leg. Check: the script projects `G` on `(e, o)` with the symplectic product; the even and odd
fractions are 0.5021/0.4979 at `T = 15 eta_B` and 0.50005/0.49995 at `T = 60 eta_B` (LQC), 0.500014/0.499986
for the non-dust background of Sec. 7.

## 3. The three identities

Write `Rt` for `R` with the total derivative removed. The raw Lagrangian contains
`d/dt(-2 a^3 H e^{3 zeta})`; its cubic part contributes the boundary term `[-54 a^3 H x_1 x_2 x_3]_{-T}^{T}`
to `R`, which equals `-108 a^3 H(T)` when the number of odd legs is even and `0` when it is odd. It cancels
in the combination (3) below, as a total derivative in `zeta` alone must.

**S1, selection rule.** Under `t -> -t` the bulk Lagrangian density on a time-symmetric background obeys
`K_3[a, b, c](-t) = K_3[Ta, Tb, Tc](t)`, with `(Ta)(t) = a(-t)`. On eigen-legs the integrand is therefore odd
in `t` when the number of odd legs is odd, and the symmetric integral vanishes:

```
Rt(o; e, e) = Rt(e; o, e) = Rt(e; e, o) = Rt(o; o, o) = 0.
```

This requires the finite part at the zeros of `Hdot` to be taken time-symmetrically.

**S2, exchange.** For `k_2 = k_3` the trilinear form is symmetric in its two short slots:
`R(o; o, e) = R(o; e, o)`.

**S3, dilation.** The action depends on `a` and a constant part of `zeta` only through `a e^{zeta}`
(`h_ij = a^2 e^{2 zeta} delta_ij`), at fixed `H(t)`. A long leg equal to 1 is therefore the derivative of the
quadratic kernel under `a -> a e^{lambda}`:

```
K_3[1; x, y] = 3 * (2 a^3 eps xdot ydot) - 2 a eps k_S^2 x y.
```

As `k_S -> 0` the first term integrates exactly, because `a^3 eps ydot` is conserved:

```
Rt(e; x, o) = 6 c_o [x(T) - x(-T)]   =>   Rt(e; o, o) = 12 c_o = 6 W,     Rt(e; e, e) = 0.
```

## 4. Assembly

Insert (2) in (1) with `(x, y) = (e, o)`, `e(T) = o(T) = 1`:

```
zeta2_S(T) = (1/4W) [ R(e;e,e) + R(e;e,o) + R(o;e,e) + R(o;e,o)
                    - R(e;o,e) - R(e;o,o) - R(o;o,e) - R(o;o,o) ]            (3)
           = (1/4W) [ Rt(e;e,e) - Rt(e;o,o) ]          (S1 removes four terms, S2 cancels two)
           = (1/4W) (0 - 6W) = -3/2                    (S3)
```

in units `zeta_L(T) = zeta_S(T) = 1`. So `f_NL = (5/6)(-3/2) = -5/4`.

Every term with an odd long leg drops out by symmetry. What remains is the constant half of the long mode
acting on the short mode by dilation.

**Reading.** With `p_S` conserved, `zeta_S(T) = int p_S dt / (2 a^3 e^{3 zeta_L(t)} eps)`. To first order the
short mode's growth is reduced by `3 <zeta_L>`, the mean of the long mode weighted by the short mode's own
growth rate `odot`. With `zeta_L(t) = zeta_L(T)(1 + o(t))/2` and `int odot o dt = [o^2/2] = 0`, the mean is
exactly half the final value: `d ln zeta_S / d zeta_L = -3 * 1/2`. This is the same one-half as P-SU's
`delta N_c / zeta_f = 1/2` on a time-symmetric history. The reading uses only the `3 lambda a^3 eps zetadot^2`
vertex; the terms of the full kernel that involve `zetadot_L` are the ones S1 and S2 remove.

**Equivalent algebraic form (sympy, `algebra_gate`).** Parametrise the map from data at `-T` to data at `T`
in the squeezed sector to second order, `(c, d) -> (c + alpha d + a_ij ..., d + b_ij ...)`, with `c` the
constant and `d` the momentum. Impose dilation (`a_cc = a_cd = b_cc = b_cd = 0`), time reversal (the map
conjugated by the flip is its own inverse) and conservation of the symplectic form `e^{3 c_L} dc ^ dd`. The
solution is unique in the coefficient that matters: `a_dd = -3 alpha^2/2`, i.e. `(6/5) f_NL = -3/2`,
independent of the linear transfer `alpha`. This is why the value does not move while `nu` changes the
linear transfer sixfold.

## 5. Numerical checks (`row28_check.log`)

Gate: the driver reproduces the three committed row-24 values to `6e-12` (−1.249716951 LQC, −1.249620239
poly, −1.249210749 Quintin).

Identities, on the windows where the decomposition is well-conditioned:

| check | LQC, `k eta_B = 1e-3`, `T = 15` | non-dust `q = 3`, `k eta_B = 1e-2`, `T = 8` |
|---|---|---|
| S1: odd integrals / 6W | `5e-5`, `9e-8`, `9e-8`, `5e-5` | `3e-4` … `6e-4` |
| S2: `R(o;o,e) - R(o;e,o)`, relative | `4e-13` | `5e-4` |
| S3: `Rt(e;o,o)/6W` | 1.000296 | 1.0408 |
| S3: `Rt(e;e,e)/6W` | `5.3e-4` | `4.4e-2` |
| S3 difference `[Rt(e;o,o) - Rt(e;e,e)]/6W` | 0.99977 | 0.9968 |

The decomposition is only a diagnostic and is fragile: the window contains the boundary term (`2.8e3 W` to
`1.3e7 W`), removed analytically, so a time-reversal residual `r` in the numerically propagated linear modes
leaks into the odd integrals as `r * boundary/6W`. This accounts quantitatively for the apparent S1 values
on the other rows (poly, `T = 15`: `4.0e-4 * 13932/6 = 0.93`, printed 0.93). The script flags those rows
`ILL-CONDITIONED`; they are evidence neither way. `f_total` does not use the decomposition.

Away from `k_S -> 0`, `Rt(e;e,e)` and `Rt(e;o,o)` each grow like `k^2 T^5` (LQC: `5e-4`, `1.2e-2`, `0.32` at
`T = 15, 30, 60`) while their difference stays at `6W` to within the conditioning. This is what the gradient
term of S3 gives, since `e^2 - o^2 -> 0` outside the bounce; the gradient term was not isolated separately.

The limit (principal value):

| background | `k eta_B` | `T/eta_B` | `k_L/k_S` | `f_NL^after + 5/4` |
|---|---|---|---|---|
| LQC | 1e-3 | 15 | 0.04 / 0.02 / 0.01 / 0.005 | `1.0e-3 / 2.8e-4 / 9.5e-5 / 4.8e-5` |
| LQC | 1e-4 | 15 | 0.005 | `3.0e-8` |
| LQC | 1e-4 | 15 | 0.0025 | `-1.2e-5` |
| poly | 1e-3 | 15 | 0.04 / 0.02 / 0.01 / 0.005 | `1.4e-3 / 3.8e-4 / 1.3e-4 / 6.7e-5` |
| poly | 1e-4 | 15 | 0.0025 | `1.3e-5` |
| Quintin | 1e-3 | 15 | 0.04 / 0.02 / 0.01 / 0.005 | `3.2e-3 / 7.9e-4 / 2.0e-4 / 4.9e-5` |
| Quintin | 1e-4 | 15 | 0.005 | `-1.4e-6` |

The residual falls as the square of the squeezing ratio and with `k`, to a floor of order `1e-5` where its
sign is not stable. The numerics therefore support −5/4 to about `1e-5`; exactness rests on Secs. 2–4.

At finite `T` the window term alone is not −5/4 (LQC, `T = 15`: −1.3020) because `G(-T)` is not yet zero;
the pre-window terms (+0.0523) restore it. The argument is exact only in the limit `T/eta_B -> infinity`
taken after `k T -> 0`; the finite-`T` compensation is observed, not derived.

Continuation (`k eta_B = 1e-3`, `T = 15`):

| | `nu = -1 … 2` (time-symmetric) | `nu_a = ±0.5, 1` (time-asymmetric) |
|---|---|---|
| LQC | −1.24962 … −1.24980 | −1.24967 … −1.24982 |
| poly | −1.24921 … −1.24979 | −1.0592, −1.4400, −1.6305 |

On poly the shift under `nu_a` is the T-odd part of (3) (S1 fails): the script's T-odd term is −0.183,
+0.180, −0.364 against total shifts −0.190, +0.190, −0.381. On LQC `nu_a` does not move the value; the
reason was not derived here.

## 6. Angle dependence (numerical; not derived)

For squeezed triangles with `mu = (k_3 - k_2)/k_1` (the cosine of the angle between long and short
wavevectors), at `k eta_B = 1e-3`, `T = 15`, `k_L/k_S = 0.01`:

| background | fitted coefficient of `mu^2` | `(5/4) I` |
|---|---|---|
| LQC, PV | 3.75006 | `I = 3`: 3.75 |
| poly, PV | 5.00016 | `I = 4`: 5.00 |

with `I = int dt/a^3 / FP int dt/(a^3 eps)` over the whole history (P-SU's `I`; evaluated from the background
alone, 3.000000 and 4.000000; analytically `I_poly = 4`). So

```
f_NL^after(mu) = -5/4 + (5/4) I mu^2.
```

Unlike the `mu = 0` value this depends on the background and on the continuation: at `nu = 1` the
coefficient is 2.8446 (LQC) and 3.2232 (poly), scaling as `1/zeta_f(nu)` to `1e-3`. The form is what a
translation of the short mode by the long mode's shift would give; that is a heuristic, and S2 does not hold
for `mu != 0`, so this section is a numerical finding with a proposed closed form, not a derivation.
Angle-averaged (`mu^2 -> 1/3`) it gives `-5/4 + (5/12) I`: 0 on LQC and +5/12 on poly at the principal value.

## 7. Falsifier: a non-dust time-symmetric bounce

`a = (1 + eta^2)^{3/2}`: `eps -> 4/3`, `zeta ~ eta^-5` in contraction, contracting-phase amplitude −2.10 at
the match (P-SU closed form at `eps = 4/3`: −2.407). A coincidence tied to dust would give something else
(`-5 eps/6 = -1.111`, `-5(1 - eps/3)^2 = -1.543`, `(4/7) f_before = -1.20`). Computed:

| `k eta_B` | `T` | `k_L/k_S` | `f_NL^after` |
|---|---|---|---|
| 1e-2 | 8 | 0.05 | −1.24622 |
| 3e-3 | 8 | 0.05 | −1.24709 |
| 3e-3 | 15 | 0.05 | −1.24689 |
| 3e-3 | 15 | 0.10 | −1.23849 |
| 3e-3 | 30 | 0.05 | −1.24776 |
| 1e-3 | 15 | 0.05 | −1.24714 |

The residual is `3e-3` at squeezing 0.05 and `1.2e-2` at 0.10, the same quadratic trend as on dust. The
prediction holds; the three alternatives are excluded.

## 8. Scope

Established: −5/4 for the isosceles squeezed configuration on any time-symmetric background with a
time-symmetric crossing prescription, for the raw-ADM cubic action of general relativity with a single
scalar, analytically in the stated limit and numerically to about `1e-5` on four backgrounds.

Consequences for A3M: (i) the common value is exact and is fixed by symmetry, not by the dust asymptotics;
(ii) the split into "linear transfer times −35/16" plus "cubic term" is not physical, only the sum is;
(iii) the value is a statement about the `mu = 0` configuration, and the angular term carries the
background dependence; (iv) a time-asymmetric crossing or background removes the result (poly `nu_a`,
one-sided smoothed Quintin).

Not established: the `mu^2` coefficient analytically; why LQC is insensitive to `nu_a`; the finite-`T`
compensation between window and pre-window terms; the effective LQC cubic action (general relativity's is
used on the LQC `a(t)`, as in row 24); other cubic completions; non-squeezed shapes.

## Reproduce

`/usr/bin/python3 row28_check.py` from this directory (numpy 1.26, scipy 1.13, sympy 1.14; CPU; about 1–2
min; $0). It imports the committed `row24_engine.py` and `lane9b2_s2_rawadm.py` unmodified.
