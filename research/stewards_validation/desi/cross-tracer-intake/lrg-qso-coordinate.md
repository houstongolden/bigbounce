# Exact-coordinate audit of the DESI cross shot-noise term

The earlier mock-1 intake identified no shared LRG and QSO object IDs at the same three-dimensional position. A second pass now uses the exact released (RA, DEC, Z) tuple as the key. It finds **zero coincident pairs in every data/data, data/random, random/data and random/random comparison, in all four Galactic regions**. No pair was missed by requiring equal IDs. The exact-coordinate white cross numerator is zero in the verified files. [Registered protocol](lrg-qso-coordinate-protocol.md) · [Numerical receipt](lrg-qso-coordinate-results.json)

The calculation groups duplicate coordinate tuples before matching tracers. For each common tuple it multiplies the sums of the two catalogs' FKP weights, allowing all pairs at a repeated coordinate to enter. A constructed fixture checks this bookkeeping with three co-located pairs, only one sharing an ID. Data/random terms enter with a negative factor and random/random with the product of the two positive random normalizations. All coordinate grouping operates on binary64 values read from the pinned FITS data. The source receipts and release identities are revalidated at run time.

The result concerns exact equality of coordinates, this distance convention, and the single released development realization. It does not estimate a residual cross shot-noise parameter or prove independence of the fields. The [finite radial term](lrg-qso-native.md#the-tagged-random-pairs-have-finite-separation) remains distinct.

Run `python lrg_qso_coordinate.py CATALOG_DIRECTORY mock1-lrg-official.json lrg-qso-coordinate-results.json` in the [pinned environment](lrg-qso-native.md#replay). Two Pro CPU runs gave byte-identical results without RunPod.
