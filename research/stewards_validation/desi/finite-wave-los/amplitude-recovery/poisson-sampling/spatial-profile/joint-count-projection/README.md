# Counting noise in the joint monopole and first-point quadrupole fit

For the high-minus-low contrast on development mock1, adding all first-point quadrupole bins and their covariance with the monopole raises the **native pure-count SD from 54.104 to 54.136** fixed-response fNL units (0.060%). With matched support noise the joint SD is 55.517. This near agreement is a property of the fixed *joint fit's* local weights; it does not establish that the quadrupole is unimportant for other estimators or signal models.

| Spatial count profile | P0 variance | P2 variance | Twice P0–P2 covariance | Joint variance | Joint SD |
|---|---:|---:|---:|---:|---:|
| Native tracer | 2927.202 | 1.987 | +1.511 | 2930.699 | 54.136 |
| Selection support | 3078.343 | 2.054 | +1.768 | 3082.165 | 55.517 |

Entries in the first four numerical columns are in squared fit units. Both model profiles hold each region's scalar noise amplitude fixed. Replacing native by support increases joint SD by 1.381 units (2.55%). These are pure-count contributions conditional on the specified independent halves and joint score. They omit signal–noise coupling, cosmic variance, nonlinear fitting, density or response uncertainty, and full survey sampling. No total error bar or fitted sky contrast follows.

## Estimator and normalization

The field-level joint estimator uses nine monopole and nine quadrupole bins. Differentiate the archived training-mean model at f=−30 (low) and +70 (high) using its original diagonal weights and 64 training fields. The derivative g maps measured powers to fixed-response fNL units. A central difference of the actual bounded estimator verifies all 18 coordinates. The count model is independent, zero-signal noise in two halves. Each half has a spatial noise measure q proportional to squared object weights and total noise amplitude 2/N_eff. The fitted spatial mean uses the same normalized linear-weight support w for both noise models. We change only q between native tracer positions and the matched support.

Write b₀=1 and b₁,…,b₆ for the six distinct products of local unit line-of-sight components. Compute each b at its actual object position, then assign its contribution to the 96³ NGP grid. Define Tₐ as a real separation kernel formed from the signed Fourier modes, with each mode weighted by the corresponding fit derivative divided by its shell's mode count. The monopole weight enters T₀. The quadrupole adds −2.5 times its weight to T₀ and +7.5 times its weight times the corresponding unit wavevector dyad to T₁,…,T₆; off-diagonal dyads receive a further factor of two. These factors implement 5 times the second Legendre polynomial.

The archive's cross spectrum averages the two ways to assign the first-point line of sight to the independent halves. Its real site-pair kernel is therefore
$$K_{ij}=\tfrac12 \sum_a (b_{ia}+b_{ja})T_a(g_i-g_j).$$
For any normalized measure p let h_p(i)=Σⱼ pⱼ Kᵢⱼ and c=Σᵢwᵢh_w(i). Removing each half's fitted mean gives K′ᵢⱼ=Kᵢⱼ−h_w(i)−h_w(j)+c. Its projected shot variance is (2/N_eff)² Σᵢⱼqᵢqⱼ(K′ᵢⱼ)². The product of amplitudes follows because each independent half contributes one count covariance. No Gaussian fourth-moment assumption is required. The P0/P2 cross term is twice their covariance and can have either sign.

The implementation stores spatial mass, first dyad moments and second dyad products and contracts them with FFT convolutions; it never approximates distinct sight lines by their cell-center direction. For the raw K² term, each summed dyad pair (a,b) contributes one half the sum of the two expectations of TₐTᵦ weighted by bᵢₐbᵢᵦ and bᵢₐbⱼᵦ. Each h_p is affine in the local dyads; the same moments therefore suffice for every centering term. Arrays are float64. A dense independent oracle explicitly averages both complex Fourier endpoint orderings, including different sight lines at identical grid coordinates.

## Reproduce

Run `OPENBLAS_NUM_THREADS=1 python joint.py > result.json` after regenerating the two archived geometry files as described in the [parent study](../README.md). The optional `--tracer FILE` reads a local copy of the existing mock1 tracer FITS with the same SHA-256 guard. [Frozen protocol](protocol.md) · [Projection code](joint.py) · [Results](result.json).

A [separately implemented Poisson oracle](joint-half-oracle.py) draws 262,144 paired halves and computes both complex Fourier orderings directly. It measures 0.27721 against analytic variance 0.27395 (2.39 Monte Carlo standard errors). Reversing the mean-projection transpose gives 3.880 times the correct variance; taking the LOS from the assigned voxel gives 0.688 times. These adversarial failures check conventions independently of the large-grid contraction. [Oracle receipt](joint-half-oracle.json).

A complete replay from the checksum-verified local FITS took 10.56 seconds and peaked at 1,717,698,560 bytes of process RSS on the Pro. A separate run using extracted coordinates reproduced every scientific output exactly. The streaming tracer input SHA-256 is 8a0f3edba4a3f0f946217448b32fcd464ea9b177ac29c8d87bf510a53598d4c6.
