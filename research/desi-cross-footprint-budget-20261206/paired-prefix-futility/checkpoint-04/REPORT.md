# Five observed DESI reliability pairs

Both footprints passed the three frozen gates in the fifth pair. The first-shell ratios were 0.78572 north and 0.79994 south. The highest northern shell ratio was 1.04662, with a ceiling of 1.05. Both painting budgets passed. This is one further observed passing pair, and the full 59-pair rule remains open.

A standalone JavaScript check in Node 26.8.1 reread the exact bytes of all ten banks, verified 800 distinct fingerprints, and recomputed each gate. The largest absolute disagreement with the Python shell ratios was **6.67 × 10⁻¹⁶** rounded upward. The alternate calculation uses two-by-two crossed contrasts for the interaction variance. It reads measured cells and times. It does not rerun the painter or establish independence across mock realizations.

Run `node verify-in-js.mjs` with the ten raw JSON banks in trial order, north then south. Each raw JSON must sit next to its corresponding gate JSON. The immutable snapshots are in the four checkpoints. The Air-held reserve stayed sealed. Keep 32/32 as the independent-mock reference. No RunPod was used.

[Previous checkpoint and plot](../checkpoint-03/REPORT.md) · [Frozen protocol](../PROTOCOL.md)
