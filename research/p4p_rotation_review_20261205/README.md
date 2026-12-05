# P4′ rotation disagreement and physical sensitivity

The **observed-label dipole result is unchanged**. The in-domain rotation
experiment shows classifier instability. Its conversion to a 1.63% physical
sensitivity floor requires a separate bound on the error rates of the
released view. Even the 180° comparison does not supply that bound by itself.

## What the computation establishes

We independently reconstructed the labels from the [pinned probability array](https://github.com/Hubify-Projects/bigbounce/blob/69e00802167160645a73d6e4f0b096695a1c79fb/pipelines/p4prime_chirality_test/row16_indomain_d180_2026_09_22/indomain_probs.npz).
Among 40,000 sampled galaxies, 12,655 were labelled spiral at both 0° and 180°.
Of these, 43.872% received opposite handedness labels. The recorded
high-confidence result, measured on a different subset, is 34.01%.

On the fixed subset where all four views were labelled spiral, **at least
28.426% of the 40,976 labels disagree with any assignment of invariant truth**, assuming
each galaxy has one invariant binary handedness. This finite-sample lower
bound is sharp. Assign each of the 10,244 galaxies its majority label across
the four views and the resulting 11,648 errors attain the bound. This
calculation makes no assumption about which view is more accurate. Two
independent executions of the [replay](audit_rotation.py) produced the same
[receipt](rotation-audit.json).

## Why the physical conversion remains open

Write $e_0$ and $e_\theta$ for the two error rates, measured on the same
subset where both views receive spiral labels. Let $d$ be their disagreement
rate and $b$ the probability both labels are wrong. Then
$e_0+e_\theta=d+2b$. The paired average is at least $d/2$.
On a binary label pair that disagrees, exactly one prediction is wrong. On an
agreeing pair, either both are correct or both are wrong.

Assign each galaxy its released label as its invariant truth. All the
measured disagreements and the exact horizontal-reflection swap remain
possible, but $e_0=0$. The same construction works at 180°. An assumption
that $e_\theta\le e_0$ would imply $e_0\ge d/2$. Equal orientation errors
would suffice, and rotation disagreement alone cannot establish their
equality or inequality. Agreement with an earlier forward pass checks
inference reproduction. It does not establish ground truth.

Even with a released-view error estimate, a physical amplitude conversion
requires the class-conditional response. In a homogeneous binary model its
multiplicative factor is $1-e_{\rm CW}-e_{\rm CCW}$, with an additive
offset if the rates differ. If the error rates or selection depend on sky
position, a single factor may not describe the dipole estimator. The next
validation should use in-domain references at the released orientation,
measure error and abstention separately by handedness and sky region, and
pass simulated physical dipoles through the same selection and estimator.

## Independent review and adjudication

[Exact manuscript](https://bigbounce.hubify.app/papers/paper4prime_chirality_test_v4P.0.12.pdf)
v4P.0.12, pp. 9 and 11–12, contains the disputed inference.
[Claude Code input receipt](pdf-review-receipt.json) identifies the reviewed
page images and release digest. The Pro Grok Bot signed-in surface received
the algebraic premises only. Its underlying model was undisclosed.

| Finding | Adjudication |
| --- | --- |
| Claude Code: disagreement bounds the sum of the errors, not the released-view error | Verified by the binary indicator identity and the finite counterexample in the replay. |
| Claude Code: rotation non-equivariance means marginal errors differ | Unsupported. Non-equivariance shows individual predictions can differ. The marginals may still agree. |
| Claude Code: the both-spiral filter changes the estimation set | Verified. At 180°, 2,563 released spirals left the spiral selection, and 2,624 other entries entered it in the full sampled draw. This does not identify the direction of any truth-label error difference. |
| Grok Bot: the sharp paired mean interval is $[d/2,1-d/2]$ | Verified for binary predictions on the same both-spiral subset. |
| Grok Bot: its proposed single-view counterexample has $D_0=1$ when every released label is wrong | Incorrect. With all labels flipped the symmetric binary (D_0) is −1. The replay uses the valid opposite assignment, $e_0=0$, to show why $D_0=1$ remains possible. |

The PDF remains available at its original hash. This audit is a targeted
technical check and leaves the paper's broader confirmation review open.

## Reproduce

Download the [released probability array](https://raw.githubusercontent.com/Hubify-Projects/bigbounce/69e00802167160645a73d6e4f0b096695a1c79fb/pipelines/p4prime_chirality_test/row16_indomain_d180_2026_09_22/indomain_probs.npz)
and the [published results JSON](https://raw.githubusercontent.com/Hubify-Projects/bigbounce/69e00802167160645a73d6e4f0b096695a1c79fb/pipelines/p4prime_chirality_test/row16_indomain_d180_2026_09_22/s1_indomain_dilution.json).
With NumPy installed, run:

```sh
python audit_rotation.py indomain_probs.npz s1_indomain_dilution.json replay.json
cmp replay.json rotation-audit.json
```
