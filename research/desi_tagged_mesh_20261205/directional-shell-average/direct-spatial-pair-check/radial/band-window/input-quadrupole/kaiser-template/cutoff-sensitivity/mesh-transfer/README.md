# Paired mesh transfer of the DESI input cutoff result

[Protocol](kaiser-mesh-protocol.md) · [Result](kaiser-mesh-result.md) ·
[Raw mesh and contrast batches](kaiser-mesh.json) ·
[Input cutoff study](../README.md)

![Broadband DESI response and added-input increment across three meshes](desi-kaiser-mesh.png)

The fixed 9000 h⁻¹ Mpc box means the same physical output modes and
their centroids are available on all three grids. Each grid uses its
own TSC assignment/interlace phase geometry and compensated Fourier
weights. The 256³ axis Nyquist wavenumber is above the 0.080 h/Mpc
upper input cutoff. This changes the numerical treatment of the same
mask and template.

The paired control variates use the measured 96³ control expectations
for every fine-grid difference. Each coefficient is fit on the pilot
only. The archived low and tail responses are recovered from the same
96³ draws before using that pairing. The 256-minus-128 difference is
formed inside each matched validation batch. The equivalence threshold
is a conditional, prespecified tolerance referenced to this experiment.

## Replay

See the [first linear simulation archive](../../README.md) for the
catalogue and deterministic expected controls and the
[cutoff archive](../README.md) for the parent raw records. The
[Pro launcher](run-kaiser-mesh-transfer.sh) records the exact local
execution environment and pinned inputs. The full CLASS P(k) table
must be decompressed next to the original INI in the bound directory.

```bash
"$PYTHON" verify_kaiser_mesh.py kaiser-mesh.json ../../kaiser-window.json ../kaiser-cutoff.json
```

[Cross-monopole response](cross-monopole/README.md) measures input
anisotropy leakage into the observable used in the DESI cross fit.
