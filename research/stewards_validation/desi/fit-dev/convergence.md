# Observed NGC low numerical window test

Every test convolves the same analytic theory through the observed low-latitude NGC window and compares P0 and P2 on the same nine measured bins (0.002–0.020 h/Mpc, firstpoint LOS). The supplied examples are a smooth zero-baryon BBKS matter transfer with linear Kaiser multipoles and its scale-dependent bias response shape proportional to 1/(k²T). Their amplitudes, bias and growth are chosen explicitly for numerical testing. No likelihood or uncertainty is involved.

Maximum absolute bin-by-bin changes relative to the reference prediction in each comparison:

| Single change | Kaiser P0 | Kaiser P2 | Bias response P0 | Bias response P2 |
|---|---:|---:|---:|---:|
| 96³ to 128³, fixed occupied q range | 0.0004% | 0.0047% | 0.0002% | 0.0267% |
| Extend occupied q ceiling 0.03281 to 0.04398 h/Mpc at 128³ | 3.5876% | 0.4224% | 0.8537% | 0.7607% |
| 2,048 to 4,096 logarithmic separation points, fixed limits | 0.0059% | 0.0060% | 0.0077% | 0.0147% |
| Double separation maximum to 40,000 Mpc/h at approximately fixed spacing | 0.0017% | 0.0023% | 0.0107% | 0.0331% |

The largest change is in the first Kaiser monopole bin at k=0.00316 h/Mpc. Extending the window-transform bandwidth matters at the percent level here. Both mesh resolutions have 434,257 window Fourier modes within the fixed occupied interval. Some shell-boundary modes trade bins through floating-point rounding. The 96³ window's final nominal Nyquist shell is empty and is excluded from both fixed-bandwidth calculations.

The single-rank run took 14.82 seconds and reached 3.33 GiB peak process RSS. The calculation tests one cap, one latitude subset, two analytic diagnostic templates and one verified random catalog. It does not establish convergence at higher q, a statistical tolerance, integral-constraint calibration, or a shift in fNL. Reproduce from fit-dev with `. ./build-env.sh` and `.venv/bin/python convergence.py`. The JSON contains all predicted bandpowers, comparison denominators via the reference arrays, signed differences, and input hashes. The NPY contains the refined geometric window.

To recreate the native reference/geometry inputs from a fresh checkout, rerun anisotropic_window.py following building.md and window-protocol.md first. The portable archives preserve the numerical arrays, while the native pypower objects are generated locally.
