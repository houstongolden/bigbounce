# DESI physical-template input cutoff sensitivity

[Protocol](kaiser-cutoff-protocol.md) · [Result](kaiser-cutoff-result.md) ·
[Paired batch archive](kaiser-cutoff.json) · [Physical template](../README.md)

![Response and paired change as the input cutoff increases](desi-kaiser-cutoff.png)

The four added bands use the full CLASS power-spectrum table in the
parent archive, supplied in the original bytes as a gzip member. Each
new band is scaled by its integral of k²Pₘ relative to the original
0.002–0.020 h/Mpc integrated mass. The cumulative estimates use matching
catalogue pair draws across all bands and across both output projections.
The original calculation is archived locally. The protocol's use of
“published” refers to that archived baseline.

The technical check recomputes all archived baseline batches at the
registered output bin, with the parent run's exact control coefficients.
It also tests the oscillatory tail integrals against higher quadrature
order before selecting catalogue pairs. The statistical verifier
independently reconstructs the cumulative values and paired intervals
from the raw batches.

## Replay

Use the environment and verified development catalogue described in
the [parent protocol](../README.md) and the exact local setup recorded
in [the Pro launcher](run-kaiser-cutoff.sh). The calculation expects
the baseline JSON, template JSON, point-control receipts, and the
uncompressed CLASS table in the directory of bound inputs.

```bash
"$PYTHON" verify_kaiser_cutoff.py kaiser-cutoff.json ../kaiser-window.json
"$PYTHON" plot_kaiser_cutoff.py kaiser-cutoff.json ../kaiser-window.json desi-kaiser-cutoff.png 0.0335103216383
```

[Paired mesh transfer](mesh-transfer/README.md) compares the exact
cutoff calculation on 96, 128, and 256 cells per axis.
