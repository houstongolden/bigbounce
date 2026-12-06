# Donor lineage in the public DESI FFA development mock

Use only the already opened public EZmock dark v1 mock1, with the NGC and SGC data and index-0 random files for LRG and QSO. Verify the official SHA-256 list for those eight inputs before reading any rows. Join the signed integer TARGETID in the data to TARGETID_DATA in the randoms separately for each tracer. The released random FITS stores TARGETID_DATA in binary64. Accept its identifiers only when every value is finite, integral and strictly inside ±2^53, and require the source data identifiers to be in that same range. Join against both caps to distinguish unmatched and cross-cap donors. Repeat the accounting for 0.8 < z < 1.1. Compare exact stored redshifts, total weight, FKP weight, their product and PHOTSYS among matches. Count reused donor IDs, and count random positions drawn from a donor on the opposite side of the registered |b|=40-degree split. A one-step circular shift in the sorted donor ranks tests for incidental exact redshift matches. Compare independently selected random row indices with a streaming Python integer-key reference.

Exact agreement with named donors establishes reuse of data-catalogue redshifts in this released random sample. It makes the release unsuitable as the unshuffled arm of a paired radial integral constraint measurement. The observed frequency of donor assignment and reuse is an input-property check. It estimates neither power suppression, a likelihood correction, nor cross-realization variance. Keep mock custody unchanged.

Primary methods: https://arxiv.org/html/2604.05213v1#S3.SS3 and https://arxiv.org/html/2411.17623v2#S4.SS4.

## Fixed-assignment transfer across the analysis regions

For the overlap cut, group donor and receiver by the ordered regions NGC low,
NGC high, SGC low and SGC high using their own sky coordinates and the same
|b|=40° split. Tabulate the 4×4 counts and sums of the released random
WEIGHT × WEIGHT_FKP. Normalize within each receiver. The resulting
row-stochastic matrix gives the exact fractional change of the receiver's
total pre-normalization random weight when each donor region supplies a
small common multiplicative modulation and donor assignments stay fixed.
A constant perturbation maps to a constant. In each receiving cap report
the high-minus-low difference for unit modulation of all high-latitude
donors. A within-region-only map would give one. This is a normalization
response of the assigned random catalogue. It does not model a rerun of
the donor sampling, FKP estimator or power-spectrum window.

The control also changes fixed-assignment random weights directly by the exact
formula above with a relative step of 0.001 for high-latitude donors and
compares changes of unnormalized receiving weight sums to the matrix. The
direct and matrix slopes must agree within 2 × 10⁻¹¹. This control leaves
the assigned redshifts and the catalogue pipeline untouched.
