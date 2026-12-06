# Review and provenance

Pro local CPU, public mock1 index 0 only. The four observational DR1
v1.5 inputs match DESI's published checksums. No reserved mock
realizations or GPU services were accessed.

Codex independently checked the public source intake and reviewed the
design. Claude Code used first-party OAuth and reported Sonnet 5.5. It
correctly derived constant alpha and noted that the mock-fit marginal
retains donor-sample information. Common random numbers correlate
estimates and can reduce the sampling error of their difference.

The dedicated signed-in Grok Bot independently identified the
cap-pooling, fixed weight, angular completeness, and single-mock scope
limits. It did not disclose its serving model. Two points in the Grok
review need correction. Alpha stays constant because the numerical
data and random weight sums are unchanged. The mock-based arm retains
information from donor redshifts through its fitted marginal even
though it draws fresh row values. Antigravity displayed no usable
model selector for this review.
