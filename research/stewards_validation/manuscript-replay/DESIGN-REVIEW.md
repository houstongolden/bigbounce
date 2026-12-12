# What survives a stronger two-time comparison?

**Publication decision.** Keep the [three-time study](PAIRS.md) as a reproducibility and sensitivity companion to the cubic draft. The main scientific question is which initial data an output can distinguish. No physical instrument, justified input radius or observational time schedule has been identified. Do not lead a paper with the 25.58 ratio.

## Two challenges

1. **A phase-dependent input budget.** The earlier cap was measured in units of the initial kinetic difference between hypotheses. That difference varies by a factor of 77.98 across the 32 waves. A fixed multiplier gives very different absolute freedoms. We now hold the Euclidean radius of the harmonic-two area and kinetic change fixed across all phases. This removes dependence of the radius on the comparison signal. The choice of coordinates still matters.
2. **A stronger competitor.** Keep equal thirds for the three-time design. Grant each pair the best allocation of a unit weight budget, including all the weight on a single event. Choose the best pair after seeing the wave. This favors the two-time competitor. A weight represents an allocation in a quadratic objective. No exposure time or noise distribution has been calibrated.

| Absolute radius | Three-time wins, original 16 | Wins, second 16 | Median ratio, second 16 |
| --- | ---: | ---: | ---: |
| 0.000001 | 0 | 0 | 0.591 |
| 0.00001 | 0 | 0 | 0.591 |
| 0.0001 | 0 | 0 | 0.631 |
| 0.001 | 0 | 0 | 0.872 |
| 0.01 | 2 | 3 | 0.914 |
| 0.1 | 13 | 12 | 25.099 |
| 1 | 16 | 16 | 25.581 |
| Unlimited | 16 | 16 | 25.581 |

These are retrospective comparisons of two deterministic grids. At radius 0.01 reweighting reduces the three-time win count from seven to five across both grids. At radius 0.1 the large median coexists with seven losses. With unrestricted adjustment, equal thirds still beat every reweighted pair on all 32 grid points. This is a statement about a truncated model and a particular norm. There is no basis here to prefer a radius of 0.1 to 0.001.

## Verification of the pair optimization

For the two component residual vectors at events i and j, let a(x) and b(x) be their squared lengths. With the same feasible ball for every weight, set

    f(w) = min_x [w a(x) + (1−w)b(x)].

For any optimizer x at w, f(w) is a lower bound on the best pair score and max(a(x),b(x)) an upper bound. The latter follows by testing x at every other weight. We test endpoints and otherwise solve a(x) = b(x) by bisection with interpolation. Equality closes the bracket. An endpoint is sufficient if its assigned event already has the larger residual there. For each wave we maximize both bounds over pairs and require the comparison with equal thirds to agree at both bounds. The largest relative spread of the square-root bounds was below 1.5 × 10⁻¹² in floating point. This measures optimization consistency conditional on the input matrices.

The [previous transfer](HELDOUT.md) is stored as s T B⁻¹. For an absolute radius r, using a normalized cap r/s is algebraically identical to fitting T with ‖Bh‖ ≤ r. We recompute s from the initial conditions alone. The fitted score uses the square root of the weighted sum, consistently with the earlier RMS convention.

## Targeted internal review and response

On December 11 Pro Claude Code Sonnet 5.5 reviewed the public notes and code at 34bdab76 in a text-only pass. Codex checked the objections. This was neither an independent implementation nor a human referee report.

- **Accepted.** The shared momentum shift moves the individual logarithmic slopes. The meaningful comparison at fixed lower conditions is their difference under common shifts. Orthogonal projection removes the shift parallel to the leading gap only. A free warp need not be parallel.
- **Qualified.** Two unknowns and two outputs allow exact cancellation only when the target lies in the column space. The measured conditioning and the second-event residual carry more information than dimension counting.
- **Accepted.** The relative cap needs an independent scale, and wave selection and dependence limit generalization. The table above tests fixed radii, without promoting any of them to physical priors.
- **Open.** Large fitted coefficients and small residuals motivate a finite-amplitude check. A coefficient magnitude alone does not prove breakdown without specifying amplitude and the remainder. Under the assumed odd tensor hierarchy, after factoring out amplitude cubed the next omitted odd term is seventh order, or order σ² in the scaled pair. That term can give order σ contamination in a finite-difference estimate of the derivative. The full dynamics must justify the hierarchy and control this contamination.

## Prior art and next falsification

[Dette and Titoff, Theorem 2.1](https://arxiv.org/pdf/0908.1912#page=5) connect the T-optimal discrimination criterion to uniform approximation. [Skanda and Lebiedz](https://arxiv.org/abs/1101.3663) study robust discrimination of dynamical systems with uncertain parameters and optimized measurement times. The present calculation applies related ideas to a finite set of paired outputs. Neither the general objective nor optimizing sampling times is a sufficient novelty claim. This limited literature check cannot certify priority.

A stronger test would compute scaled differences at multiple decreasing amplitudes using an independent higher-order or nonlinear evolution. Freeze the fitted data before that evolution and check whether the projected residual converges faster than the differences used to rank the designs. Evaluating the same fifth-order polynomial at smaller amplitudes cannot answer that question.

**New [seventh-order challenge](SEVENTH.md).** The frozen exit cancellation fails at the next order in four tests. Two additional free initial coefficients restore it at one time. The two-time seventh-order residual depends on holding the initial sixth-order fourth harmonic fixed. [Releasing it](MODES.md) nearly cancels that coefficient at both times. The fifth-order mismatch survives. [Matching area and kinetic ratio](MATCHING.md) fixes the free scalar pairs. Controlling the incoming fundamental then matters in all four tests. This is a differential series calculation. The nonlinear remainder and physical preparation remain open.

**[Geometric preparation](GEOMETRIC.md).** Matching incoming log strain and shear in all three retained harmonics removes the later fit freedom in four cases. The fifth-order residual increases by factors of about 250 and 3,895. A separate phase near 2.15188 radians makes the initial slope equation incompatible in this family. This is a conditional limitation of the matching prescription. The [six-background check](PHASE-FAMILY.md) derives the compatibility criterion and shows that the failure occurs on the incoming slice alone. Keep this in the supplement. The [propagation control](PROPAGATION.md) finds a sign change in the exit slope ratio when the wave direction follows the matching failure. It disappears at fixed direction on the sampled backgrounds.

## Reproduce

Follow the [all-pairs setup](PAIRS.md#replay). The numerical comparison reuses the two saved response grids.

    python -B forward_data.py early-run/bigbounce-review early-run heldout scales > early-scales.txt
    python -B weighted_pairs.py

[Initial scales](early-scales.txt) · [Optimization code](weighted_pairs.py) · [Full results](weighted-results.txt). The first block repeats the relative caps. The absolute block uses a fixed radius. Each row compares equal thirds with the strongest reweighted pair and gives the equal-weight win count for reference.
