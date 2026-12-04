# A3M manuscript revision for author review

[Read the 14-page candidate PDF](a3m-review.pdf). The new benchmark begins in Section VI A on page 7. Page 8 contains the amplitude test, decay-rate sensitivity, physical pivot and initial shear requirement. [Candidate LaTeX](a3m-review.tex) · [Published base version v3M.1.2](https://bigbounce.hubify.app/papers/a3_multichannel_arxiv_v3M.1.2.pdf)

## What the proposed revision establishes

The prior paper showed that a curvaton can dilute the intrinsic adiabatic bispectrum. The proposed addition tests the absolute normalization in the same specified history. A low-density, slightly tilted contraction can match the observed scalar amplitude and satisfy the reference tensor limit under the assumed transfers. A high-density dust example leads outside linear theory before a scalar-only damping proposal could be interpreted. The history matching the observed pivot also requires 115.94 e-folds of uninterrupted quasi-dust contraction if the pivot is initialized 100 times inside the Hubble radius. For unsourced homogeneous shear to remain below one percent at the chosen pre-bounce slice, the initial shear fraction would have to be below 3.17 × 10⁻¹⁵⁴. The article leaves open how the assumed homogeneous history arises from a stable coupled action. None of these calculations constitutes a measurement of the critical density or a prior probability for the initial shear. [Transfer and mass onset](../vector-source/mass-onset.md) · [Physical pivot](../quasi-dust/thermal-pivot.md) · [Shear calculation](../quasi-dust/contraction-shear.md)

![Computed tensor ratio and local conversion bispectrum for three initial curvaton fields and three decay rates](decay-sensitivity.png)

The reference curve has initial field 0.02 in reduced Planck units. Three of the nine examples exceed the reference tensor bound. Connecting lines guide the eye between the computed points. [Underlying values](decay-sensitivity.csv) · [Figure source](plot_decay_sensitivity.py)

## Referee checks and revisions

| Review on Pro | Change made to the paper |
|---|---|
| First-party Claude Code, Opus 5.5, independently recomputed the tensor normalization, density, conversion-only bispectrum and formal gain requirements. It flagged the high-density example as already nonlinear. | Explicitly state the formal field RMS and tensor power there. Restrict the smooth-onset response to perturbative initial data. |
| The reviewer asked which background and decay parameters were chosen. | Specify the flat initialization slice and radiation density. Include the dependence on halving and doubling the decay rate. The nine-case calculation varies both homogeneous field amplitude and decay rate. Continuous decay has a time-dependent energy fraction. Its reference sudden-decay fraction 0.60 refers to an undecayed background. [Nine cases](decay-sensitivity.csv) · [Calculation](decay_sensitivity.py) |
| The reviewer challenged the arbitrary dimensionless pivot used in the initial draft and the unqualified application of a CMB bound. | Solve for the physical pivot with an explicit thermal transition, evolving the residual canonical momentum into radiation. State the transfer and observational spectrum assumptions. Use the conditional Bianchi-I calculation to expose the extra initial-condition requirement. |
| The reviewer challenged the non-Gaussianity interpretation. A separate Codex check examined the final section against the numerical evidence. | Identify −0.329 as the local conversion term from the decay derivatives. Specify what is matched at thermalization, where the homogeneous initial H=m holds, how tensors are continued, and which table entry uses sudden decay. |

## Provenance and render check

The source of the served paper is in the Hubify-Projects repository. The base LaTeX SHA-256 is `993c7eb29255bc92b8cfd0ae5b3a15d1e8d957660ec83ed2d4bcac9a5323dd8c`. Its 478,392-byte PDF matched the public version byte-for-byte, SHA-256 `205db079af716e4bf0f6d07ecebfa682cee44b391110c81db0ce70ae8979ec3d`. The research checkout contains an older manuscript. This candidate uses the verified public source. [Pinned base LaTeX](https://github.com/Hubify-Projects/bigbounce/blob/439a3b5252afa09a2cf776a15c77a23a06b49c29/research/track_a3_multichannel/paper/main.tex)

The candidate source SHA-256 is `501670f7b563b500414ce07ad22efdf650922ca6c73984b30c6f11bcc8f33601`. Two pdfLaTeX passes with shell escape disabled produced 14 pages, zero undefined references or citations, zero overfull boxes and zero LaTeX errors. We rendered all pages and inspected the revised section, figures and tables. The candidate PDF SHA-256 is `ca42ac575ddfd69057beed716f1b6bdee90a341500f23467093b71ebd31e7235`. The draft label, date and AI disclosure distinguish the proposed addition from the released work. Author and external scientific review remain outstanding.
