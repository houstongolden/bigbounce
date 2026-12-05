# The ordered quadrupole also moves when the random catalog changes

Two independent reviewers correctly identified the shared-random shot-noise term. Both suggested that the quadrupole difference from swapping the local line-of-sight endpoint would be invariant to random density. We tested that second claim on the released northern low-latitude QSO split with tracer objects, weights, mesh and bins held fixed.

Each deterministic half kept 2,238,370 of 4,476,740 random points, with the same half shared by both data fields. The analytic shared-random shot-noise numerator rose by factors of **2.000007** and **1.999993**. The measured change in the raw cross monopole varied by bin. The raw AB−BA quadrupole shifted by up to **0.7805% of the full-random parent peak** in either half. These are deterministic catalog perturbations. They do not estimate the ensemble mean or covariance.

The half-catalog shifts have an exact cancellation. Let S_A and S_B be data weight sums, and use the normalized random measure R̃=R/Σw_R. Define U(X,Y)=Q₂(X,Y)−Q₂(Y,X). The ordering difference is

    U(D_A,D_B) − S_B U(D_A,R̃) − S_A U(R̃,D_B).

The quadratic term vanishes because U(R̃,R̃)=0. The ordering difference is therefore affine in R̃. Complementary halves recover the full ordering difference when averaged using their shares of the full random-weight sum. The measured reconstruction error was **1.37 × 10⁻¹²** of the full parent peak across the nine bins, below the prespecified 10⁻⁹ tolerance. This tests the realized random-field response separately from the additive white self-pair shot-noise numerator.

No LRG file or reserved realization was opened. The QSO control distinguishes the two estimator effects and does not test covariance estimation. A measured LRG–QSO response still requires the paired development catalogs and their own windows.

[Prespecified run and follow-up](fft-random-density-protocol.md) · [Numbers and weighted closure](fft-random-density-results.json) · [Simulation](fft_random_density.py)
