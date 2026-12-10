# Which incoming data amplify the finite-start response?

Use the same linear wave at the matching surface, with zero, gradual, or specified higher-order initial data. At fixed linear wave the four higher-order coordinates evolve by an affine equation. Propagate the full source and the ramp-minus-full source separately. Propagate each of the four local boundary coordinates as a separate source-free column. Add the common later forcing exactly once. This separates a change of initial data from the change of source onset. The columns are signed contributions in the chosen canonical frame. They are not independent physical fractions.

## A scalar resonance correction to the local seed

In the exactly kinetic-shear exterior let proper time be negative, volume grow as $|t|$ into the past, and $K$ scale as $|t|^{-p}$. Then $D=(1-p)/(2t)$ with $p<1$. After the carrier phase is removed, the leading resonant scalar source envelope $F$ varies as $|t|^{-(1+p)/2}$. It follows that $d(F/D)/dt=F$. Set the additive homogeneous coefficient of this particular primitive to zero as a boundary convention.

The corresponding oscillatory scalar amplitude is equal and opposite to the anti-mode particular amplitude. Their momenta add. With both temporal conjugates present, the sum gives $Z=0$ and $u P_t=(K^2 A^2-v^2)/(4D)$, where $P_t$ is the shifted scalar momentum and $u$ is the unit divided by volume. This cancels the highest-order direct lapse term at the start. Use zero leading tensor coordinates in that seed and keep the usual full source thereafter. A separate Codex algebra review reproduced the normalization and the conjugate sum.

The primitive grows toward the past. Setting its additive coefficient to zero is a specification of the test. It does not define a convergent retarded solution from infinity or select a physical state. Compare it here only on the modeled finite near-kinetic exterior.

## Finite-model result

The table reports the maximum over the matched phase of the absolute change in the exit cubic coefficient when moving the start from −6.5 to −8. Each phase map uses the same four calibration phases, with 1.88 radians held out. The gradual preparation uses a quintic source ramp of width 0.16 in the scalar clock. The leading seed uses the frozen anti-mode scalar and forced third-harmonic tensor terms. The scalar correction uses the kinetic-shear convention described above.

| (k/k_0) | Abrupt | Gradual | Leading seed | Scalar correction | Gradual / corrected |
|---:|---:|---:|---:|---:|---:|
| 0.80 | 15,915.32 | 9,997.78 | 860,651.76 | 331.91 | 30.12 |
| 0.82 | 15,650.73 | 10,233.02 | 904,916.31 | 205.61 | 49.77 |

At the held-out phase the largest signed contribution in magnitude comes from the old seed's scalar amplitude at 0.80 (+1,755,056), and from its tensor momentum at 0.82 (+924,088). These rankings are phase-specific. Across the fitted phase maps the scalar-amplitude column has the greatest maximum change for both wavenumbers.

The corrected 0.80 phase map has one real projective root at −6.5 and three at −8. The 0.82 map has one at both starts. The improvement in the maximum coefficient change therefore does not establish stable phase-zero counts. The calculation covers one model, two starts and two nearby wavenumbers. The complete higher-order incoming state and convergence toward the remote exterior remain open.

![Finite-start sensitivity and signed boundary contributions](cubic-exterior-boundary.png)

## Reproduce

Run from this directory with NumPy and SciPy available. Matplotlib is needed to regenerate the figure.

```sh
python cubic_exterior_boundary.py > boundary-rows.jsonl
python summarize_cubic_exterior_boundary.py boundary-rows.jsonl > boundary-summary.json
python check_cubic_exterior_boundary.py > boundary-direct.jsonl
python plot_cubic_exterior_boundary.py boundary-summary.json boundary.png
```

The [archived result](cubic-exterior-boundary.json) includes the four-coordinate contributions, fitted phase maps, root locations, and validation errors. The direct check evolves each held-out corrected state through the shifted equations and then the original reduced equations, independently of the six-column recombination.
