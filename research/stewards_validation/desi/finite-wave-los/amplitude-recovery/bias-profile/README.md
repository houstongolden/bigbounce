# What changes when each latitude can fit its own tracer bias?

Allowing independent, scale-independent tracer biases at high and low latitude preserved ensemble transfer and worsened single-realization precision. The field-level estimator recovered **102.30** for a target transfer of 100, compared with 101.61 at fixed bias. For injected high-minus-low contrast +100, its RMSE rose from **22.44 to 28.90 fNL units**. The paired increase was 6.45, with a 95% evaluation-seed bootstrap interval of 2.97–10.24. Both estimators used the same 64 training and 96 evaluation fields, input powers, nine shells, weights, and fixed potential-response coefficient. The new fit freed only the scale-independent density bias.

| Joint fit | Transfer at fixed b | Transfer at free b (95% evaluation MC interval) | RMSE at input 0, fixed → free | RMSE at +100 | RMSE at −100 |
|---|---:|---:|---:|---:|---:|
| Field-level mean removal | 101.61 | 102.30 (98.75–105.85) | 19.13 → 22.55 | 22.44 → 28.90 | 23.56 → 29.72 |
| Power comparator | 101.72 | 102.88 (99.17–106.60) | 19.25 → 22.86 | 22.82 → 30.46 | 24.27 → 30.43 |

The 95% transfer intervals condition on the trained templates and quantify uncertainty in an ensemble mean. They do not establish coverage of a single sky realization. Neither joint estimator had any boundary hits among 576 regional fits per estimator. Widening b from [1,3.5] to [0.5,4.5] gave identical joint estimates. Both joint and monopole-only fits passed the frozen recovery criteria. In the joint field-level null case, the mean fitted contrast was −3.32. Across the three scenarios its largest absolute contrast bias was 4.05.

![Paired contrast RMSE with fixed and free density bias for both matched estimators.](bias-recovery.svg)

## Where the amplitude is underdetermined

Quadrupole-only transfer failed: −9.95 for field-level and −19.60 for the comparator, against target 100. The field-level fit hit either bound in **139, 157 and 138 of 192 regional fits** at contrasts 0, +100 and −100. The comparator counts were **123, 139 and 129**. Bias and amplitude boundary counts overlap and are recorded separately in the JSON. These real-space injections have an isotropic source; their quadrupole comes from the mask and fluctuations. One monopole bin alone also cannot estimate two unknowns. For the low footprint, the first noiseless field-level bin has exactly the same power at (fNL,b) = (−30,2.62137), (0,2.24160) and (+30,1.61253), up to the rounding displayed here. They lie on a continuous equal-power curve. Across all 18 bins the weighted local derivative vectors have cosine 0.789 at low and 0.764 at high latitude, quantifying the partial degeneracy that increases the joint-fit errors.

**The tracer field measures the coefficient g = fNL bφ.** At fixed density bias the field bδₘ + gΦ is invariant under fNL → λ fNL and bφ → bφ/λ for any nonzero λ. Masking, mean fitting and taking powers preserve this identity. Doubling fNL from 30 to 60 and halving bφ leaves every trained bandpower exactly equal. If bφ is unknown separately in each region, only the regional products enter, so an unrestricted fNL contrast cannot be recovered. With a common unknown bφ an overall rescaling still remains. The numerical fNL units above are conditional on fixed bφ = 2.16348935. The relation used to generate that coefficient at the original bias is not reimposed when fitting b. An external prior or response model could supply the missing scale; the present fields provide no independent measurement of it.

## Fit and checks

Let u=b/b₀ and v=fNL/100 for this fixed bφ. Each training mean predicts u²A+uvB+v²C. For each positive u, write z=v/u and M=A+zB+z²C. In the weighted fit the unbounded best u² at given z is (y·M)/(M·M). The code checks every admissible interior stationary ratio, all four box boundaries and corners. Independent two-dimensional differential-evolution spot checks agreed in objective to 1.37×10⁻¹¹. Independently solving the fixed-b slice for all fitted spectra reproduced the previous fNL estimates within 4.0×10⁻¹³. The [preregistered protocol](protocol.md) and [numerical receipt](results.json) contain the convergence criteria and diagnostics.

Run `python profile.py` with NumPy and SciPy against the parent [raw power coefficients](../powers.npz), followed by `python figure.py` to regenerate the [six-row comparison](paired-errors.csv) and plot. The [regional fits](regional-fits.npz) have axes truth scenario, evaluation seed, low/high latitude and fitted (b,fNL).
