# P-SU gates S13 and S15 (2026-12-03)

Script: `gates_s13_s15_linear.py` (sympy + scipy, local CPU, ~9 s; reuses the
nonlinear delta-N machinery of `../psu_independent_check/s1_linear_map.py`).
Run: `python3 gates_s13_s15_linear.py` (needs numpy, scipy, sympy). Output: `results/run.txt`, `results/gates_s13_s15_linear.json`.

## Convention
Sigma_i is a flat, super-Hubble slice. zeta_L(t_i) is free. With that convention
Eq. (2), delta N_c = zeta_f (1 - I/3), I = zeta_f^-1 int_{t_i} eps zeta_dot dt, holds for
any initial data. It does not need zeta_L(t_i) = 0. Only the second-order f_map derivation
(Sec. II, "assuming zeta_L(t_i)=0") uses a pure growing mode.

## S13: CLOSED (derivation plus numerical check)
- Ekpyrosis row: a constant mode has zeta_dot = 0, so I = 0 exactly, from a flat slice with zeta_i != 0. The row is consistent. Measured delta N_c/zeta_f = 1 - 3e-5 (g = 0 rows).
- lambda_USR: with zeta = zeta_s[(1-b) + b x^3], x = a/a_s, eps = eps_s x^-6,
  I = sqrt(eps_s eps_f) b(1 - x^-3)/(b + (1-b)x^-3) = sqrt(eps_s eps_f) - eps_f/b + O(eps_f x^-3) (exact sympy).
  The printed lambda_USR = 1 + eps_f/3 - sqrt(eps_s eps_f)/3 is exactly b = 1: a pure a^3 mode starting at zeta_s, i.e. zeta_dot_s = 3 H zeta_s. The leading sqrt(eps_s eps_f)/3 does not depend on b. The eps_f/3 term does, as eps_f/(3b).
  Nonlinear delta-N check at eps_s = 1e-4 and 1e-3, b = 0.25/0.5/1: the measured I matches the closed form to 1e-4 relative. The residual comes from eps following a^-6 only approximately. The identity holds to 8e-9.
- Paper edit needed: state the convention once (flat Sigma_i, zeta_i free). Replace "slow-roll-frozen zeta_{L,i}" with "zeta_L = zeta_s (a/a_s)^3 for a >= a_s (b = 1)", and note the eps_f/(3b) dependence.

## S15: linear part CLOSED; second-order kernel rests on S10 and is not independently re-checked
- Constant eps, zeta = C + G, g = G_f/zeta_f, G_i/G_f -> 0: I = eps g, so lambda_g = 1 - eps g/3. This is derived and holds (sympy).
  Nonlinear delta-N at eps = 1.2, 1.5, 2.0 and g = 0, 0.25, 0.5, 1 matches 1 - eps g/3 to <= 7e-5. The referee's alternative g(1 - eps/3) is off by up to 1.0 (it assumes a comoving Sigma_i).
- g = 0 is well defined: lambda_0 = 1 and delta N_c = zeta_f = C. There is no 0/0. f_map(0) = (g lambda_1/lambda_g) f_map(1) -> 0 smoothly.
- Not re-checked here: K_c -> -2 eps/3 (so M(0) = 0). It comes from the S10 constraint solve (`research/theory_audit/psu_gates_S9_S10_2026_09_05.*`). An independent check needs the s4 second-order map run with a constant long mode, (m_L, m_S) = (0, 3/eps - 1). That is local CPU work, not done in this lane.
