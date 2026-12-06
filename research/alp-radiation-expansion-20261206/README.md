# Radiation sensitivity of the coupled ALP rotation scan

**58 of 59 previous matches survived the addition of photon and effective
massless-neutrino radiation.** The 100,000-draw paired scan held the initial
conditions, coupling draws, and rotation band fixed. All 59 previous matches
still fell inside the signed $[0.220^\circ,0.334^\circ]$ band. One crossed the
1% cap on the homogeneous axion-like particle (ALP) energy fraction between
$z=3000$ and today. The band comes from the reported joint ACT DR6 and
Planck DR4 summary. [Eskilt et al.](https://doi.org/10.1103/hcsm-39qw)

| Check | Dust, vacuum and ALP | With radiation |
| --- | ---: | ---: |
| Below 1% throughout the modeled history | 32,552 | 32,548 |
| Below 1% throughout and inside the rotation band | 59 | 58 |
| Same two tests at fixed coupling coefficient $C_{a\gamma}=8$ | 0 | 0 |

The matched fraction was about **0.18%** of histories below the cap under
either expansion. The radiation-inclusive frequency is 0.178%, with a
95% Wilson interval of 0.138% to 0.230% for finite sampling of this prior.
The largest absolute rotation shift among the original
59 matches was **0.0000721°**. Draw 68417 (zero-based) still gave
$\beta=0.249337^\circ$, while its computed lower bound on peak
fraction rose to 1.00557%. Its previous upper bound was 0.999995%.
A targeted rerun that adjusted vacuum density to match today's Hubble rate
on the same 59 draws retained the same 58, with a maximum absolute rotation
shift of **0.000304°**. That rerun measures retention of those candidates.

![Paired rotation shifts for the 59 earlier matches, with the single energy-cut failure circled](radiation-shifts.png)

## Expansion and verification

The calculation adds $\Omega_r a^{-4}$ to $(H/H_{\rm ref})^2$ in the
[previous coupled model](../alp-coupled-expansion-20261206/README.md).
The photon temperature is $2.72548\,{\rm K}$. The massless-neutrino
convention $N_{\rm eff}=3.046$ yields $\Omega_r=9.22028\times10^{-5}$
at the same $H_{\rm ref}=67.36\,{\rm km\,s^{-1}\,Mpc^{-1}}$. The scan
reduces the vacuum term by $\Omega_r$ to preserve the ALP-free present
Hubble rate and holds the physical dust density fixed. Radiation is about
32% of the dust density at the adopted recombination redshift of 1089.8.
The rough roll indicator $3H=m$ lies at $z\leq50.2$ for the 59 previous
matches when evaluated on the ALP-free background. [Fixsen](https://doi.org/10.1088/0004-637X/707/2/916)

The ALP and total energy densities decrease over the modeled interval.
At exact endpoints, the ratio of the left ALP density to the right total
density therefore bounds the intervening fraction from above. The solver
refined six borderline trajectories at tighter tolerances. An independent
cosmic-time solver agreed on all 96 checked full-scan classifications,
including 32 near the cut, and all 59 classifications in the matched-$H_0$
rerun. The zero-radiation trajectory replay also agreed on 64 sampled draws.

This is a homogeneous background sensitivity check with a specified prior
and a summary-band comparison. The massive-neutrino transition, perturbations,
and an observational likelihood fit remain separate checks. Pro Codex ran
the scan locally on CPU. Codex/Astra independently reviewed the radiation
normalization, monotonic bound, and scope of the matched-$H_0$ comparison.
A targeted Pro Claude Code review (Sonnet 5.5, first-party OAuth) agreed
with the limited interpretation and suggested reporting sampling uncertainty.

## Replay

The [result](result.json) records the full counts and SHA-256 hashes.
The [trajectory archive](radiation.npz) contains every radiation-inclusive
draw and the matched-$H_0$ subset. The [paired CSV](paired-rotations.csv)
contains the figure data and the [verification record](verification.json)
reports the independent integration.

Use Python 3.12.12, NumPy 2.5.5 and SciPy 1.18.1. Generate the fixed inputs
with the [full-history replay](../alp-history-accommodation-20261206/README.md)
and the radiation-free coupled inputs with the linked coupled replay. In this directory,
point the first two arguments at those outputs.

    shasum -a 256 -c preflight.sha256
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 run.py fixed.npz coupled.npz radiation.replay.npz --workers 6
    python3 summarize.py fixed.npz coupled.npz radiation.replay.npz result.replay.json
    python3 verify.py fixed.npz coupled.npz radiation.replay.npz
    python3 plot.py

The figure requires Matplotlib. No RunPod compute was used.
