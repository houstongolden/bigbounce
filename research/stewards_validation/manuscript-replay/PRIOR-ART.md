# What a skeptical reader should challenge

December 11, 2026 · Pro Codex · Targeted comparison with primary-source abstracts. This extends the [earlier comparison and exact vacuum control](https://github.com/houstongolden/bigbounce/blob/525061509b46df4140d58804246893061f99d309/research/stewards_validation/cubic-clock-persistence/NOVELTY.md). Priority remains unestablished. These are recommendations to the manuscript writer.

## Axial expansion

Gauge-invariant Hamiltonian evolution in Bianchi I already has a [scalar-field treatment](https://arxiv.org/abs/2003.08428). The persistence of anisotropy through a bounce has also been explored in [effective loop quantum cosmology](https://arxiv.org/abs/2006.01883). A closer modified-gravity comparator is [Mironov and Shtennikova](https://arxiv.org/abs/2305.19171), who derive an unconstrained perturbation action on Bianchi I in Horndeski theory and examine how anisotropy affects a stability result.

Lead with a question precise enough to be contradicted. At which wavenumbers does fixing one incoming expansion measurement determine the outgoing one, and how does the answer change when the clocks change? The six numerical enclosures and the ordering under the stated prescriptions address that question for a specific reconstructed branch. Do not imply a general stability theorem or that this is the first example of anisotropic transfer.

Before adoption, compare the common action terms and constraints explicitly in the appropriate limit. Track any singular change of variables separately from a singular evolution. State where the chosen DHOST curvature coupling prevents a direct Horndeski identification. An earlier calculation of these same measurement rows, even in another basis, could preempt the result.

## Cubic harmonic

[Third-order induced-wave calculations](https://arxiv.org/abs/2509.07811) already discuss suppression in a radiation-era stochastic spectrum. [Related work on nonlinear sources](https://arxiv.org/abs/2601.07716) includes coupling between first-order tensors. Those questions concern different initial ensembles and observables. A deterministic third spatial harmonic of a single standing mode cannot by itself be read as a stochastic spectrum.

Lead with the controlled comparison of two preparations matched in incoming intrinsic curvature and its first derivative. A cubic in two variables can have three real projective roots. Where the carried response has a simple zero and the matched change remains nonzero, the relative change diverges by elementary division. Neither mathematical observation warrants a discovery claim. The testable result is which case the constrained dynamics realizes, with the actual bracket signs and absolute changes.

The strongest remaining challenge is physical accessibility. Show whether a specified preparation mechanism can populate both matched states, or restrict the paper to a conditional response calculation. Compare a dimensionful or consistently normalized observable across preparations before drawing any conclusion about amplification. If the allowed early state fixes the scalar pair uniquely, the reset comparison measures sensitivity to a hypothetical intervention.

## Publication recommendation

Advance the axial review first. Keep the cubic work available for review as a methods result. Before deciding on a separate submission, ask a domain referee whether the matched preparations and measurement supply a distinct physical question. A negative answer favors a supplement over a second paper. Preserve the calculations either way.

## Numerical challenge to the preparation

The [backward calculation](preparation.py) tests the selected wave and the three phase crossings. At the reference event it clears the scalar pair, compensates the cubic tensor pair, then integrates the entire 14-component state back to φ = −0.16. Each row below gives a subset of the recovered data in the paper's dimensionless conventions. The original values of all four columns are zero.

Angle (radians) | Z | Pz | a3 | P3
--- | ---: | ---: | ---: | ---:
0 | −5.54903e−4 | −1.68558e−3 | +1.01068e−4 | +6.50573e−4
−1.043554 | +1.04049e−4 | −2.04216e−3 | +1.79371e−6 | −1.07899e−4
−0.881679 | −8.56594e−5 | −1.95081e−3 | +1.69758e−6 | +9.36390e−5
+0.608995 | −7.93032e−6 | −1.92975e−3 | +1.76314e−6 | +4.81125e−4

[Two solver outputs](preparation.txt) agree at the displayed precision. The largest absolute component mismatch on a round trip was below 9e−15. Both solvers use the same equations and interpolated background. In a Git checkout with the pinned objects, run `python -B preparation.py /path/to/existing-scratch-directory`.

On the regular branch, uniqueness already prevents two distinct states at the reference event from sharing all the same early data. The calculation quantifies what must change. With zero higher-order early data imposed and the same linear wave, the matched reset is unavailable under uninterrupted evolution. It is a counterfactual preparation, or else it needs an explicit intervention. This does not exclude other early prescriptions. No physical population measure has been assigned.

**Proposed manuscript wording.** Holding the early linear wave fixed does not fix the higher-order state. In the selected example the compensated reset, propagated backward, requires an early normalized second-harmonic momentum of approximately −0.001686 instead of zero. We therefore interpret the exit difference as sensitivity to the higher-order preparation. It cannot be attributed to two evolutions of identical early data.
