# Does the reset sign change survive a phase scan?

Yes, for a broad set of phases in this truncated system. Compare the **same reset history** on uniform field and uniform scalar-flow expansion slices. The exit cubic coefficients have opposite signs over 83.19% of the early equal-energy phase circle at the reference wavenumber. The signed comparison uses the same reflection origin on both surfaces. This fraction measures angular length. It is not a probability for primordial waves.

![Signed reset curvature coefficients on two exit surfaces. Shading shows opposite signs.](clock-phase.png)

The vertical scales differ by a factor of 100. The small same-sign interval near θ = 0.60752 radians is below the line width. Use the [root list](clock-phase.txt) for narrow intervals. Because the responses change sign together under θ → θ + π, it suffices to use [0,π). On this interval the two coefficients have the **same** sign only inside the following open intervals, in radians. Zeros are excluded from both classes.

| Start | End |
|---:|---:|
| 0.60748945 | 0.60754554 |
| 1.65032882 | 2.17246436 |
| 2.17841198 | 2.18417977 |

## Why the near-zero regions do not dominate

For each second clock we integrate the squared field-slice coefficient over the opposite-sign intervals and divide by its integral over the full half circle. We also compute the normalized inner product of the two signed curves, without subtracting their means. Squared coefficient here is a descriptive weight, not gravitational radiation energy.

| Reset comparison with field | Opposite signs | Field squared share | Normalized inner product |
|---|---:|---:|---:|
| Transverse area | 1.173% | 7.09 × 10⁻⁸ | +0.999322 |
| Scalar kinetic density | 0.133% | 3.30 × 10⁻¹² | +0.99999985 |
| Scalar-flow expansion | 83.195% | 0.970113 | −0.863861 |

For expansion the same intervals contain 99.39% of the squared expansion-slice coefficient. A different comparison, carried versus reset on expansion slices, has opposite signs over 81.90%. These questions use different pairs of curves.

## Reconstruction and checks

[Phase code](clock_phase.py) rotates the initial pair (A,v/ω) from the reference wave at φ = −0.16, where ω² = F k²/a_parallel². The linear pair has degree one, the driven scalar pair degree two and the third harmonic degree three in these data. The shift of the exit surface is quadratic, multiplied by a linear coefficient in the [clock transformation](CLOCK-GRAPH.md). Resetting the higher orders on the original incoming field cut preserves this homogeneity. The calculation concerns a prescribed second-order field-slice preparation and a cubic measurement.

Each curve is therefore a binary cubic in cos θ and sin θ. Four angles separated by π/4 fix its coefficients. Divide by cos³ θ, solve the polynomial in tan θ, check the missing point π/2 separately and partition at all real roots. Integrate the squared curves on these intervals. No angular histogram enters the sign fraction.

An independently written six-state evolution omits the homogeneous and fundamental corrections, which do not enter the third mode here. It uses DOP853 and a second fit with Radau shifted by 0.17 radians. The largest absolute coefficient difference is below 5.84 × 10⁻¹⁵. For each of the seven intervals, the full frozen 14-state code at the midpoint reproduces the predicted signs and values to within 1.8 × 10⁻¹⁵ absolute. The reductions share the background and clock definitions. These are floating-point checks, not certified intervals.

[Wavenumber test](clock-wavelength.txt) repeats two DOP853 fits at each of nine k/k₀ values from 0.25 to 4. The angular fraction falls from 95.39% to 62.89% across the sampled values. The four metrics in order are angular fraction, normalized inner product and the two squared shares. [Code](clock_wavelength.py) changes the phase ellipse with frequency and rescales the cubic to a common early quadratic energy. It does not establish monotonicity between samples, a cosmological prior or applicability beyond the model.

## Reproduce

Use Python with NumPy, SciPy and Matplotlib in a checkout containing the frozen revision. The first command creates a fresh directory and writes the wavenumber output there.

    bash clock_phase.sh "$HOME/Code/clock-phase-fresh" > replay.txt
    cmp replay.txt clock-phase.txt
    cmp "$HOME/Code/clock-phase-fresh/clock-wavelength.txt" clock-wavelength.txt
    python -B plot_clock_phase.py
