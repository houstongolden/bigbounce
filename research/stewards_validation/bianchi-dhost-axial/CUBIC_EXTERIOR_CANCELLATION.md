# The leading exterior scalar and tensor sources cancel

At matched phase 1.88 radians and ramp width 0.16, the cancellation between the two inherited forcing contributions persists at all three nearby wavenumbers. Each contribution was integrated with the other source disabled. A separate joint integration reproduces their sum within 1.60 × 10⁻⁷ relative to the inherited result at every point. This comparison subtracts the fixed post-match source from the joint result before comparing it with the pre-match contributions.

| Relative wavenumber | Start | Inherited sum | Larger contribution / absolute sum |
| ---: | ---: | ---: | ---: |
| 0.78 | −6.50 | +2,681.72 | 28,638 |
| 0.80 | −6.50 | −2,427.88 | 21,233 |
| 0.82 | −6.50 | −1,717.04 | 10,035 |
| 0.78 | −8.00 | +4,999.84 | 522,948 |
| 0.80 | −8.00 | −12,425.33 | 141,104 |
| 0.82 | −8.00 | −208.61 | 2,793,866 |

![Opposing contributions cancel at nearby wavenumbers, with the largest ratio near the small inherited sum at 0.82](cubic-exterior-cancellation.png)

## Leading cancellation

In the canonical exterior let $K$ be the physical axial wavenumber, $D=H-s$, $C=y^2/2$, and $v=dA/dt$. For a leading positive-frequency wave $v=iKA$, the constraint source $h_a$ is $-K^2A^2/2$. The driven scalar response in the opposite oscillator branch has $Z=iDKA^2/(8C)$ at leading order. It gives a scalar-induced lapse $+K^2A^2/(4C)$ and shift $+iK^3A^2/(2C)$. The direct lapse is $-K^2A^2/(2C)$.

In the positive-frequency third-harmonic tensor projection, the terms proportional to $Z$ cancel, leaving $iKA$ times the lapse divided by two plus $A$ times the shift divided by four. The scalar-induced lapse and shift each contribute $+iK^3A^3/(8C)$. The direct lapse contributes $-iK^3A^3/(4C)$, cancelling their sum. An independent algebra check reproduced the signs and factors.

## Combine the terms in the equations

Use the real scalar offsets $Z_c=DAv/(8C)$ and $uP_c=(K^2A^2-v^2-δAv)/(8D)$ in the shifted scalar variables, with $u$ the momentum unit divided by volume and $δ=3s$. Subtract the ramp times these offsets from the integrated scalar state. Retain their time derivatives, including the derivative of the ramp. This is an exact change of integration variables for the existing forced model.

The leading tensor amplitude and momentum sources can then be grouped as factors of $v^2+K^2A^2$. They vanish on a pure positive-frequency traveling phasor. For a real standing wave the same factor keeps its nonoscillatory part in the monochromatic limit. The grouped and original tensor expressions agree in 200 exact rational substitutions. At the −8.00 start the compensated ODE reproduces the original exit coefficient at 0.80 and 0.82 within 1.0 × 10⁻⁹ relative to the full result, or 1.54 × 10⁻⁸ relative to the inherited result.

These are local exterior identities and finite-start integrations at one matched phase. They leave the free homogeneous scalar response, the subleading accumulated drive, and the root topology across wavelengths open. The source split depends on the canonical variables. The combined exit is the quantity compared with the original transport.

## Replay

```sh
python -B check_exterior_contact_algebra.py
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_cancellation.py split
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_cancellation.py joint
OPENBLAS_NUM_THREADS=1 python -B cubic_exterior_cancellation.py compensated
python -B plot_cubic_exterior_cancellation.py cubic-exterior-cancellation.json cubic-exterior-cancellation.png
```

[Gradual onset study](CUBIC_EXTERIOR_SWITCH.md) · [Numerical archive](cubic-exterior-cancellation.json) · [Replay code](cubic_exterior_cancellation.py)
