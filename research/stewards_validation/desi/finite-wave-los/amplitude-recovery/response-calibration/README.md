# What happens to an amplitude of 100 when the quasar response changes?

For the synthetic tracer field, the power at fixed linear bias depends on the product of the primordial amplitude and quasar response. In the registered injection that product was 216.348935. We held the product and the tracer bias (2.241604 at effective redshift 1.491) fixed and changed only the response used to interpret it. [Frozen injection inputs](../input.json)

Fondi and colleagues derived a simulation-informed response for DESI-like quasar hosts. Their Eq. 2 gives the response as twice the collapse threshold times the difference between linear bias and assembly parameter p. We independently read their three public Figure 2 simulation tables at redshift 1.5, each containing 258 hosts, and averaged the assembly parameter (second column). Their figure explores replacing different fractions of the selection. The collapse threshold used here is 1.686. [Paper and selection procedure](https://arxiv.org/html/2602.12357v1) · [Released figure data](https://doi.org/10.5281/zenodo.18469267)

| Selection | Mean p used | Quasar response | Amplitude at the same product |
|---|---:|---:|---:|
| Registered injection | 1.60000 | 2.16349 | 100.00 |
| 14% replaced | 1.40663 | 2.81553 | 76.84 |
| 21% replaced | 1.40528 | 2.82008 | 76.72 |
| 34% replaced | 1.40738 | 2.81300 | 76.91 |

The three selection choices move the converted amplitude by less than 0.20 among themselves. Changing from the injection response to their values moves it by about 23. These numbers are an algebraic sensitivity check at fixed bias and fixed product. They do not include covariance with a fitted bias, spatially varying selection, posterior marginalization, or a recalculated survey likelihood. The three values share a simulation and overlapping selections; their range is not an uncertainty interval. A defensible latitude comparison needs evidence about how well the assumed response transfers to each selected population. The authors' measured DESI likelihood uses its own weighting and effective redshifts. None of its chain files were opened in this calculation.

Run `python3 quasar_response.py` with the Python standard library. It verifies both input hashes, opens only the three Figure 2 tables inside the public archive and emits their member hashes and full-precision values. [Code](quasar_response.py) · [Numerical receipt](result.json)
