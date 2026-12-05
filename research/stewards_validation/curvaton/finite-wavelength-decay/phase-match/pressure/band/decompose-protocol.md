# Which stage carries the acoustic-envelope curvature?

Use the two original endpoints and the previously selected maximum interior departure. Retain the original background, handoff at turn 200, averaged pressure, tolerance of 10⁻⁸ and readout at H/Γ = 0.02.

Evaluate four nested traces. The full trace uses the inherited complex field state at each wave number. Normalize that state's Euclidean norm to the low endpoint while keeping its direction, then repeat with the entire inherited state fixed to the low endpoint. Finally fix the mass-ramp output to the low endpoint and vary the wave number only during subsequent evolution.

Evaluate each trace against its own log-amplitude chord. The successive differences attribute contributions to the inherited norm, the inherited state direction and the explicit wave number in the mass ramp. The final residual measures subsequent evolution with the fixed input. This attribution is ordered and conditional. Interaction effects may be assigned differently by reordering the interventions. The norm uses the state variables in the inherited-mode solver. These are transfer diagnostics for a single decay closure.

Require agreement with all three archived baseline amplitudes at relative tolerance 10⁻⁷. Check linear norm rescaling at that tolerance and check that a common phase rotation of the prepared state preserves the envelope to 3 × 10⁻⁵ relative. Require both the anchor trace and the decomposition sum to close.
