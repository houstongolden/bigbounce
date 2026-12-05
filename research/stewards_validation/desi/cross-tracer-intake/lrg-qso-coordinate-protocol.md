# Coordinate-identity cross-check for the DESI white shot term

The mock-1 grouped native ID check produced a zero white numerator. Test the same public QSO and LRG files, redshift interval, caps and latitude bins without using any identifiers as geometrical keys. Group rows by exact binary64 (RA, DEC, Z) under the frozen comoving mapping. Include all four data/random combinations, preserve the FKP weights and account for multiplicity by multiplying the summed weights of each group. Compare the signed FKP sum to the earlier ID-tagged receipt and report exact-position contributions for equal and unequal IDs. Cross-check grouping with a constructed fixture containing coincident points with different IDs and repeated coordinates.

Do not approximate near-position pairs as co-located. This tests one exact equality convention on one development realization. It does not bound residual cross shot noise, approximate coordinate matching, or covariance.
