# Incoming phase controls the standing-wave antinode correction

The near-zero outgoing sum found for the zero-incoming-velocity standing wave does not hold at every phase. On the same one-percent-shear cubic Case 1 background, changing only the incoming temporal phase at fixed quadratic tensor energy makes the two amplitude corrections reinforce each other. At $K_\mathrm{in}/|H_\mathrm{in}|=0.50$ the largest outgoing antinode correction is $2.5026\times10^{-10}$ per cubed reference amplitude, at $\theta/\pi=0.36801$. [Parent tensor-feedback calculation](TENSOR-FEEDBACK.md)

![Outgoing fundamental and third-harmonic amplitudes versus incoming temporal phase](tensor-phase-scan.png)

Circles in the middle panel are direct integrations at phases excluded from the cubic interpolation. The outgoing antinode coefficient is $a_1+a_3$ because both spatial cosines equal one at $kz=0$.

## Fixed-energy input and cubic response

Use $x=\cos\theta$, $y=\sin\theta$ for the incoming temporal quadratures of a real standing tensor mode. Set $A_\mathrm{in}=x$, $v_\mathrm{in}=\sqrt{F_\mathrm{in}}K_\mathrm{in}y$, and specify $v_\mathrm{in}$ through the incoming linear canonical momentum. The quadratic energy density on the incoming clock slice is $F_\mathrm{in}K_\mathrm{in}^2/2$ for all phases. The shape of the spatial standing wave is fixed. Scale both quadratures by $\varepsilon$ for a small physical tensor input. All incoming order-$\varepsilon^2$ homogeneous and second-harmonic metric coordinates and canonical momenta are zero. Incoming cubic coordinates and canonical momenta are also zero in the main scan. The lapse and shift follow their constraints. [Case 1 ADM action](https://arxiv.org/html/2002.08269v2#S3.SS1)

The linear tensor trajectory depends linearly on $(x,y)$. Its forced metric response is quadratic, and the retarded tensor correction is cubic. Each outgoing amplitude or momentum coefficient therefore takes the form $c_0x^3+c_1x^2y+c_2xy^2+c_3y^3$. Four direct solves at $0,\pi/4,-\pi/4,\pi/2$ give the coefficients. Three held-out phases and a separate half-amplitude solve check the polynomial and the cubic scaling. Maximizing the magnitude on the unit circle uses the real roots of $(1+t^2)P'(t)-3tP(t)$, with $t=y/x$ and $P(t)=c_0+c_1t+c_2t^2+c_3t^3$. Include the pure-velocity endpoints.

## Results

| Incoming tensor $K/|H|$ | Largest outgoing antinode correction | Maximizing $\theta/\pi$ |
| ---: | ---: | ---: |
| 0.05 | $1.4832\times10^{-12}$ | 0.31140 |
| 0.10 | $6.3239\times10^{-12}$ | 0.31857 |
| 0.25 | $4.7483\times10^{-11}$ | 0.33890 |
| 0.50 | $2.5026\times10^{-10}$ | 0.36801 |

At $K_\mathrm{in}/|H_\mathrm{in}|=0.50$, the pure-velocity input gives outgoing $a_1=1.2560\times10^{-10}$ and $a_3=4.1867\times10^{-11}$. Their sum is $+1.6747\times10^{-10}$. The pure-displacement input gives $-1.0382\times10^{-10}$ and $+1.0382\times10^{-10}$, recovering the near-cancellation. Comparison with a different order-$\varepsilon^3$ boundary condition must account for the auxiliary fields. Zero incoming cubic canonical momentum can coexist with a nonzero incoming cubic coordinate velocity. The individual harmonics reach much larger coefficients at mixed phases. The maximum absolute fundamental coefficient at this wavenumber is $2.5840\times10^{-7}$. The ratio of the antinode and fundamental envelopes is $9.69\times10^{-4}$. This ratio compares maxima attained at different phases.

An alternative integration at this wavenumber sets the incoming cubic coordinate velocities to zero by adjusting their initial canonical momenta. In the pure-velocity case the outgoing antinode coefficient then becomes $-1.0874\times10^{-8}$, compared with $+1.6747\times10^{-10}$ for zero incoming cubic canonical momentum. The difference is a boundary-condition dependence of the finite-time response. [Numerical records](tensor-phase-scan.json)

DOP853 and Radau independently integrate the pure-velocity input. The held-out interpolation error stays below $6.3\times10^{-20}$ across the reported observables. Direct spatial projection of the exact fixed-metric tensor equation checks the source terms before, at, and after the constraint crossing. The scan fixes a quadratic-energy normalization at an internal slice. It supplies a family of finite-time responses in the specified gauge. A physical vacuum, scattering state, and cutoff still require independent preparation and amplitude checks. [Initial-state and cutoff audit](CUTOFF-AND-MATCHING.md) · [Anisotropic unitarity comparison](https://arxiv.org/abs/2505.07794)

## Reproduce

Python 3.12.12, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2. The integration used the Pro CPU. An independent Codex/Astra pass checked the polynomial reconstruction and the distinction between cubic coordinate velocity and canonical momentum.

    OPENBLAS_NUM_THREADS=1 python -B tensor_phase_scan.py > tensor-phase-replay.json
    cmp tensor-phase-scan.json tensor-phase-replay.json
    python -B plot_tensor_phase_scan.py
