# A unique expansion response zero in an axial bounce

[Paper writer handoff and five endpoint comparisons](MANUSCRIPT.md) · [Prior art and limits](PRIOR-ART.md)

Candidate supplement to [the axial methods draft](../../../papers/axial-constraint-transfer/main.tex). The manuscript and its archived numerical results are unchanged.

Choose either uniform scalar field or local uniform kinetic scalar X to define the two endpoint surfaces. Consider two linear perturbations with the same incoming perturbation of the local expansion, but different incoming curvature. **At one wavenumber in the tested band they must have the same outgoing expansion.** At every other wavenumber in that band, changing the incoming curvature at fixed expansion changes the outgoing expansion. Changing which physical surfaces define the endpoints moves that wavenumber in both examples.

**[Moving the exit](COMMON.md)** reveals one simultaneous zero of both clock brackets per correction in a restricted strip. The coincidences occur at distinct exits for the two corrections. The two input expansion functionals remain independent but poorly conditioned. The linked study has its own replay commands.

**[Which clocks preserve the coincidence?](CLOCKS.md)** A simple monotonic third clock breaks it. The endpoint gradients specify exactly when a mixed clock retains it. Allowing a clock to be chosen after solving even lets one tune the gain. This limits the physical interpretation.

**[Freely falling observers](PROPER.md)** synchronized at entry give a nonzero response throughout both coincidence rectangles. The [full-band test](PROPER-BAND.md) shows where the zero moves. It stays unique and moves to lower wavenumbers throughout the tested exit window.

![Proper-time response zeros decrease as the exit moves later in both examples](proper-band.png)

## Result to reproduce

Take the positive-shear reconstruction, background times at the two roots of g=1, and the orthonormal real axial Fourier mode of the stated ADM action. Use the entry physical wavenumber in units of the absolute entry mean Hubble rate, r = k/(a∥ᵢ |Hᵢ|). The interval computation covers 0 < r ≤ 1. Calibrate 3sᵢ²/ρᵢ to 0.01 on the branch with bounce shear in 1.7725099365127051 × 10⁻⁶ ± 3 × 10⁻²². The point seeds give opposite signs about the target. The proof covers the entire seed interval. The archived paper's nominal shear seed is a distinct numerical preparation.

| Endpoint surfaces | Correction f(X) | Unique zero in r | Two-column estimate |
| --- | --- | --- | --- |
| Fixed φ | 300 X² + 600000 X³ | (0.45599845, 0.45599847) | 0.4559984563 |
| Fixed φ | 2000000 X³ | (0.38233439, 0.38233441) | 0.3823343995 |
| Fixed X locally | 300 X² + 600000 X³ | (0.43315585, 0.43315588) | 0.4331558648 |
| Fixed X locally | 2000000 X³ | (0.36693068, 0.36693071) | 0.3669306910 |

The second choice moves the unique zero down by about 5.01% for the mixed correction and 4.03% for cubic only. The pairs of enclosures are disjoint. A momentum relabeling with both endpoint maps transformed gives the same physical result within each choice. In contrast, the new slices change the time and the normal used to define expansion. Only the two endpoint patches need regular X surfaces. No global X clock is assumed.

At the respective zero, the exit perturbation of the expansion trace equals a positive multiple of the entry perturbation for **every** incoming pair. For any finite, positive incoming expansion variance, the exit-to-entry variance ratio is the square of that multiplier.

| Surface | Expansion multiplier | Variance ratio |
| --- | --- | --- |
| Fixed φ | (0.9995730, 0.9995731) | (0.9991461, 0.9991463) |
| Fixed X locally | (0.9995387, 0.9995389) | (0.9990777, 0.9990779) |

These intervals cover both corrections at their respective zeros. No equality of multipliers is claimed.

![Three example variance ratios intersect at one point per correction near 0.456 and 0.382. They separate toward larger wavenumbers.](variance.png)

[Vector figure](variance.pdf) · [82 plotted points](curves.csv) · [Derivation](DERIVATION.md) · [Interval receipt](certificate.txt) · [Direct transfer checks](controls.jsonl)

The plot shows the field slices only. It uses classical input covariances in curvature ζ and scaled expansion χ at entry. Their standard deviations are in the ratio 1 to 10⁻⁴, with correlations −0.8, 0 and 0.8. A common amplitude cancels. Lines join samples of the manuscript solver. The proof works with the linear transfer directly, independently of those three examples. The CSV response is the normalized bracket C₁ from the derivation. The vertical axis is a ratio of variances, with no observational data.

## Robustness

[Opposite shear and shifted exits](ORIENTATION.md) tests the initial assumptions. Reversing the shear preserves a unique zero in each case and moves it by roughly four to five parts per million. Moving the exit earlier by 0.001 in field time reverses the ordering of the two clock roots in both numerical examples. The original interval proof applies at the original endpoints. The separate robustness scripts have their own replay instructions.

## What changes for the paper

The zero of a raw momentum entry depends on the canonical boundary convention. Here the endpoint quantities are the local expansion perturbations. The quantity that vanishes is their unequal-time Poisson bracket in the regular reduced Hamiltonian system. This gives a state-independent statement about response. The value of either individual variance continues to depend on the state. Changing the slicing or using other operators presents a different problem.

The [DHOST bounce construction](https://arxiv.org/pdf/2002.08269), [regularity at gamma crossing](https://arxiv.org/pdf/1807.08361), [anisotropic Horndeski stability analysis, §5](https://arxiv.org/pdf/2305.19171), [Hamiltonian perturbations in Bianchi I](https://arxiv.org/pdf/2003.08428), [canonical invariance](https://arxiv.org/pdf/2002.07042) and [unequal-time cosmological commutators](https://doi.org/10.1103/PhysRevD.103.023533) all have prior literature. The narrow candidate contribution is the particular expansion map, proof of a single simple zero over a continuous band and quantitative gain for these two reconstructions. Priority remains open. The result gives no external matching, physical cutoff, stability theorem, vacuum, evidence of a cosmological bounce, or observational spectrum.

## Offline replay

Use Python 3.12.12 with [these package versions](requirements.txt) and assertions enabled. In this folder run

    sh replay.sh

The first two scripts need only SymPy and python-flint respectively. They recover the algebra and perform the interval proof. The last two need the repository's papers/axial-constraint-transfer/code folder and verify the hashes of both imported manuscript modules. They check two-column transfer and rebuild the CSV and plots. Run in a scratch copy to preserve the supplied plot files. Compare signs and bounds across platforms. The last displayed digits of floating-point checks may vary.

Pro Codex performed the derivation and numerical experiments. Claude Code Sonnet 5.5 critiqued a supplied earlier version without execution and requested explicit nonvanishing and constraint checks. The kinetic-slice extension was added after that critique. The final version includes log-curvature transport, background Euler identities, checks for the Friedmann residual and the direction of every possible D crossing. Independent execution with a second validated solver and external scientific review are outstanding.
