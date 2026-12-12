# Does a zero of the cubic curvature erase its exit signal?

**No, in the fixed preparation family tested here.** At each of the three previously bracketed phases the curvature is near zero, but the proper-time slope is finite. Matching the incoming curvature and slope while clearing the scalar pair changes the outgoing pair by about 2.00%, 1.66% and 2.96% respectively in the metric below. The apparent divergence obtained by dividing by curvature alone does not survive this test.

Use the reference restart, exit and equal early quadratic energy of the [review draft](cubic-review.pdf). Write the carried exit pair as (r,d) with r the third curvature coefficient and d its proper-time derivative divided by the instantaneous third harmonic frequency 3 k exp(−axis) √F at exit. This scale comes from the homogeneous tensor equation. It makes the units comparable but does not define a conserved energy or a detector. Let (u,w) be matched minus carried. Measure the relative change by

    Q(h) = hypot(u,h w) / hypot(r,h d).

At phase 0.6128801228754006 rad the carried pair is approximately (−1.976e−5, 2.803e−7), and its change is (1.211e−10, 4.118e−5). Q(1) reaches about 2.0844 here. This phase is distinct from the curvature zero near 0.608995. Both DOP853 and Radau reproduce the large ratio. The small denominator and the slope change matter together.

| Slope weight h | Q at this phase | Number of intervals with Q > 1 per half turn |
| --- | --- | --- |
| 0.1 | 0.20846 | 0 |
| 1 | 2.08440 | 3 |
| 10 | 20.63935 | 3 |

The [three intervals](windows.txt) at unit weight span about 0.00622 radians in total. No phase distribution is assumed. An order-one relative change is sensitive to how we weight the measurements. It is **not** a claim of instability or observed amplification. The two preparations have different earlier data. This is a test of a fixed reduced model, not a result for arbitrary incoming modes or a proof of validity of the effective theory.

## Reproduction and limits

From a checkout containing the pinned source commit in field_pair.py, use Python 3.12 with python-flint 0.9.0, SymPy 1.14.0, NumPy and SciPy. Supply an existing scratch directory for the field-time replay. This supplement is separate from the frozen referee ZIP.

    python proper_phase.py 28 45 pair > pair28.txt
    python proper_phase.py 36 65 pair > pair36.txt
    python pair_windows.py
    python field_pair.py .

At retained order the two initial linear coordinates enter linearly, the scalar forcing quadratically and the tensor response cubically. Matching is linear in cubic data with the same linear wave. Thus each output is a homogeneous cubic in cosine and sine. Four directions determine each polynomial. Seven additional directions check it. The [two](pair28.txt) [orders](pair36.txt) agree after rounding coefficients to 18 significant digits.

Divide out the common cosine cubed and use t = tan(phase). The squared ratio becomes rational. The leading coefficients check the omitted vertical direction. Exact real-root counts for the rounded polynomials bound the unit-weight carried norm above 1.97579e−5 and Q(1) below 2.08440. Isolating roots of the numerator minus denominator gives the windows. [Full field-time integrations](fieldpair.txt) check each unit-weight endpoint and midpoint using the original equations and a separate integration scheme. The root counts apply to rounded fits. Neither the ODE error nor the physical model is certified by this calculation.
