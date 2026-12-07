# DESI 48/24 challenger fails the frozen reliability gate

Six full pairs passed. In pair seven the north passed, while the south failed the all-shell standard-error gate. Southern shell 8 of 9, centered at **k = 0.01704099 h/Mpc**, reached **1.079781** against the **1.05** ceiling. The first-shell ratio was **0.827128** against 0.95. Summed painting time was **88.4401 s** for 48/24 and **89.1419 s** for 32/32. The frozen design required 59 passing pairs and stopped on the first valid failure. The 32/32 allocation remains the independent-mock reference.

![Worst standard-error ratio by pair and the nine southern shell ratios at the stop](paired-prefix-stop.png)

The Python verifier checked all four newly archived banks. The standalone JavaScript program recomputed 126 shell ratios and 14 timing gates from 14 raw banks, confirmed 1,120 distinct draw fingerprints, and matched the recorded ratios within (6.67\times10^{-16}). A separate Codex/Astra recomputation independently confirmed the southern failure from the raw crossed draws.

All draws re-painted the same footprints of public EZmock 1 on the Pro. No Air-held mock was opened. The curtailed run provides a decision under the frozen rule. It supplies no pass-probability estimate or independent-mock reliability claim. No RunPod compute was used.

[Protocol](../PROTOCOL.md) · [Results](summary.json) · [JavaScript verification](first-seven-js-verification.json) · [Separate Hubify worker rehearsal](worker-replay/README.md)
