# Directed-rounding verification of the paired DESI calibration

We independently bounded the worst-case false-equivalence probability for the frozen cutoffs at 499, 1,000 and 2,000 pairs and both equivalence margins. The maximum over the six directed upper bounds rounded upward to **4.89447%**, below the 4.9% calibration ceiling. The 499-pair rule for the two-percentage-point margin had a directed upper bound of **4.80690%**, rounded upward. These are error bounds for fixed decision rules in a planning model. They do not describe observed DESI data.

| Matched pairs | Margin | Frozen cutoff | Upper bound on size, rounded upward |
| ---: | ---: | ---: | ---: |
| 499 | 1 point | −2.32 | 4.49122% |
| 499 | 2 points | −2.24 | 4.80690% |
| 1,000 | 1 point | −2.24 | 4.82895% |
| 1,000 | 2 points | −1.96 | 4.88850% |
| 2,000 | 1 point | −1.96 | 4.88686% |
| 2,000 | 2 points | −1.84 | 4.89447% |

The verifier uses exact integer score thresholds, rational partition endpoints, exact binomial coefficients, and 45-digit decimal arithmetic directed outward for every probability bound. It verifies that each exact threshold equals the one used by the archived test. For the conditional binomial CDF it advances from (d-1) to (d) by adding or subtracting a bounded probability mass and uses direct summation if the threshold does not follow the recurrence. It checks the CDF against exact rational probabilities at five parameters, including zero and one. The mirrored test has identical worst-case size by symmetry. Declaring equivalence requires both one-sided nulls to reject, so under their union the probability of a false declaration is bounded by the size of a true component null. The [receipt](directed-check.jsonl) records the resulting six bounds.

## Independent review

On the Pro, native Grok Bot, Claude Code with first-party OAuth (reported model `claude-sonnet-5-5`), and signed-in Antigravity IDE (Gemini 4 Hydrogen Extra High) independently checked standalone mathematical descriptions. Antigravity listed Neon as unavailable on the signed-in account. The reviewers supported the nuisance-envelope argument and warned about choosing a favorable analysis cell after inspecting the same holdout. Claude and Antigravity recommended outward rounding. Grok cited the confidence-set method of [Berger and Boos](https://doi.org/10.1080/01621459.1994.10476836), a distinct way to handle nuisance parameters. This check retained the full nuisance domain.

Two reviews proposed excluding all (D=0) events. Zero discordances are evidence about the discordance rate even though they provide no information about direction. The frozen rules can reject at (D=0) because the null probability of that outcome is already bounded by ((1-m)^N). For 499 pairs at a one-point margin, it contributes at most **0.66369%**. At (q=m), the conditional count (X=D) is deterministic, so the unconditional null risk is the binomial probability of all (d) for which the cutoff admits (X=d). This probability can be positive and below the size target. The verifier includes these events directly.

## Implications for DESI

Choose a single primary cell and margin before opening the independent evaluation set. For the claim that all prespecified cells are equivalent, require every cell to pass its valid equivalence test. For cell-specific claims or selecting a cell to report after comparison, control familywise error across the candidate cells using adjusted valid p-values or prespecified per-cell levels. Dependence among cells does not invalidate Bonferroni control. The forced agreement of these inference rules is separate from identifying whether a new procedure makes different decisions on individual mocks.

The original 499-pair reserve remains assigned to its rank test. The directed calculation reads only the frozen planning receipt and uses local CPU. It does not open mock identities, test actual observational selection, or establish the need to purchase further mock production.

```sh
python directed_check.py > directed-check-replay.jsonl
cmp directed-check.jsonl directed-check-replay.jsonl
```
