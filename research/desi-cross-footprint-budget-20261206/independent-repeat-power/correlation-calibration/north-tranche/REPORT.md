# Forty public North paint banks on EZmock 1

The frozen allocation comparison finished all 40 North banks on the same public
EZmock 1 high-latitude North Galactic Cap catalogue. Shell 9 challenger/reference
sample SD was **1.00997**. Its 95% paired percentile bootstrap interval was
**[0.85008, 1.17992]**, which crosses the 1.05 planning benchmark. The prefix
correlation was **0.83277** with paired percentile interval **[0.69965, 0.91514]**.
The leave-one-pair-out SD ratio ranged from 0.98420 to 1.08608. Omitting a single
bank can move the point estimate across the benchmark.

For comparison the [South tranche](../public-tranche/REPORT.md) gave SD ratio
0.89394 with interval [0.75988, 1.05981] and prefix correlation 0.84008.
Both cap-specific intervals cross 1.05. These separate marginal intervals do not
test a difference between caps. Each result measures painter repeat variation
conditional on its fixed catalogue. Bootstrap coverage and transfer across
independent mocks remain open. The original 32/32 decision stands.

North used one Open MPI rank and one BLAS thread on the MacBook Pro. The forty
receipts sum to 7,878.26 seconds of bank runtime and 6,581.34 seconds of painting.
These are sums of per-bank measurements, distinct from calendar time across
machine sleep. The maximum recorded normalized closure residual was 1.09e-14.

[Reduction](reduction.json) contains all nine shells and the individual hashes.
The [independent verifier](verify_final.py) recomputed the prefixes and
statistics from the archived raw banks and checked 80 raw and receipt digests
and a combined lineage of 8,000 fingerprints. The archive contains only
frozen seeds 2026121301 through 2026121340, with each raw file and its receipt.
See the [protocol](PROTOCOL.md) for the public historical and South inputs
required to reproduce the full lineage check.
