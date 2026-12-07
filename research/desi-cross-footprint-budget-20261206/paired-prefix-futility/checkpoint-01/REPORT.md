# First two completed DESI reliability pairs

The frozen 48-QSO/24-LRG challenger passed the three point gates in both complete two-footprint pairs. The third northern branch also passed. This checkpoint is interim. The predeclared all-pass rule requires 59 complete pairs to certify reliability, and the first valid failure ends the run.

| Trial | Footprint | First-shell SE ratio, limit 0.95 | Greatest shell SE ratio, limit 1.05 | Painting seconds, balanced → challenger |
| ---: | --- | ---: | ---: | ---: |
| 1 | NGC | 0.90173 | 0.93687 | 132.73 → 130.80 |
| 1 | SGC | 0.76706 | 0.97162 | 86.56 → 85.45 |
| 2 | NGC | 0.77238 | 0.97701 | 134.15 → 132.20 |
| 2 | SGC | 0.73337 | 0.92014 | 87.20 → 86.12 |
| 3 | NGC | 0.84031 | 0.84031 | 134.05 → 131.92 |

Every branch used one local MPI rank on the Pro and 80 fresh draw fingerprints. The independent calculation checked all nine shell ratios and all individual paint durations. The results are conditional on public DESI DR1 EZmock 1 and the frozen north-first timing protocol. Keep 32/32 as the independent-mock reference. The Air-held reserve stayed sealed. No RunPod jobs were used.

[Protocol](../PROTOCOL.md) · [DESI release documentation](https://data.desi.lbl.gov/doc/releases/dr1/#lss-mock-catalogs)
