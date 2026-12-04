# BigBounce / Hubify research compute budget (draft, 2026-11-30)

The budget is set by spending tiers. The director moves between tiers; Houston only signs off to go above Tier 2.
Rates come from `project-context/compute_architecture_decision.md`: RunPod H100 is about $3.59/hr, CPU pods about $0.10–0.20/hr, and the Pro, Air and Mini cost about $0.

| Tier | When | Per day | Per week | Per month |
|---|---|---|---|---|
| 0: Local only | Upkeep, reviews, writing | $0 (Pro/Air run overnight) | $0 | $0 |
| 1: Default | Ongoing science lane (one GPU lane at a time) | ≤ $15 (~4 GPU-hr) | ≤ $75 | ≤ $300 |
| 2: Push | A named closure (e.g. P4 image-level injection, P3 held-out re-inference) | ≤ $45 | ≤ $250 | ≤ $800 |
| 3: Campaign | Only with Houston's written OK in SSOT | case by case | — | cap $2,000 |

Model and API spend for reviews (Grok and Gemini APIs, Claude subagents) is separate. Cap it at $100/month and track it in `ops/`.

Rules:
- Run on local machines first: Pro for MCMC and CPU work, Air for builds and light jobs, Mini as the orchestrator. Rent a GPU only when a job won't finish on local hardware within 48 hours.
- Every paid run has a manifest (directive Q2) giving its cost estimate before it starts and its actual cost afterward.
- Back up every pod to 3 places before it stops (directive E). Idle-GPU rescue is always on.
- Monthly review: spend vs. science shipped (items closed in the NEXT_SCIENCE_LEDGER). If a month spends money but closes nothing, drop to Tier 0.
- Donated compute (Hubify, see the blog draft) counts against these caps first and reduces paid spend dollar for dollar.
