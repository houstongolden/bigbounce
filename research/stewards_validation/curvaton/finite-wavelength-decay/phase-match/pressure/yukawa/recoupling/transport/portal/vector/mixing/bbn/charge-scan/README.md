# Joint likelihood across direct charges

Four additional direct charges, $2$, $3$, $4.5$ and $6.5$ in units of $10^{-10}e$, extend the [coupled nuclear-network benchmarks](../README.md). The network is recomputed at each charge and at all three baryon densities. It evolves the hidden bath, electromagnetic plasma and thermal neutrinos and then supplies the primordial helium mass fraction and both radiation components to CLASS. All four earlier network rows reproduce exactly at each density.

For each charge the fit uses the same public ACT, Planck, lensing and DESI DR1 BAO configuration as the earlier work. It optimizes cosmological parameters and calibration using its own local numerical response. New cases start at a cosmology interpolated between the already fitted hidden-bath endpoints in charge squared. Each reported value is recomputed from fresh CLASS spectra at that local optimum.

The reference for the charge-contour exercise is the zero-direct-charge case with the hidden radiation bath present. The levels 1 and 4 are diagnostic increases in chi-squared. We interpolate in charge squared only inside adjacent computed brackets. The CMB and abundance assumptions include a common neutrino temperature, fixed particle model and central nuclear reaction inputs. Calibrating coverage for the nonnegative charge parameter would require repeated data simulations or a separately justified likelihood-ratio construction. [Likelihood-ratio methods and boundary conditions](https://arxiv.org/abs/1007.1727)

## Measured grid

| Direct charge in units of 10⁻¹⁰ e | Joint Δχ² relative to zero charge | Effective radiation N_eff |
| ---: | ---: | ---: |
| 0.000 | 0.000 | 3.15203 |
| 1.356 | 0.131 | 3.15882 |
| 2.000 | 0.635 | 3.16690 |
| 3.000 | 1.262 | 3.18599 |
| 4.500 | 3.433 | 3.23091 |
| 6.500 | 8.349 | 3.32578 |
| 10.000 | 29.100 | 3.60996 |

The four previously fitted anchors moved by at most 0.107 in absolute chi-squared under a new local response. The largest exact readback correction relative to the local objective was 0.163.

![Direct-charge grid and separately evaluated diagnostic contour checks](likelihood.png)

[Measured grid and exact likelihood terms](fit.json) · [Contour calculations](comparison.json)

## New evaluations at the interpolated charges

| Target increase in χ² | Charge in units of 10⁻¹⁰ e | Increase from the new run |
| ---: | ---: | ---: |
| 1 | 2.617 | 1.056 |
| 4 | 4.798 | 3.928 |

Each check recomputed the reaction network at all three baryon densities, refit around the neighboring cosmologies and evaluated fresh exact spectra. Both increases are relative to the zero-direct-charge hidden bath fitted in that check. That reference moved by −0.131 in absolute χ² compared with the primary scan. Thus the tabulated charges locate the diagnostic levels to the precision tested here. [Direct check results](check-fit.json)

## Independent methods check

Claude Code used the signed-in first-party harness on the Pro and returned model identifier claude-opus-5-5. It reviewed the public method without fitted numbers and recommended recomputing the nuclear network and likelihood at the interpolated charges, testing optimizer restart sensitivity, and propagating nuclear-rate uncertainties before interpreting the curve as a confidence bound.

## Reproduce

1. Generate the network grid as in the [coupled BBN setup](../README.md), adding `--additional-charge 2e-10 3e-10 4.5e-10 6.5e-10` to each of the three runs.
2. With `joint_profile.py`, supply the same packages and acoustic-scale slice. Use `--scan-from bbn/joint-bbn-network.json`, `--coupled-bbn-grid bbn/charge-scan/omega-0.0215.json bbn/charge-scan/omega-0.02237.json bbn/charge-scan/omega-0.0245.json` and `--output bbn/charge-scan/fit.json`.
3. Run `python summarize_charge_scan.py bbn/charge-scan/fit.json --output bbn/charge-scan/comparison.json --figure bbn/charge-scan/likelihood.png`.
4. To repeat the direct evaluations, use `--scan-from bbn/charge-scan/fit.json`, the three saved `combined-omega-*.json` grid files, `--scan-charge 2.61713556129e-10 4.7975754257e-10` and `--output bbn/charge-scan/check-fit.json`. Pass `--checks bbn/charge-scan/check-fit.json` to the summarizer for the checked comparison and figure.

The data installation and pinned solver revisions are in the [joint likelihood provenance](../../joint-data-provenance.json) and [PRyMordial methods](../README.md). Calculation used the Pro CPU.
