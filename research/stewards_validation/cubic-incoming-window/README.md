# Earlier incoming slices on the cubic bounce branch

This is a Pro Codex follow-up to the [finite-time cubic boundary response paper](https://github.com/houstongolden/bigbounce/pull/44), pinned to `7198aeb0a22228c76333c3e62c6cb852f2b0ba1c`. It extends the same Case 1 background profiles backward to a field value of −0.42 and tests the paper's zero-higher-order classical preparation on earlier slices. The mode, initial linear trajectory, anchor, outgoing slice and normalizations are fixed. The underlying DHOST model and the literature on alternative incoming states provide the physical context. [Ilyas et al.](https://arxiv.org/abs/2002.08269) · [Zhu et al.](https://arxiv.org/abs/2108.01339)

## Turnaround before the bounce

DOP853 and Radau locate a zero of the mean Hubble rate at a field value of **−0.3560004245**. They agree on the field value within 2.0 × 10⁻¹³. The proper-time Hubble derivative is **−4.0700 × 10⁻⁹**. The backward continuation therefore encounters an earlier transition from expansion to contraction. The lapse constraint residual at the turnaround is below 7.1 × 10⁻¹⁸ in both runs. Extending this particular branch to an earlier scalar field value does not provide an indefinitely earlier slice of the same contracting phase.

For the fixed linear tensor mode, the proper-time equation is $\ddot A+3H\dot A+FK^2A=0$. Rescaling by $q=\mathcal V^{1/2} A$ gives

```math
\ddot q+\Omega^2 q=0,
\qquad \Omega^2=FK^2-\tfrac32\dot H-\tfrac94 H^2.
```

On 401 sampled contracting points from 0.0001 field units after the turnaround through the paper's entry, $\Omega^2$ is positive. The adiabatic diagnostic $|\dot\Omega|/\Omega^2$ is **2.55 to 3.01**. Halving the field-clock differentiation step changes it by at most 1.1 × 10⁻⁹. These values fail the usual slow-frequency-variation condition in this canonical variable across the sampled pre-entry window. The test supplies no adiabatic vacuum prescription for this mode. An actual match to a different exterior could change that conclusion.

## Classical preparation scan

The linear tensor pair is integrated backward and forward from the paper's exact entry pair. At each candidate slice the 12 higher-order coordinates and momenta are set to zero. The shared linear pair at the reference slice agrees to within 4.0 × 10⁻¹⁴ across preparations. Both solvers reproduce the paper's reference-slice reset coefficient to within 2 × 10⁻¹⁷.

| Starting field | Outgoing curvature coefficient | Ratio to the reference-slice reset |
| --- | ---: | ---: |
| Earlier turnaround, −0.3560004 | 0.00810995 | 1,855 |
| −0.34 | 0.00746624 | 1,707 |
| −0.26 | 0.00464432 | 1,062 |
| Paper entry, −0.16 | 0.00195289 | 446.6 |
| −0.08 | 0.00050212 | 114.8 |
| Reference reset, −0.0203925 | 0.00000437299 | 1 |

The earlier classical starts preserve the positive response on these sampled slices and change its size by up to a factor of 4.15 between the turnaround and the paper's entry. The expansion-side point at −0.42 in the figure is a continuation control. The scan gives evidence of classical preparation dependence. Physical state selection, a matched exterior, effective-theory validity and observational transfer remain separate questions.

![Outgoing curvature for eleven classical preparation slices. The value decreases from about 0.011 in the earlier expansion to 0.0081 at the turnaround, 0.00195 at the paper's entry, and 0.00000437 at the reference reset.](incoming-window.png)

## Reproduce

Use NumPy and SciPy for the audit and Matplotlib for the figure. The checked [receipt](receipt.json) contains both raw integrations. The scan used about 42 seconds of Pro CPU.

```sh
python -B research/stewards_validation/cubic-incoming-window/audit.py \
  papers/cubic-boundary-response /path/to/incoming-window.json
python -B research/stewards_validation/cubic-incoming-window/plot.py
```
