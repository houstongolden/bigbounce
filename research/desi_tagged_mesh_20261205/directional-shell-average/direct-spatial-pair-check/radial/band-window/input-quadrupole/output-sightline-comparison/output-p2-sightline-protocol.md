# Output sight-line geometry with fixed input monopole and quadrupole

Use the same released mock-1 Southern QSO–LRG mask, weights, fixed
native normalization, box and 96³ interlaced TSC assignment. Test
the two preregistered narrow input bands and output indices 3, 4
and 5. Include the isotropic input kernel and a quadrupole input
with the physical midpoint sight line, holding input geometry
constant throughout the comparison.

Estimate four symmetric output P2 projections:

1. Average the two original ordered assignment-cell endpoint P2
   projections in unnormalized physical output units.
2. Average the two output P2 projections with physical object
   endpoint vectors, held fixed throughout each assigned pair.
3. Use the physical pair midpoint for the output projection.
4. Use the angular bisector for the output projection.

All use a single output factor 5. Use the same fixed QSO-first
reference peak to express every output projection in common units.
The finite-k input columns are volume-weighted (j_0) and
(-j_2 L_2) with the latter's midpoint input angle.

Use fresh seed 20261205683, a disjoint 8,192-pair pilot and 32
validation batches of 4,096 shared catalogue pairs. Reuse the
pinned eight deterministic finite-angular point expectations in
the common assignment-cell symmetric output, allowing ordinary
control-variate adjustment of every paired component and input.
Store baseline and consecutive paired differences with common
validation batches. The output covariance and any ratio inference
must preserve the covariance shared by P0 and P2 input estimates.

Report distinct approximate joint 95% Bonferroni t families for all 48
absolute coefficients, 36 consecutive differences, and eight
registered-bin cancellation ratios. Use Fieller inversion with the
common-pair covariance for the ratios. Report an unresolved ratio
rather than assuming a near-zero denominator can be divided.
Verify the original assignment-cell projections and all the new
fixed pair LOS projections against explicitly summed sparse Fourier
modes on small weighted catalogues. This tests a defined output
choice on one mask and uses no held-out catalogue or likelihood.
