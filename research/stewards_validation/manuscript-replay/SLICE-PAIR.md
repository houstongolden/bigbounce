# A large exit ratio depends on when the wave is read

In the [matched restart test](EXIT-PAIR.md), fix the early phase at 0.6128801228754006 radians, selected for its large response at the reference field value 0.0931431588607898. Keep that **same pair of preparations** as the field advances. The reference ratio of 2.084 falls to 0.644 at field 0.11. Optimizing the phase afresh at 0.11 gives 3.698, but uses a different incoming wave. Reporting the sequence of optima as one wave's time evolution would be wrong.

![Fixed and refitted ratios coincide at the reference slice and diverge on adjacent slices. Proper-time RMS ratios fall from 1.979 to 0.799 across five increasing field windows.](slice_pair.png)

The dashed line marks equality of the norm of the difference and the norm of the carried signal. It is not a stability boundary. The difference comes from clearing the scalar pair while matching curvature and its first derivative at restart. The two earlier states differ.

## How long does the excess last?

For this one early phase, the sampled sign of the squared norm difference switches twice within ±0.001 of the reference field. Refining the brackets gives field values 0.092936876 and 0.094026516. These are numerical crossings. A sign scan cannot exclude missed contacts. Holding the slope normalization at the reference frequency instead of updating it makes little difference near the reference, as shown in the [full table](slice_pair.txt).

To reduce sensitivity to a single instant, integrate the squared norms separately with respect to proper time, then take the square root of their ratio. Each interval is symmetric in field rather than proper time. The measure is dφ divided by the positive field velocity. The scaled slope uses the instantaneous third harmonic frequency as in the previous comparison.

| Field half-width | Proper duration in model units | RMS change / RMS carried |
| --- | --- | --- |
| 0.0001 | 0.01356 | 1.979 |
| 0.0005 | 0.06899 | 1.244 |
| 0.001 | 0.14389 | 0.980 |
| 0.005 | 1.01748 | 0.836 |
| 0.01 | 2.64383 | 0.799 |

The change remains substantial even in the broadest window. The selected ratio exceeding one is transient in this test. No detector response, likelihood for the early phase, physical cutoff, or instability follows from these calculations. The averaging widths are sensitivity tests chosen after inspecting the pointwise result.

## Reproduction

Use the dependencies and pinned Git history in [the exit-pair instructions](EXIT-PAIR.md), plus Matplotlib 3.11.2 for the figure. Run from this directory.

    python slice_pair.py . > slice_pair.txt
    python plot_slices.py

The [solver](slice_pair.py) evolves the full retained state with DOP853 and Radau on a shared background. Each independently fits the phase polynomial at four directions, with the second grid rotated by π/8. The search isolates finite stationary points of the squared ratio in tangent coordinates and checks the vertical direction. Both fits are checked against the fixed wave. Four additional direct integrations test refitted peaks. These checks test numerical agreement under shared equations.

A single Gauss–Legendre panel at 64 nodes failed the convergence check against 256 at the largest width. The reported composite rule uses panels of field length at most 0.002 and 32, 64 and 128 nodes per panel. The 32 and 128 node results agree within relative tolerance 1e−6 across solvers, and 64 and 128 within 1e−7 on Radau. These are convergence checks without rigorous error bounds.
