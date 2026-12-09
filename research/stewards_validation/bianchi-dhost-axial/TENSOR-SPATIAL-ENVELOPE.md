# The outgoing tensor correction survives away from the antinode

In the one-percent-shear DHOST Case 1 calculation, the maximum outgoing cubic tensor field over incoming phase and position is **3.97846 × 10⁻⁷** per cubed reference amplitude at incoming $K/|H|=0.50$. The maximum restricted to the antinode is **2.50260 × 10⁻¹⁰**. Comparing the two envelopes gives a factor of **1,589.74**. At the phase that maximizes the whole field, the separately measured antinode coefficient is $6.6041\times10^{-11}$. [Parent phase scan](TENSOR-PHASE-SCAN.md) · [Case 1 source](https://arxiv.org/abs/2002.08269)

![The two harmonics nearly cancel at the antinode. At a different position the correction grows to approximately four times ten to the minus seven. The right panel compares both phase envelopes at four wavenumbers.](tensor-spatial-envelope.png)

| Incoming $K/|H|$ | Maximum anywhere in the wave | Maximum at the antinode | Ratio of maxima |
| ---: | ---: | ---: | ---: |
| 0.05 | $3.97754\times10^{-8}$ | $1.4832\times10^{-12}$ | 26,817 |
| 0.10 | $7.95523\times10^{-8}$ | $6.3239\times10^{-12}$ | 12,580 |
| 0.25 | $1.98894\times10^{-7}$ | $4.7483\times10^{-11}$ | 4,189 |
| 0.50 | $3.97846\times10^{-7}$ | $2.50260\times10^{-10}$ | 1,590 |

## Why position changes the conclusion

The outgoing field coefficient is $a_1(\theta)\cos(kz)+a_3(\theta)\cos(3kz)$. The opposing harmonics nearly cancel where both spatial cosines equal one. Away from that point they can reinforce. At $K/|H|=0.50$, the peak occurs at $\theta/\pi=-0.195887$ and $kz/\pi=0.304094$, up to sign and spatial symmetries. The spatial RMS at that incoming phase is $2.58400\times10^{-7}$. With zero incoming linear velocity the spatial maximum is $1.59848\times10^{-10}$, while the antinode residual is about $10^{-23}$.

For each incoming phase, set $z_c=\cos(kz)$ and $b=a_1-3a_3$. The field becomes $bz_c+4a_3z_c^3$. Its absolute spatial maximum is attained at an endpoint or at $z_c^2=-b/(12a_3)$ if that point belongs to the interval. The interior branch has squared value $-b^3/(27a_3)$. The reproduction finds phase stationary points on both branches and checks the branch boundaries and pure velocity. An independent trigonometric grid of 4,097 incoming phases by 2,049 positions agrees within $7.3\times10^{-7}$ relative across the four cases.

Direct DOP853 and Radau reintegrations at the maximizing phase and largest wavenumber agree with the phase reconstruction to $2.0\times10^{-19}$ in absolute field coefficient. Codex/Astra independently checked the stationary candidates. The values apply to the two retained harmonics, the parent gauge and the specified finite-time initial data. The calculation establishes a limitation of the antinode diagnostic. A physical initial state and invariant observable still require separate derivations. [Direct comparisons](tensor-spatial-direct-check.json) · [Full numerical records](tensor-spatial-envelope.json)

## Reproduce on CPU

Python 3.14.4, NumPy 2.5.5, SciPy 1.18.1 and Matplotlib 3.11.2 from the Pro environment. The replay binds its input SHA-256 in the numerical record.

```sh
OPENBLAS_NUM_THREADS=1 python -B tensor_spatial_envelope.py tensor-phase-scan.json > spatial-replay.json
cmp tensor-spatial-envelope.json spatial-replay.json
OPENBLAS_NUM_THREADS=1 python -B tensor_spatial_direct_check.py > direct-replay.json
cmp tensor-spatial-direct-check.json direct-replay.json
python -B plot_tensor_spatial_envelope.py
```
