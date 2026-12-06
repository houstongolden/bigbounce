# Registered comparison of monopole and quadrupole input columns

For each registered input band, define the output quadrupole in
fixed peak units by (A+qB), where (A) is the archived
monopole-input coefficient, (B) is the new symmetric
endpoint quadrupole-input coefficient, and (q) is input P2/P0.
Use independently seeded estimates of (A) and (B).
The ratio that makes the output zero is (-A/B) if the
denominator is resolved in the four-cell primary family.

Report an approximate simultaneous confidence set for the
four ratios by inverting ((A+qB)^2\le t^2(s_A^2+q^2s_B^2)).
Use the same two-sided Bonferroni (t_{31}) multiplier as for
the four-cell primary sign family, separately for these ratios.
If the quadratic does not give bounded endpoints, report the
set as unresolved. These are conditional pair Monte Carlo
intervals. They are separate from uncertainty in the real
input P2/P0, mask, estimator, and physical wide-angle corrections.
