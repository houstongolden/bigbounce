# Anonymous Hubify directory parity at 31.6 hours

At 2026-12-07 05:56 UTC the six ordered public cards and their scores matched the active Supabase release revision 1. Convex returned the same cards and scores before and after the anonymous Supabase read. The release's source capture was 2026-12-05 22:17 UTC. This records another comparison about 31.6 hours after capture. Comparisons are discrete observations. The seven-day parity gate and signed-in hosted acceptance remain open.

The release verifier compares its observation timestamp to the snapshot used for publication. An older local snapshot correctly failed that check. This comparison reads the actual revision and its timestamp, then independently verifies that both current Convex observations match its complete card and score arrays. The anonymous response and both source observations are archived alongside the receipt. The public open-problems route independently returned HTTP 200 with a Supabase source header. The check made no directory writes or source switch.

[Receipt](statement.json) · [Supabase release](supabase-anonymous-release.json) · [Convex before](convex-before.json) · [Convex after](convex-after.json) · [Directory migration](https://github.com/houstongolden/hubify/pull/100)
