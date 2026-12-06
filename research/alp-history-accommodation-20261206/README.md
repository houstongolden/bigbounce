# Does the ALP stay subdominant throughout its history?

Paper I(b) keeps the expansion history fixed and selects runs whose ALP
energy fraction is below 1% today. We replay the same 100,000 seed-1234 prior
draws and ask which also stay below 1% from the solver's starting redshift
of 3000 to today. We count signed rotation-band hits using both the
historical WMAP–Planck band used by I(b) and the later joint ACT–Planck band.
The two bands are separate diagnostics built from analyses with shared
Planck data. [WMAP–Planck](https://arxiv.org/abs/2205.13962) ·
[Joint ACT–Planck](https://arxiv.org/abs/2608.06480)

| Spectator cut | Retained draws | Fixed coupling, historical / joint | Broad coupling, historical / joint |
| --- | ---: | ---: | ---: |
| Below 1% today | 34,947 | 0 / 0 | 863 / 730 |
| Below 1% throughout | 32,506 | 0 / 0 | 15 / 58 |

![Broad-coupling prior band hits under present-day and full-history spectator cuts](alp-history.png)

The full-history cut removes 2,441 of the 34,947 draws selected today
(6.98%). It removes **672 of the 730 joint-band hits (92.05%)** in the
broad-coupling arm. The corresponding conditional prior frequency falls
from **2.089%** to **0.178%**. For these same trajectories, integrating
the independent uniform coupling analytically gives **2.002%** and
**0.121%**. The depletion survives removal of coupling Monte Carlo noise.
Under the full-history cut the lower-centered joint band has more hits
than the historical band (58 vs. 15). The change in the measurement band
and the change in the spectator cut answer different questions.

The fixed-coupling arm has zero hits in 32,506 full-history draws under
either band. The upper endpoint of a two-sided 95% Wilson interval is
0.0118%. This is finite-sample information under the stated prior. Zero
hits at the 1% cut do not establish mathematical exclusion.

## How the full history was checked

For the committed homogeneous ALP equation on the prescribed expanding
background, the scalar energy decreases because
$d\rho_a/d\ln a=-3f_a^2\dot\theta^2$. The fiducial $H^2$ also
decreases. On each integration interval, the left-endpoint energy
divided by the right-endpoint fiducial critical density bounds the
fraction from above. Sampled fractions bound the maximum from below.
These statements hold for exact states. The calculation uses numerical
ODE endpoints and interpolation, so classification also requires
numerical convergence checks.

The calculation refines intervals whose bounds straddle 1% and
reintegrates unresolved draws at tighter tolerance with a smaller maximum
step. All 12 initially unresolved draws were classified on refinement.
An independent integration using $H_0t$ instead of $\ln a$ agreed on
all 96 checked classifications and recovered the rotation differences to
within $3.6\times10^{-8}$ rad. The historical generator counts
were reproduced exactly. The test covers the modeled interval on the
same matter-plus-$\Lambda$ background, including the original
$f_a=M_{\rm Pl}$ assumption. Self-consistent background evolution
and perturbations remain separate requirements. The fractions are
conditional prior frequencies, with no likelihood refit or model odds.

There is also an analytic kinematic check. With $f_a=M_{\rm Pl}$ and
nonnegative potential, a uniform fraction bound $\epsilon$ implies
$|d\theta/d\ln a|\le\sqrt{6\epsilon}$. Thus with fixed $C_{a\gamma}=8$,
a 0.1% bound from recombination to today limits the rotation to
**0.1442°**, below the joint band's 0.220° lower edge. Reaching that edge
requires a peak fraction of at least **0.233%** under these assumptions.
The 0.1% result is an analytic exclusion for that tighter cut. The
1% result above is numerical and prior dependent.

## Replay

From this directory, use Python 3.12, NumPy 2.5.5 and SciPy 1.18.1 in the
BigBounce repository containing the pinned generator and equation. Set
the BLAS thread count to one when using multiple workers.

    shasum -a 256 -c preflight.sha256
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 run.py trajectories.npz --workers 6
    python3 summarize.py trajectories.npz result.replay.json
    python3 verify.py trajectories.npz result.replay.json

Each run reuses the same trajectory for both bands and coupling arms.
The band centres and symmetric widths are $0.342^\circ,0.094^\circ$
and $0.277^\circ,0.057^\circ$. The historical width is the one used by
I(b), including its symmetrization. Regenerate the figure with plot.py
from result.json using Matplotlib. All computation was local on the
MacBook Pro using Codex. Codex/Astra independently checked the analytic
envelope and the kinetic bound. No RunPod time was used.
