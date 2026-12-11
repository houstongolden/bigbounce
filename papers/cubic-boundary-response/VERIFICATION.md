# Verification

| Check | Status | Evidence |
| --- | --- | --- |
| Full committed receipt replay | PASS | 125 numeric leaves, byte identical = True, max absolute difference 0, mixed-tolerance fraction 0 |
| Complete-state restart | PASS | 14 entries checked at both cuts by each solver, max absolute Ricci change 7.59e-17 |
| Independent solver agreement | PASS | DOP853 versus Radau, absolute terminal Ricci change 7.76e-16 |
| Tolerance refinement | PASS | 3 levels per solver, max relative headline change 6.5e-12 (limit 1e-08) |
| Fresh tuned full-system integrations | PASS | Max absolute cancelled Ricci 7.84e-15 across six runs (limit 1e-11) |
| Isolated third-mode propagation | PASS | Max relative gain difference 1.85e-11, max absolute Ricci at full-system root 3.62e-14, 512 → 2048 relative gain change 8.51e-10, zero-k gain 9 |

The relative change is `abs(fine - coarse) / abs(fine)`. The absolute-tolerance
vector scales alongside the relative tolerance. The background and input vector are
held fixed. Clean replay comparison covers every nested field of the original #40
receipt. The fallback numeric criterion is `abs(new - original) <= 1e-13 + 1e-9 * abs(original)`.
The entry-slice scan is an immutable upstream input.

| Refinement | Solver | Direct Ricci | Reset Ricci | Gain | Root |
| --- | --- | ---: | ---: | ---: | ---: |
| 7e-12 → 7e-13 | DOP853 | 3.8e-12 | 1.18e-12 | 2.69e-12 | 6.5e-12 |
| 7e-12 → 7e-13 | Radau | 1.07e-14 | 0 | 1.4e-14 | 3.37e-15 |
| 7e-13 → 7e-14 | DOP853 | 3.66e-13 | 1.54e-13 | 1.84e-13 | 5.5e-13 |
| 7e-13 → 7e-14 | Radau | 2.89e-15 | 5.42e-15 | 1.54e-14 | 1.82e-14 |
