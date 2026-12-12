# Review packet · Directional bounds through constraint crossing

[Read the twelve-page manuscript](direction.pdf) · [Download LaTeX and figures](direction-source.tar.gz) · [Source](direction.tex) · [Hashes](direction.sha256)

**Decision proposed for the axial paper.** Use the two-direction reduction and the interval result as the main extension. Keep the clock comparison as a separate question about measurements. The finite-gain experiment explains why neither instantaneous speed nor a large singular value is a primordial spectrum. Resolve overlap before treating this as a separate publication. Both earlier frozen drafts remain unchanged.

## What a referee should try to break

1. Rebuild the oblique action without the project's projected matrices. An omitted shift term or an incorrect derivative of the moving frame could change the angular cancellation. See [angular proof and negative control](ANGLE.md).
2. Repeat the [interval calculation](ANGLE-CERTIFICATE.md) from the differential equations. Both implementations currently share background assumptions. The claim is confined to a bracket of positive-shear seeds and the two field surfaces.
3. Test the [joint inverse](CANONICAL.md) at a constraint zero. Separately challenge the norm equivalence in the [energy estimate](UNIFORM.md). A uniform constant in that norm can still be large.
4. Specify an incoming state and an observable before interpreting [finite gain](FINITE-GAIN.md). Check the tensor light cone relative to the matter sector before inferring physical viability.

## Prior literature and scope

* [Pereira, Pitrou and Uzan, Sec. IV](https://arxiv.org/pdf/0707.0736#page=19) and [Agullo, Olmedo and Sreenath, physical Hamiltonian](https://arxiv.org/pdf/2003.08428#page=11) already address coupled Bianchi I perturbations and Hamiltonian evolution. Neither concept is a priority claim here.
* [Mironov and Shtennikova, Fig. 3 and conclusion](https://arxiv.org/pdf/2305.19171#page=8) report an instability induced by small anisotropy in their Horndeski example. The novel element to investigate is the affine identity for this specific normalized angular matrix and its use for continuous certification. A targeted search does not prove novelty.
* [Mironov, Rubakov and Volkova](https://arxiv.org/pdf/1807.08361#page=12) discuss regular gamma crossing and a related pair of zeros. The directional ordering and common interval require the present hypotheses.
* [Ilyas et al., v2](https://arxiv.org/pdf/2002.08269v2#page=6) and [Cai, Easson and Brandenberger](https://arxiv.org/pdf/1206.2382#page=4) differ in sign. This reconstruction adopts the positive sign. The earlier simulations and definitive journal typography have not been established here.

## Build and verify

From this directory with pdfLaTeX and Python/NumPy available, choose a fresh build directory.

    python -B direction_verify.py
    shasum -a 256 -c direction.sha256
    mkdir direction-build
    tar xzf direction-source.tar.gz -C direction-build
    cd direction-build
    SOURCE_DATE_EPOCH=1797062400 FORCE_SOURCE_DATE=1 pdflatex -interaction=nonstopmode -halt-on-error direction.tex
    cmp direction.pdf ../direction.pdf

The clean extraction reproduced the PDF byte for byte on the Pro. Other TeX environments may differ. The archive contains the four inputs required for typesetting. The linked reproduction archive in the manuscript pins the scientific programs and receipts separately. [Packaging](direction_package.py) and [table check](direction_verify.py) are included.

**LaTeX audit passed.** Twelve rendered pages reviewed, three figures and one table. Zero compilation errors, undefined references, overfull boxes, table overflows, raw path warnings or date overflow risks. All twelve distinct linked destinations returned HTTP 200. A first-run outline file notice has no unresolved cross-reference. The numerical table matches the four source rows at displayed precision.

## Response to the first model review

Claude Code Sonnet 5.5 reviewed the draft before Appendix A. It checked the angular cancellation and joint determinant, and requested a derivation of the input matrices, the background equations, a definition of density and a precise lower frequency threshold. The revision supplies these, separates the fixed correction from shear calibration and labels the mixed example numerical. The [Euler–Lagrange check](direction_variation.py) differentiates the minisuperspace action at arbitrary H and gamma. Run it with Python and SymPy, assertions enabled.

The review conflated the sign of the matter profile g with the sign of the curvature correction f. The source comparison on page 1 concerns g. The determinant factor is retained with the explicit half-Hessian convention. The two interval receipts remain in the pinned archive. This model critique did not verify the revision or independently reproduce either interval implementation. A fresh external assessment is still needed.

## Response to the second model review

Claude Code Sonnet 5.5 examined the seven-page draft. Its checks supported the angular cancellation, the homogeneous reduction, the leading energy cancellation and the convexity argument. It did not independently verify the interval code. Appendix B now gives the gauge conditions, frame terms, lapse contribution and odd polarization argument. The frequency threshold and fixed norm are explicit. Appendix C links a separate [coefficient study](REGION.md) with the corner tests, the negative witnesses and the failed exploratory bound. The two numerical implementations use the same inputs and equations. The new appendices still need independent scrutiny, including the derivation from the unreduced action. Neither model review counts as peer review.

## Constraint replay after the second review

[Four constraints from the spatial metric](ADM-CHECK.md) compares the quadratic action variations with the local equations, including the odd mode and pure spatial displacements.

[Proper-time reproduction](PROPER-REPLAY.md) checks all 12 displayed gains and the 84 underlying comparisons.

[Odd polarization](ODD.md) gives the full lower-order equation and a shifted energy estimate for all nonzero frequencies. The reported interval bound applies only to that norm and polarization.

Appendix D compares the Einstein-scalar limit with [Eq. B.23](https://arxiv.org/pdf/0707.4179#page=22). The frequency and related shift have prior art. The interval application still needs a wider priority search and independent replication.

[Second interval enclosure](ODD.md#second-enclosure-and-transient-growth) adds a transient-growth check on every forward subinterval. The PDF retains the conservative Arb endpoint bounds.

Appendix E gives the [unshifted velocity estimate](ODD-METRIC.md) and the failure of uniform amplification control in a fixed metric-and-rate norm without gradients. The Claude text critique covered the argument and code excerpt. External replication remains open.

[Even-sector crossing](EVEN-CROSSING.md) identifies data lost by a metric snapshot at D = 0 and proposes an all-frequency constrained estimate. Appendix F now includes the extension and the [162 numerical comparisons](AUGMENTED.md). Claude Code Sonnet 5.5 checked the proposed extension by hand from the supplied equations. Its review led to explicit frequency thresholds, a constraint-surface qualification and a direct account of spatial derivatives.
