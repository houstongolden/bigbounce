# Do the ALP matches survive coupled expansion?

All **58** draws that matched the joint ACT–Planck rotation band and stayed
below a 1% axion-like particle (ALP) fraction in the fixed-background
calculation also passed when the ALP contributed to the homogeneous
Friedmann expansion. One additional draw passed. This reuses the 100,000
paired prior draws, the signed 0.220°–0.334° band, and the redshift-3000
to present history cut. [Fixed-background calculation](../alp-history-accommodation-20261206) ·
[Joint ACT–Planck analysis](https://arxiv.org/abs/2608.06480)

| Quantity in the sampled broad-coupling arm | Fixed background | Coupled |
| --- | ---: | ---: |
| Draws below 1% today | 34,947 | 34,948 |
| Joint-band matches among those draws | 730 | 721 |
| Draws below 1% throughout | 32,506 | 32,552 |
| Joint-band matches among those draws | 58 | 59 |

Integrating the broad coupling instead of sampling it gives conditional
joint-band frequencies of **0.121%** (fixed) and **0.122%** (coupled).
The full-history screen still strongly depletes the sampled matches.
Across the original 58 matches, the maximum change in rotation was
**0.00110°** with the physical dust and vacuum densities held fixed.
Matching the reference present Hubble rate by adjusting vacuum density
retained all 58, with maximum change **0.000754°**. The latter test uses
only the 58 original matches and measures their retention.

![Paired signed rotation shifts for the 58 original joint-band matches](coupled-shifts.png)

## Expansion and numerical check

Let $x=\ln a$, $u=\dot{\theta}/H_{\rm ref}$, $q=m/H_{\rm ref}$, and
$R_a=\rho_a/(3M_{\rm Pl}^2 H_{\rm ref}^2)$. For $f_a=M_{\rm Pl}$, the
homogeneous Friedmann and Klein–Gordon equations give

    R_a = u²/6 + q²(1 − cos θ)/3
    (H/H_ref)² = 0.315 exp(−3x) + R_Λ + R_a
    dθ/dx = u/(H/H_ref)
    du/dx = −3u − q² sin(θ)/(H/H_ref)

The primary scan fixes $R_\Lambda=0.685$. With physical densities fixed,
a passing history with $\rho_a/\rho_{\rm crit}<0.01$ also implies
$H/H_{\rm fixed}<1/\sqrt{0.99}$, about a 0.504% increase at most over the
corresponding fixed expansion. The measured present Hubble-rate increase
among the 58 was **0.069% to 0.220%**. The targeted alternative keeps the
physical dust density and solves for $R_\Lambda$ so that $H(1)=H_{\rm ref}$.

Since the scalar density and total density both decrease, their left and
right endpoint values give an upper bound for the instantaneous fraction
on each time interval. The numerical implementation uses re-integration
around borderline cases. An independent cosmic-time integration agreed
on all 96 checked classifications for the full scan and all 58 under the
targeted present-rate constraint. The maximum reference-versus-scan
rotation-field excursion difference was $4.91\times10^{-7}$ radians.
Astra independently checked the equations and interval bound.

This comparison uses homogeneous matter, vacuum and an ALP, matching the
components in the archived baseline. The Monte Carlo rate depends on those
assumptions and the specified prior. Radiation, perturbations and a joint
likelihood for the expansion and rotation data remain outside the run.
The matched-rate check gives conditional retention of the original 58,
rather than a population acceptance rate for a different cosmology.

## Replay

Use Python 3.12 with NumPy 2.5.5 and SciPy 1.18.1. First generate the
fixed-background trajectory archive using the linked calculation and
its default seed and draw count. Use that trajectory archive as the first
argument to run.py, with the coupled trajectory archive as the second.

    shasum -a 256 -c preflight.sha256
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 run.py fixed.npz coupled.npz --workers 6
    python3 summarize.py fixed.npz coupled.npz result.replay.json
    python3 verify.py fixed.npz coupled.npz
    python3 plot.py fixed.npz coupled.npz

The drawn values and comparison are deterministic with the pinned solver
and software versions. The paired-survivors CSV contains the plotted
values for the targeted subset. Pro Codex ran the calculations locally,
with Codex/Astra as the independent derivation reviewer. No RunPod job
was needed.
