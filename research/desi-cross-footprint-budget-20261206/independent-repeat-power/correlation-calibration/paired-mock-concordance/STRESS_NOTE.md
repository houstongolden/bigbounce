# Independent review and unequal-noise correction

The first finite-bank simulation used North/South correlations of 0.60/0.95 on the first mock in each pair and 0.95/0.60 on the second. Each standardized log ratio is symmetric in this model, so swapping the two cap correlations left the two mock contrast distributions equal. The original Student t5 simulation does have unequal contrast variances. An independent Codex reviewer identified the difference after the first replay.

The added finite-bank cell holds South at the released calibration correlation and uses 0.60 and 0.95 for North. This makes contrast variances unequal. It uses 30,000 new independent trials and seed 2026120912. The initial cells and primary sizing algorithm remain in the replay so the original outputs can be read and checked.
