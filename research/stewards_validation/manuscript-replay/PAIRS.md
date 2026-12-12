# Does a third time help after testing every pair?

## Fixed comparison

The [earlier exploratory comparison](HELDOUT.md) held the exit fixed. Keep its three times A (original cut), B (−0.01590) and C (exit), lower kinetic condition, unit conventions and cap definition. Now allow AB as well as AC and BC. Minimize the stacked discrepancy separately for each design. Compare ABC with the largest minimized pair discrepancy at each phase, dividing each length by the square root of its number of times. This tests the value of a third time when all pairs are allowed. If measuring C is mandatory, AC and BC remain the relevant pairs.

Recompute the original 16 midpoints for comparison. Test 16 distinct phases (i + 0.25)π/16 for i from 0 through 15. Report counts, medians, ranges and which pair wins. Evaluate caps 0, 0.1, 1, 10, 100, 1000 and unlimited. Check phase indices 0 and 8 of the new set with Radau. Test the original ratios against the saved table. Check for sign transitions between caps on a denser logarithmic grid and distinguish observed brackets from any proof of uniqueness. A follow-up on the most informative change of winner may use additional probes. No physical probability, measurement noise or model error is assumed.
