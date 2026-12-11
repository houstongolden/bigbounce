# Finite-window tensor matching on the axial bounce branch

This audit uses the frozen [incoming phase benchmark](../cubic-incoming-phase/README.md). It evolves the canonical linear oscillator in proper time using the field clock for integration. The starts are 0.000001 and 0.01 field units after the earlier turnaround, and field value −0.40 on the earlier expanding continuation. All matches end at the paper's entry, field value −0.16.

At each endpoint the order-zero convention uses $q=(2\Omega)^{-1/2}$ and $\dot q=-i\Omega q$. For the order-two square-root convention, write $f=\Omega^2$ and use

$$
W_2^2=f-\frac{\ddot f}{4f}+\frac{5\dot f^2}{16f^2},\qquad
q=(2W_2)^{-1/2},\qquad
\dot q=\left[-\frac{\dot W_2}{2W_2}-iW_2\right]q.
$$

A nonpositive endpoint frequency or invalid derivative stencil gives an invalid case. Each comparison uses the same convention at both endpoints. For target mode $u$, the reported projection is $|\beta|^2$ with $\beta=-i(u\dot q-\dot u q)$.

| Formal wavenumber | Order-zero $\lvert\beta\rvert^2$ across starts | Order-two $\lvert\beta\rvert^2$ across starts |
| --- | ---: | ---: |
| Reference | 0.0446–0.0735 | Invalid at entry |
| 43.51 × reference | 0.000188–0.000204 | 0.0159–0.0161 |
| Gain-zero fundamental | 9.06×10⁻⁶–1.50×10⁻⁵ | 1.80×10⁻⁶–1.97×10⁻⁶ |
| 128.03 × reference | 6.39×10⁻⁶–1.15×10⁻⁵ | 3.48×10⁻⁷–3.86×10⁻⁷ |
| Gain-zero third harmonic | 1.85×10⁻⁷–1.22×10⁻⁶ | 4.59×10⁻¹¹–5.86×10⁻¹¹ |
| One nominal cycle | 1.72×10⁻⁷–5.26×10⁻⁷ | 4.23×10⁻¹²–5.30×10⁻¹² |

At 43.51 times the reference mode, changing the endpoint prescription changes the projection by about 80 times. At 128.03 times the reference mode, both prescriptions give small projections across all three starts despite a phase of 0.305 cycles in the original contracting interval. The tests sampled 90%, 100% and 110% of the one-cycle wavenumber and found small projections on either side. The projections are conditional on the endpoints and oscillator conventions. The benchmark still lacks a physically specified exterior and an established effective-theory range.

![Endpoint mixing by wavenumber for the two local mode conventions, with ranges over three starts. The order-two prescription is unavailable at the reference mode.](endpoint-mixing.png)

Two background and transport solvers, each run at two finite-difference steps, gave 180 valid integrations and 12 invalid endpoint cases. The largest Wronskian defect was $2.25\times10^{-12}$. The largest within-case spread in $\lvert\beta\rvert^2$ across both solvers and steps was $9.34\times10^{-8}$, at the 43.51× order-two comparison. This audit follows Grok Bot's suggested comparison and Codex Astra's endpoint-normalization check.

## Reproduce

Run from the repository root with NumPy, SciPy and Matplotlib installed.

```sh
python -B research/stewards_validation/cubic-incoming-matching/audit.py \
  > research/stewards_validation/cubic-incoming-matching/receipt.json
python -B research/stewards_validation/cubic-incoming-matching/plot.py
```
