# Session briefs to start from the desktop app (Fable 5.2, medium)

Starting these from the director session was blocked while you were on Remote Control. To start one, open a new session in the named folder and paste its brief.

## 1. BigBounce site: Supabase + full redesign (folder: ~/Desktop/CODE_YOU/bigbounce, own worktree)
- **Move from Convex to Supabase on Vercel.** Convex has been down since 21 Sep because it hit its spending limit. Model the Supabase tables on `convex/schema.ts`. Export from Convex, or rebuild the data from SSOT and the static data files. Switch the site to read from Supabase, keep Convex behind a flag until you confirm, and update the `/bigbounce-site-sync` skill to match.
- **Full creative redesign.** Use real paper figures, charts (posteriors, f_NL, chirality sky), interactive simulations, tables and images.
- **A reader page for every paper**, in the style of wisprflow.ai/canto-2. Each page has the paper itself, a PDF download, the research package, the models and live progress.
- **An understanding layer on every paper:** plain English, why it matters, what is known and what isn't, and a glossary.
- **Agent-readable formats:** llms.txt, JSON and markdown.
- **Reuse bamfaiapp patterns:** the stacked-line scroll, the sidebar and the chat.
- **Rules:** real data only; follow the UI rules (no divider lines, no nested boxes).
- **Done means** a preview deploy and an open PR. Nothing is promoted to production without your OK.

## 2. Hubify.com + app: redesign, Supabase, open problems (folder: ~/Desktop/CODE_YOU/hubify)
- **Position Hubify** as the open AI-native science platform: reproducible labs, donated compute, and above all a bridge between AI-agent research and human understanding.
- **Full redesign** of the homepage and app.
- **Open-problems tracker** (Millennium Prize Problems and AI contributions to them). Verify every claim against primary sources, including whether the Riemann Hypothesis has really been proven, and never state an unconfirmed proof as fact.
- **Donate-compute flow**, built from the blog draft in this folder.
- **Migration plan** to Vercel + Supabase.
- **Done means** a preview deploy and an open PR. Nothing is promoted to production without your OK.
