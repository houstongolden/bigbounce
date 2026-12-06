# Where the southern DESI quasar placement response comes from

At the prespecified southern low-latitude shell `k = 0.007090285 h/Mpc`,
quasar random rows with **two or more original tiles accounted for 76.77%**
of the total response with **41.91% of the regional random weight**. The
one-tile contribution was 23.23%, below the prespecified 75% criterion.
The southern high-latitude comparison had a different distribution.
Its one-tile contribution was 104.53% of the signed total because the
three-or-more-tile contribution opposed the positive response.

![Two southern DESI panels show the quasar placement response for one, two, and three or more tiles, with native LRG and random-offset projections](qso-tile-attribution.png)

| Southern region | 1 tile | 2 tiles | 3+ tiles | Total |
|---|---:|---:|---:|---:|
| Low latitude, `k = 0.007090285` | −4.211 | −8.859 | −5.057 | −18.127 ± 0.002 |
| High latitude, `k = 0.005082926` | +8.701 | +3.224 | −3.602 | +8.323 ± 0.003 |

Responses are in percentage points of the native regional peak. Errors
are standard errors across eight paired placement draws. The low-latitude
projection onto the native LRG field was −0.014 points. The projection
onto the LRG native-minus-factorized random offset was −18.113 points.
The decomposition holds LRG placement fixed for the QSO contrast.

This is a development diagnostic on public DESI mock1, random index zero.
The tile groups describe where the response sits in that mock and combine
geometry, abundance, weight and a placement model learned from the same
realization. A survey radial integral constraint needs matched independent
randoms and a mock ensemble as in the [DESI calibration](https://arxiv.org/html/2604.05213v1#S3.SS3).
No survey likelihood or primordial non-Gaussianity constraint was fit.

## Reproduce

The [protocol](protocol.md) identifies the primary contrast. The
[inputs and wrapper](run.sh) bind the frozen native code, exact public
catalogue hashes, regional normalization and parent draw archive.
The [raw projections](result.json) and [summary](summary.json) cover
the two southern regions and all nine Fourier shells. [Verification](verification.json)
checks 32 target/region/draw cases and 288 shell values. The largest
all-row Fourier closure error was `1.02 × 10⁻¹²` relative to
the maximum toggle mode. The largest shell closure error was
`9.79 × 10⁻¹⁵` of the native peak. A single Pro CPU rank took
110.66 seconds and 1.40 GB peak resident memory.
