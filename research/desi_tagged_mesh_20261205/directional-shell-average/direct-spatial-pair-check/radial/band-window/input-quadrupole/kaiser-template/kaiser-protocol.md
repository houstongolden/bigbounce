# A physically tied input template for the released DESI mask

Use a linear cross-tracer Kaiser template at z=0.956, the published
DESI DR1 LRG×QSO FKP effective redshift. Use the published bias
coefficients b_Q(z)=0.237(1+z)²+0.771 and
b_L(z)=0.209(1+z)²+1.415 with the fitted offsets set to zero
for this fiducial comparison. The growth rate and linear matter
spectrum come from the archived local CLASS configuration.
Treat redshift, fitted biases and cosmology as fixed inputs.
This is a theoretical injection through the same released
development mask, not a fit to the mock or observed data.

Use the three Legendre coefficients of
`(b_Q + f mu²)(b_L + f mu²)P_m(k)`. Propagate the monopole,
quadrupole and hexadecapole separately with the midpoint input
sight line and the three real orientation kernels
`j0(kr), -j2(kr)L2, +j4(kr)L4`. Use normalized `k² P_m(k) dk`
within each input band. Compute all nine native coarse bands
between 0.002 and 0.020 h/Mpc, and the previously registered
two narrow bands as separate targets. Sum the nine disjoint
bands with their actual `k² P_m` fractions for the truncated
broadband result. Do not include the two overlapping narrow
bands in that sum.

Keep the common normalization and symmetric assignment-cell
and physical midpoint output quadrupoles from the previous
output sight-line comparison. Evaluate output indices 3, 4
and 5 and register index 4 for the narrow-band reversal test.
Use 8,192 pilot pairs and 32 batches of 4,096 validation pairs
with the fresh seed 20261205684. Use the same eight fixed
deterministic point control means for adjustment. All input
bands, multipoles and output definitions share draws. Report
the four registered narrow-band model signs as one approximate
joint 95% family, the six broadband signs as a second family,
and the 66 band-resolved model signs as a third family.
Compute uncertainty after summing multipoles and bands within
each batch. Report how much the hexadecapole changes the central
prediction. Test direct quadrature, angular identity, units,
and normalization on manufactured controls before the run.
No power above 0.020 h/Mpc, higher nonlinear multipoles,
light-cone evolution or observational likelihood is included.
