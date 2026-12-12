# What survives matching the incoming curvature and its slope?

**Recommendation for the [cubic paper](https://github.com/houstongolden/bigbounce/tree/7198aeb0a22228c76333c3e62c6cb852f2b0ba1c/papers/cubic-boundary-response).** Present 446.6 as a comparison between two preparations. At the restart, the full state already has a third harmonic of 0.00194846636 and the reset has zero. This initial gap is 99.9973% of the exit gap in the same normalization. That comparison alone cannot measure amplification through the bounce.

On the same reference field slice, keep the background and linear pair fixed. Also match the incoming curvature harmonic R and its derivative along the family of uniform-field slices. Removing the scalar second harmonic pair while compensating the cubic tensor pair then changes the outgoing R by about **+0.241 ppm** relative to the carried result. This is one specified perturbation of the incoming data. No upper bound over other preparations follows.

## Which terms carry the signal?

R = 9a₃ + 2AZ is the cubic coefficient of the normalized transverse Ricci contrast. The first term reads the third tensor harmonic. The other comes from the spatial metric in the measurement. Scalar dynamics can also feed a₃, so the split by exit term differs from the split by initial data.

| Change at the contracting reference slice | Exit 9a₃ | Exit 2AZ | Exit R |
|---|---:|---:|---:|
| Carry all | 0.00104166806 | 0.00091122419 | 0.00195289225 |
| Zero cubic third harmonic pair | 0.00000240393 | 0.00091122419 | 0.00091362812 |
| Zero second harmonic scalar pair | 0.00104159003 | 0.00000204710 | 0.00104363712 |
| Zero all higher data | 0.00000232590 | 0.00000204710 | 0.00000437299 |
| Zero scalar pair and match R and slope | 0.00195084563 | 0.00000204710 | 0.00195289272 |

With a common linear wave the scalar difference evolves homogeneously and the cubic difference is linear in it and the third tensor pair. Hence the middle two uncorrected removals sum to the carried plus fully reset outputs. Removing only the homogeneous and cubic fundamental states leaves this harmonic unchanged. Both identities are checked numerically. The compensated trial shifts the two exit terms substantially in opposite directions.

## Constructing the match

Use the archived cut φ = −0.020392528009241486 and exit φ = 0.0931431588607898. On each field slice the phase is normalized proper axial distance from the same reflection plane. The slope is dR/dφ at fixed normalized phase convention. This comparison does not match the full spatial geometry, the extrinsic curvature, or every clock prescription.

For candidate scalar data set a₃ = (R_target − 2AZ)/9. At zero cubic momentum compute the candidate slope. Its derivative with respect to the dimensionless cubic momentum is 9P_* /(volume × φ̇), which is nonzero here. Divide the desired slope correction by that derivative. Integrate the resulting 14-component state. Lapse and shift are recomputed from the constraints.

A second calculation evolves the difference directly. Below Z,u,α,ξ,R,p denote differences, u and p are scalar and cubic momenta per volume, A and v are the common linear amplitude and proper-time velocity, and K is the physical fundamental wave number. Eliminating a₃ gives

    Ṙ = 9p + v(4.5α − 7Z) + A(2Ż + 2.25ξ)
    ṗ = −FK²(R − 2AZ) − 1.5(2FZ + Gα)K²A + 0.75ξv − 3Hp.

Initialize R = Ṙ = 0. Take the change of Z to minus its carried value as the first basis vector, and the change of scalar momentum to minus its carried value as the second. The compensating tensor data are implicit in these initial conditions. The numerical map to exit values is

                            remove Z       remove P_Z
    ΔR                      1.12784e−10    3.57922e−10
    Δ(dR/dφ)               −7.38977e−09    8.84607e−08

With both removed the first row sums to 4.70706 × 10⁻¹⁰. With weights (1, −0.3151083142), the exit value instead cancels while its slope changes by roughly −3.52645 × 10⁻⁸. This increases the incoming scalar momentum by about 31.51%. Two fresh full integrations at the unrounded ratio give absolute exit value discrepancies below 7 × 10⁻¹⁵. Thus measuring the exit rate distinguishes this pair in the numerical model. The matrix entries depend on normalization. The calculation gives no detectability or interval-certified rank claim.

## Replay and limits

In the [replay environment](CLOCK-SPREAD.md), run

    python matched_curvature.py refined
    python matched_difference.py refined

[Full shots](matched_curvature.py) and [output](matched-curvature.txt) use DOP853 and Radau. [Difference equations](matched_difference.py) and [output](matched-difference.txt) share the reconstructed background and carried data but implement the difference dynamics separately. The full shots use a different dependent variable. Both methods use the same author and perturbative equations. A separate derivation, truncation control, physical preparation and independent replication remain open. Compare also the [vacuum control](NOVELTY.md).
