# DESI cross-power likelihood intake

The target is the **LRG+QSO+LRG×QSO Fourier-space fit** in
[Rosado-Marín et al., arXiv:2604.05213v1](https://arxiv.org/html/2604.05213v1#S3).
Its data statement points to the generic Zenodo upload page. No exact
release containing the fitted data vector, window with radial and angular
integral constraints, and joint covariance was verified.

The [Chaussidon auto-power supplement](https://doi.org/10.5281/zenodo.15185404)
matched its published checksum. Despite its ZIP filename, the archive is a
gzip-compressed tar containing 61 figure text files and a README. It has
no separately identified cross-power likelihood or joint covariance bundle.
[Brown et al.'s supplement](https://zenodo.org/records/20751024) belongs to its
configuration-space two-point analysis. DESI's [DR1 full-shape and BAO likelihood
release](https://data.desi.lbl.gov/doc/releases/dr1/vac/full-shape-bao-clustering/)
contains a separate key-project likelihood. The [acquisition receipt](public-intake-receipt.json)
records the inspected material.

## Expected review packet

Use JSON and SHA-256 over the exact file bytes. A separate custodian supplies the
approved manifest digest. The custody protocol, release authentication and
authorization to open held-out observations precede this validator. The
validator checks consistency and hashes. It does not authenticate the publisher
or establish that stated window corrections were actually calculated.

The `packet.json` keys are:

- `schema`: `hubify-desi-cross-likelihood/v1`
- `paper`: `2604.05213v1`
- `case`: `LRG+QSO+LRGxQSO`
- `kind`: `public-cross-power-release`, or `synthetic` with the explicit CLI flag
- `observable`: `Fourier-space power-spectrum`
- `k_units`: `h/Mpc`
- `power_units`: `(Mpc/h)^3`
- `source`: canonical HTTPS release URL for a release packet
- `sha256`: exact byte digests keyed by `data`, `window`, `theory`, `covariance`, and, for a release, `fit_basis`

Each ordered bin label has `channel`, `lo` (inclusive), and `hi` (exclusive).

| File | Required content |
|---|---|
| `data.json` | `bins` and `values` in the fitted order, containing LRG monopole, QSO monopole and quadrupole, and LRG×QSO monopole. |
| `window.json` | `output_bins`, `input_bins`, and the final corrected rectangular `matrix`, with `corrections` recorded as `["RIC","AIC"]`. |
| `theory.json` | Independent `bins` labels, `baseline`, `shifted`, target derivative `signal`, `nuisance_names`, and derivative-column matrix `nuisances`, all in the unconvolved model basis. |
| `covariance.json` | Independent `rows` and `columns`, a symmetric positive definite `matrix`, and `kind`. Supply `mock_count` for `unscaled-ezmock-sample`. Use `already-effective` for a covariance with the paper precision scaling applied. |

For a release, provide a separately sourced `fit_basis.json` containing the
author likelihood's exact `fitted_bins` and the ordered `nuisance_names`.
The 110 fitted measurements are inferred from the reported degrees of freedom
and eight model parameters. The LRG auto, QSO auto and LRG×QSO groups contribute
26, 58 and 26 measurements, respectively. The verifier requires two linear biases,
two velocity dispersions and three shot-noise terms in the standardized roster.

The published likelihood retains the LRG-auto to LRG×QSO covariance block.
Its auto-QSO mock ensemble is separate, so auto-QSO cross-covariances with
the other samples are omitted. The fixture rejects a full independence
approximation even if its matrix is positive definite.

For an unscaled mock covariance, the intake implements the paper's Hartlap
and Percival convention once, based on the supplied fitted dimension and
parameter count. It reproduces the published rounded extended-case factors
of 0.81 and 1.19. The projected fixed-covariance shift uses the signed
truth-minus-baseline discrepancy. The resulting forecast is scoped to its
input packet and model, with simulation calibration and a full constrained
refit required for inference.

### Verification

Run `python test_check_packet.py` with NumPy available. Tests exercise the
CLI on a known injection, swapped equally sized covariance and model axes,
missing angular correction, incompatible covariance blocks, modified bytes,
and unscaled versus effective covariance modes. The fixture is synthetic.

Run the verified inputs with:

```text
python check_packet.py PATH --approved-sha256 CUSTODIAN_DIGEST \
  --profile-calculator ../profile_bias.py
```

The calculator digest is pinned to the audited source accompanying the
[author insert](../note.pdf). If the owning custodian has only a blinded
commitment, leave the packet unopened and retain the commitment separately.
