# Pairwise intake for DESI FFA development mock 1

The runner may use the checksum-pinned QSO development mock 1 as its own
control. A cross-tracer run requires a manifest that identifies the public
mock-1 LRG catalog and random file in each Galactic cap. Bind all bytes
before reading FITS, preserve the native 64-bit integer TARGETID, and use
0.8 < z < 1.1 and the existing Galactic latitude split.

Compare data against data and randoms against randoms. For each role,
count integer-ID matches with coincident stored RA, DEC and redshift,
the same RA and DEC with different redshift, and conflicting RA or DEC.
Keep their weighted sums separate. The weighted RMS comoving displacement
in the same-angle group uses the existing distance grid. Use exact stored
coordinate equality for the candidate white term. A raw ID match alone
does not establish release identity or common random-generation lineage,
and coordinate precision differences require resolution rather than
automatically declaring a white term. Report candidate coincidences in
one ordered cross spectrum before window normalization. Leave other
pair classes out of that white candidate.

The public QSO self-control must close to its independent sum of squared
weights after the same cuts. A small deterministic fixture must recognize
shuffled IDs above 2^53, finite radial offsets, an angular collision and
an unrelated ID. Reject duplicate and floating-point identities. Do not
infer the LRG–QSO effect from the control or access any reserved catalogs.
