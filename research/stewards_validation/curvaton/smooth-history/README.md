# Resolving both equation-of-state jumps in the high-density curvaton benchmark

A smooth quasi-dust → ekpyrotic → quasi-dust history can retain the preceding [sharp calculation's](../smoothing/README.md) absolute scalar normalization. At a transition half-width of 0.2 in the signed density coordinate below, matching the same physical pivot and decay gives **ρ_c = 0.3321 m_Pl⁴**, compared with **0.2996 m_Pl⁴** for instantaneous transitions. The initial shear fraction still has to be below **4.19 × 10⁻¹⁴⁵** for a 1% ceiling throughout contraction. These are conditional test-field results on a prescribed homogeneous metric.

## Metric and transition profile

Write y = asinh(x), ρ = ρ_c sech² y and H = √[ρ_c/(3M²)] tanh(y) sech(y). The contracting branch has y<0. Set a_B=1 at y=0. The effective Friedmann law and continuity give, even at the bounce by continuity,

    d ln a/dy = p(y) tanh y,       dt/dy = t_d [p(y)/p_d] cosh y,
    p(y) = 2/[3(1+w(y))],         t_d = √3 M p_d / √ρ_c .

M is the reduced Planck mass throughout; m_Pl = √(8π)M in quoted densities. Define S(z)=0 for z≤0, S(z)=1 for z≥1 and S(z)=1/[1+exp(1/z−1/(1−z))] otherwise. With f=10⁻¹², y_s=−asinh√(1/f−1), w_d=−0.0028995564 and w_e=3, prescribe

    w(y) = w_d+(w_e−w_d) S((y−y_s+h)/(2h)) [1−S((y+h)/(2h))] .

Both changes have compact C∞ edges and are centered at y_s and zero. The quoted f locates the **middle** of the incoming transition. For h=0.2 the full proper durations of the two transitions are 226,479 t_d and 0.2137 t_d respectively. The expanding branch initially retains some of the stiff fluid. This profile specifies w along one background trajectory; an underlying matter action and a perturbation sound speed do not follow from it. [Effective homogeneous Friedmann equations](https://arxiv.org/pdf/1211.6269#page=2)

## Absolute normalization and thermal pivot

Outside the compact transitions, extract A₋ and A₊ from a=A₋cosh(y)^p_d on the **incoming** tail and a=A₊cosh(y)^p_d on the **expanding** tail. Although a_B=1 in the calculation, the late-time thermal calibration fixes its physical normalization anew for each density. At fixed y_R=asinh(1000), the [thermal model](../quasi-dust/thermal-pivot.md) gives the same bath density and physical a_R as uninterrupted quasi-dust at that trial density. The new physical a_B is the uninterrupted value divided by A₊. Consequently κ=k_*t_d/a_B gains a factor A₊ and the dimensionless radiation momentum integral to H≈m gains a factor A₊⁻³. Setting both outgoing factors to unity would silently change the thermal history. For h=0.2, A₊=0.9986302.

For the normalized incoming vacuum use ν=p_d/(1−p_d)−1/2 and the constants C,J defined in the [sharp derivation](../smoothing/README.md). Conservation of Π=a³δσ̇ at zero gradient yields

    sqrt(P_sigma,osc)/M = (C/(Mt_d)) (κ/A₋)^(3/2−ν) A₋³ (I_pre+I_rad)/J ,
    I_pre = ∫ from −∞ to y_R of [p(y)/p_d] cosh(y) a(y)⁻³ dy .

The early growing-mode momentum supplies A₋³. We numerically solve N_s² P_sigma,osc/M² = 2.0989 × 10⁻⁹ at the physical pivot k_*=0.05/Mpc with N_s=20.42481, fixed σ̄=0.02 M, oscillator mass 10⁴ GeV and the earlier continuous-decay entropy release. We vary only the prescribed widths and solve the same one density constraint. No fitted entropy gain is introduced.

| Half-width h | ρ_c / m_Pl⁴ | κ at the physical pivot | Largest initial shear fraction |
|---:|---:|---:|---:|
| 0.5 | 0.389766 | 2.120 × 10⁻²⁷ | 5.10 × 10⁻¹⁴⁵ |
| 0.2 | 0.332073 | 2.222 × 10⁻²⁷ | 4.19 × 10⁻¹⁴⁵ |
| 0.05 | 0.307311 | 2.268 × 10⁻²⁷ | 3.72 × 10⁻¹⁴⁵ |
| 0.01 | 0.301121 | 2.280 × 10⁻²⁷ | 3.60 × 10⁻¹⁴⁵ |
| 0.001 | 0.299751 | 2.283 × 10⁻²⁷ | 3.57 × 10⁻¹⁴⁵ |
| Sharp control | 0.299599 | 2.283 × 10⁻²⁷ | 3.57 × 10⁻¹⁴⁵ |

For conserved unsourced shear the shear-to-fluid ratio is proportional to cosh²(y)/a⁶. Its extrema include **both** w=1 crossings and the bounce. At h=0.2 the main peak occurs at y=−14.5422; the smaller post-bounce peak reaches 1.02 × 10⁻⁶ of it. Set the largest ratio to 1% and propagate back to k/(a|H|)=100 in quasi-dust to obtain the initial ceiling. This treatment assumes test shear and cannot establish recovery from any earlier nonlinear epoch.

## Numerical checks and boundaries

Across the five widths a second evaluation by nested quadrature reproduces the background-plus-integral ODE to within 9.5 × 10⁻¹¹ relative. A tenfold tighter ODE tolerance changes the h=0.2 density by 2.1 × 10⁻¹¹ relatively. For an independent finite mode at κ=3 × 10⁻⁸, propagating the normalized Hankel field and its momentum across both ramps gives thermalization-time amplitudes within 3.8 × 10⁻⁵ of the long-wave prediction. The physical pivot's k/(a|H|) is below 3.5 × 10⁻²² at the main shear peak. The narrowest case recovers the sharp matched density to 0.051%. Run `PYTHONDONTWRITEBYTECODE=1 python solve.py` with NumPy/SciPy to reproduce the [numerical receipt](results.json).

The two smooth changes remove those jumps in the metric pump term for every positive width. We did not calculate particle production, renormalized stress, a gravitational cutoff or nonlinear backreaction. The later thermalization and mass onset still use separate idealized matching prescriptions. In particular, the increase toward 0.39 m_Pl⁴ as the ramps broaden does not demonstrate perturbative control at Planckian density. Different transition functions, matter perturbation actions and reheating histories can change the result.
