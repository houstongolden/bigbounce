# What can one exit measurement identify?

A limitation of the [forward experiment](FORWARD.md) is the choice to set the fourth-order scalar pair at harmonic two to zero. Releasing this pair while keeping the specified area, scalar harmonics and initial curvature data fixed gives two different conclusions.

* A **shared** adjustment can reverse the individual gap slopes. Their difference survives.
* An **independent** adjustment can erase even the difference between the two output vectors at the selected exit. A second time can expose that cancellation.

These statements refer to coefficients through fifth order in the retained axial system. All comparisons below fix the incoming tensor phase and second-order prescription. K and E label only the fourth-harmonic kinetic and expansion choices at order four. The reference remains unchanged.

## Why a lower-order transfer predicts the new response

Use the curvature and scaled slope pair from Section V. Remove the common amplitude cubed. For alternative j minus reference, write the pair as G + σWⱼ through first order in σ, the squared amplitude. G is common to K and E. Let h be the initial fourth-order scalar warp and momentum at harmonic two. When h changes, adjust both fifth-order tensor data to keep the initial readout fixed.

At this order the response is affine, Wⱼ(h) = Wⱼ(0) + T h. One can compute the two columns of T **without evolving fifth-order data**. In the [archived equations](bigbounce-review.zip), subtract two fourth-order scalar evolutions with the same lower orders. Their sources cancel. The remaining mode-two equation equals the homogeneous difference of the second-order scalar equations at that wavenumber. The mode-four evolution is unaffected. In the fifth-order tensor equation, all terms involving only lower variables cancel as well.

In detail, denote the resulting differences in warp, lapse and shift divergence by z, l and j. For the common tensor amplitude A, canonical velocity v and physical wavenumber k, the two new source terms for tensor harmonic three are

    v(l − 2z)/2 + jA/4
    −3(2Fz + Gl) k²A/2 + 3jv/4.

Here G in the second line is the background gradient coefficient of the code, distinct from the leading gap vector. These are precisely the third-harmonic terms of tensor_feedback.tensor_sources, with the second line before conversion to canonical momentum units. In the curvature readout the new term is 9 times the tensor change plus 2Az, and likewise for the time derivative. Matching the initial curvature and derivative thus imposes the same tensor compensation in both calculations. Uniqueness of the linear evolution gives the stated transfer identity. This argument assumes the specific harmonic truncation and fixed background of the kit.

## Which scalar summary survives?

Let p be the dimensionless second-order scalar momentum of the alternative relative to the reference. The only scalar change at second order is this momentum, so G = T(0,p). For nonzero G the logarithmic slope of the gap is

    sⱼ = G·Wⱼ / ‖G‖².

Choosing h = (0, λp) adds λ to both s values. This is a change in a fourth-order coefficient. It leaves the second-order data unchanged. The pair of slopes has opposite signs only between −sᴋ and −sᴇ, excluding equality. There is no universal opposite-sign prediction without a restriction on this free datum.

| Phase in radians | Second order | sᴋ at zero h | sᴇ at zero h | sᴋ − sᴇ |
| --- | --- | ---: | ---: | ---: |
| 2.3 | Kinetic | +0.023491 | −0.002904 | +0.026395 |
| 2.3 | Expansion | +0.024894 | −0.006434 | +0.031328 |
| 0.61288012 | Kinetic | −0.099273 | −0.005004 | −0.094269 |
| 0.61288012 | Expansion | −0.037476 | +0.059597 | −0.097073 |

The **vector** difference Wᴋ − Wᴇ cancels any common h, including a warp change. This also protects the difference of logarithmic slopes for a fixed norm. If the two preparations may use separate h, the cancellation no longer follows. No claim is made at zeros of G. The earlier phase fractions describe the zero-h convention only.

## If the free pair differs, what data can distinguish K and E?

Leave E fixed and solve for the difference in the two free pairs by changing K. Stack the fifth-order target difference y = Wᴇ(0) − Wᴋ(0) and the two transfer columns at whichever events are included. Minimize ‖Th − y‖₂. All components have the scaling of Section V and equal weight. The minimum is the length of the projection of y onto the orthogonal complement of the columns. A vanishing residual indicates a degeneracy in the chosen measurements. Fitting h to a later target is intentional here. It tests identification and supplies no mechanism for generating h.

The exit alone admits an exact fit in the numerical linear system at both phases. The condition numbers in the chosen coordinates are about 1066 and 886, so recovering the inputs from noisy outputs could be difficult. We solved using the lower-order transfer, then checked the predicted cancellation by full fifth-order evolution, including a separate Radau integration. Initial scalar constraints and matched curvature data are rechecked after adjustment.

| Incoming phase | Exit plus original cut, condition number | Fraction of stacked difference left after joint fit |
| --- | ---: | ---: |
| 2.3 | 8.23 | 0.03343% |
| 0.61288012 | 13.89 | 0.43166% |

The original cut is at field −0.020392528 and the exit at 0.093143159. Both second-order prescriptions give the same fractions at the precision shown. At fixed phase the two fourth-harmonic choices differ only by one scalar momentum and its tensor compensation. Their difference therefore scales a single response vector. The residual fraction cancels this scale. The absolute residual still depends on the second-order choice.

These are distances in a four-component coefficient space. A perturbation to y smaller than the residual cannot close the gap if T is exact. A bound on both the omitted dynamics and the transfer error would be needed to extend that statement to nonzero amplitudes. With additional freedoms even this two-time distinction could disappear.

## A more discriminating second time

![Compared with the original cut, the fitted difference rises to a broad plateau at both phases, with different vertical scales.](sample-times.png)

Keep the exit fixed and refit the two coefficients at every candidate time. Maximize the residual **length**, without dividing by the signal size. We first tested the 255 interior nodes of a uniform 256-panel grid between the early event and exit. We then examined 1,401 field values from −0.022 through −0.008 at spacing 0.00001 around the region suggested by the first scan.

| Phase | Best local grid point | Residual relative to original cut | Fraction of local stacked difference left |
| --- | ---: | ---: | ---: |
| 2.3 | −0.01590 | 1.740× | 0.0562% |
| 0.61288012 | −0.01399 | 18.689× | 8.011% |

The denominators in the last two columns differ. The middle comparison uses the minimized residual at the original cut. The last column uses the unadjusted difference at the new pair of events. Radau checked the adjusted fifth-order trajectories at the DOP853-selected grid points. The maxima are broad. At −0.01590 the second wave still gives 18.656× in the scan. Use this shared point as a candidate for a held-out test. No continuous optimum is claimed.

At the second wave's grid maximum, the kinetic lower prescription requires an adjustment of about (−0.498, −0.323) in the code's fourth-order coordinates. These coefficients can be large against the initial data. We imposed no physical prior or size cap on h. The calculation asks how well the two models could agree with unrestricted adjustment in this truncated system. Neither field value describes a proposed telescope observation.

## Reproduction

Use the [forward setup](FORWARD.md#replay) with the [0aca88fc archive](bigbounce-review.zip). From this directory run the following after creating early-run and extracting the kit.

    for mode in free cancel scan refine
    do
      python -B forward_data.py early-run/bigbounce-review early-run "$mode" > "early-run/$mode.txt" || exit 1
    done

The [driver](forward_data.py) calls [the tests](free_response.py). These checks test numerical consistency within a shared implementation. External replication remains open.

- [Shared shifts](free-data.txt) give method, phase, lower and upper prescriptions, warp, λ, two leading components, two correction components, logarithmic slope and largest absolute component error against the lower-order prediction.
- [Cancellation](cancellation.txt) gives method, phase, lower prescription, fit, exit and stacked condition numbers, fitted warp and momentum, original stacked norm, residuals at cut and exit, relative stacked residual and maximum component discrepancy against prediction.
- [Global scan](sample-times.txt) and [fine grid](sample-fine.txt) summaries give phase, lower prescription, one-based sample index, field, original and best residuals, local target norm, gain, Radau residual norm and fitted pair. Fine grid lines prefixed with grid give phase, field, gain, residual fraction and fitted pair norm for the kinetic lower prescription. [Figure code](plot_times.py) reads this file.
