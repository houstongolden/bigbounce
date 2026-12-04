# Finite random density in the observed quasar masks

We reweighted the observed DR1 v1.5 random catalogs by an injected cosine wave. For each of four footprints and three Cartesian modes, we measured the complex derivative of the normalized Fourier amplitude. Pooling index 1 with index 0 changed each of the twelve responses by at most 0.000814 in absolute amplitude. The largest change occurred for the x-directed 0.005 h/Mpc probe in the southern Galactic cap, low-latitude subset. The maximum per footprint was 0.00021045 (NGC low), 0.00023287 (NGC high), 0.00081310 (SGC low) and 0.00043284 (SGC high).

This checks finite sampling of three particular modes and a fixed injection. It supplies no inference about cosmological scatter or convergence of a full window or likelihood. Independent indices here sample the observed selection function. Mock universes are a different input.

From this directory run Python 3.11+ with NumPy and Astropy: `python measure.py ../observed-modes <existing-scratch-directory>`. Missing FITS files are fetched one at a time, checked against the release hashes and removed with their temporary directory. The measured counts, weights-derived responses, release URL and input digests are in results.json. The output is printed to stdout.
