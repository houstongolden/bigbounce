# A unique expansion response zero in an axial bounce

Candidate supplement to [the axial methods draft](../../../papers/axial-constraint-transfer/main.tex). The manuscript and its archived numerical results are unchanged.

Consider two linear perturbations with the same incoming perturbation of the local expansion, but different incoming curvature. **At one wavenumber in the tested band they must have the same outgoing expansion.** At every other wavenumber in that band, changing the incoming curvature at fixed expansion changes the outgoing expansion. This statement concerns two specified times inside the model.

## Result to reproduce

Take the positive-shear reconstruction, the two uniform-field slices at g=1, and the orthonormal real axial Fourier mode of the stated ADM action. Use the entry physical wavenumber in units of the absolute entry mean Hubble rate, r = k/(a∥ᵢ |Hᵢ|). The interval computation covers 0 < r ≤ 1. Calibrate 3sᵢ²/ρᵢ to 0.01 on the branch with bounce shear in 1.7725099365127051 × 10⁻⁶ ± 3 × 10⁻²². The point seeds give opposite signs about the target. The proof covers the entire seed interval. The archived paper's nominal shear seed is a distinct numerical preparation.

| Correction f(X) | Interval enclosing the unique zero in r | Separate two-column estimate |
| --- | --- | --- |
| 300 X² + 600000 X³ | (0.45599845, 0.45599847) | 0.4559984563 |
| 2000000 X³ | (0.38233439, 0.38233441) | 0.3823343995 |

At the respective zero, the exit perturbation of the expansion trace equals a positive multiple of the entry perturbation for **every** incoming pair. The multiplier lies between 0.9995730 and 0.9995731 for each correction. For any finite, positive incoming expansion variance, the exit-to-entry variance ratio lies between 0.9991461 and 0.9991463. The bounds overlap. No equality of the two multipliers is claimed.

![Three example variance ratios intersect at one point per correction near 0.456 and 0.382. They separate toward larger wavenumbers.](variance.png)

[Vector figure](variance.pdf) · [82 plotted points](curves.csv) · [Derivation](DERIVATION.md) · [Interval receipt](certificate.txt) · [Direct transfer checks](controls.jsonl)

The plot uses classical input covariances in curvature ζ and scaled expansion χ at entry. Their standard deviations are in the ratio 1 to 10⁻⁴, with correlations −0.8, 0 and 0.8. A common amplitude cancels. Lines join samples of the manuscript solver. The proof works with the linear transfer directly, independently of those three examples. The CSV response is the normalized bracket C₁ from the derivation. The vertical axis is a ratio of variances, with no observational data.

## What changes for the paper

The zero of a raw momentum entry depends on the canonical boundary convention. Here the endpoint quantities are the local expansion perturbations. The quantity that vanishes is their unequal-time Poisson bracket in the regular reduced Hamiltonian system. This gives a state-independent statement about response. The value of either individual variance continues to depend on the state. Changing the slicing or using other operators presents a different problem.

The [DHOST bounce construction](https://arxiv.org/pdf/2002.08269), [regularity at gamma crossing](https://arxiv.org/pdf/1807.08361), [anisotropic Horndeski stability analysis, §5](https://arxiv.org/pdf/2305.19171), [Hamiltonian perturbations in Bianchi I](https://arxiv.org/pdf/2003.08428), [canonical invariance](https://arxiv.org/pdf/2002.07042) and [unequal-time cosmological commutators](https://doi.org/10.1103/PhysRevD.103.023533) all have prior literature. The narrow candidate contribution is the particular expansion map, proof of a single simple zero over a continuous band and quantitative gain for these two reconstructions. Priority remains open. The result gives no external matching, physical cutoff, stability theorem, vacuum, evidence of a cosmological bounce, or observational spectrum.

## Offline replay

Use Python 3.12.12 with [these package versions](requirements.txt) and assertions enabled. In this folder run

    sh replay.sh

The first two scripts need only SymPy and python-flint respectively. They recover the algebra and perform the interval proof. The last two need the repository's papers/axial-constraint-transfer/code folder and verify the hashes of both imported manuscript modules. They check two-column transfer and rebuild the CSV and plots. Run in a scratch copy to preserve the supplied plot files. Compare signs and bounds across platforms. The last displayed digits of floating-point checks may vary.

Pro Codex performed the derivation and numerical experiments. Claude Code Sonnet 5.5 critiqued a supplied earlier version without execution and requested explicit nonvanishing and constraint checks. The final version includes log-curvature transport, background Euler identities, checks for the Friedmann residual and the direction of every possible D crossing. Independent execution with a second validated solver and external scientific review are outstanding.
