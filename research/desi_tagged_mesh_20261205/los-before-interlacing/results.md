# Apply line-of-sight weights before interlacing

The native FFT method first interlaces the unweighted fields and then
applies observer-relative line-of-sight weights on one real-space grid.
On the first released public mock pair, moving the FFT origin by whole
cells changed the raw quadrupole by 6.87e-5 even though both painted
densities agreed after circular relabeling to 2.8e-17. Removing just
the first field's cells crossing the box boundary reduced that difference
to 4.44e-16. This removal was a diagnostic.

The candidate applies the weights at each subgrid's physical coordinates
before combining the phase-aligned transforms. It reproduced the native
monopole and passed whole-cell and diagonal half-cell controls. Across
the original 647 public mock-1 draws, its 128³–96³ grid change was
+0.004561 percentage points with nominal 95% interval
[+0.002220, +0.006903]. The three fixed alternate origins all met the
±0.01-point tolerance using familywise intervals.

![Tagged-pair comparison](desi-weighted-interlace.png)

On the southern low-latitude region's 336,651 QSO and 780,248 LRG
random positions, the dense candidate passed the sparse reference and
two-wave closure tests. Four deterministic catalogue-level injections
changed the quadrupole by at most 7.49 parts per million of the native
peak across grids, orders and output bins.

![Masked-wave response](desi-dense-injection.png)

A separate synthetic Gaussian test used a response tensor for the sine
and cosine of four directions. The three prespecified cross-correlation
cases used 131,072 synthetic realizations each. Marginal 95% coverage
was 94.1%–95.0% and the two-parameter covariance matched its analytic
prediction within 0.68% in relative Frobenius norm.

![Synthetic recovery and coverage](desi-stochastic-recovery.png)

The public development scope is one mask, a fixed shell for the
647-draw comparison, and a finite directional injection basis.
A full isotropic and wide-angle window and held-out mock verification
remain open. The estimator and numerical results were checked locally by
Codex on a MacBook Pro. Codex/Astra independently checked the method and
covariance; first-party Claude Code Sonnet 5.5 checked the plane-wave
closure. All execution used local CPU.

## Reproduction

A reference environment uses Python 3.12.12 with NumPy 2.5.5, SciPy
1.18.1, Astropy 8.0.3, mpi4py 4.1.2, pmesh 0.1.58 at commit
da7b574ab930836fac2410394592d62f3f04a68d, and pypower 1.0.0.
Use a one-rank MPI setup. The released mock-1 intake manifest and the
native spectrum receipt must pass their embedded source-hash checks.

Use the pinned [BigBounce main checkout](https://github.com/Hubify-Projects/bigbounce/tree/41bdfdf0755ba359a3f391bfb1fe63324160edbe)
for the precision and lattice helpers and the pinned [stewards validation checkout](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7)
for the intake and FFT helpers. The [intake guide and receipts](https://github.com/houstongolden/bigbounce/tree/8f3321b5681581c2b9605762b5b3e25485d751a7/research/stewards_validation/desi/cross-tracer-intake)
describe the official DESI inputs. Place the two committed sidecars
alongside the verified released mock-1 FITS files before replay:

```bash
intake=/path/to/stewards-validation/research/stewards_validation/desi/cross-tracer-intake
cp "$intake/mock1-lrg-official.json" "$intake/lrg-qso-native-results.json" /path/to/verified/mock1/
```

Then run in a fresh output directory:

```bash
bash replay.sh /path/to/bigbounce-main /path/to/stewards-validation /path/to/verified/mock1 /path/to/output
```

The output includes five JSON receipts, including the released-pair wrap diagnostic. The SHA-256 entries in
[summary.json](summary.json) bind the archived results. Exact replay
byte equality was verified on the producing machine. Compare numerical
values and controls when moving across hardware and library versions.
The held-out catalogue roster and authenticated providers are outside
the replay bundle.
