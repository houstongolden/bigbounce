import type { Metadata } from "next";
import Link from "next/link";
import { works, activeWorks, programSummary, ROLE_LABEL } from "@/data/lineup";
import { ScrollFx } from "@/components/bb/ScrollFx";
import { FnlExplorer } from "@/components/bb/FnlExplorer";
import { BounceSim } from "@/components/bb/BounceSim";

export const metadata: Metadata = {
  title: { absolute: "BigBounce — Did the universe bounce?" },
  description:
    "An open, agent-run research lab testing whether the universe contracted and bounced before the Big Bang. Real papers, real data, and an honest account of what is and is not known.",
  alternates: { types: { "text/markdown": "/index.md", "text/plain": "/llms.txt" } },
};

const HERO_LINES = ["Did the universe", "begin with a bang,", "or shrink first", "and bounce back?"];

export default function Home() {
  const ranked = activeWorks.filter((w) => w.rank).sort((a, b) => (a.rank ?? 9) - (b.rank ?? 9));
  const releases = activeWorks.filter((w) => !w.rank);
  const retired = works.filter((w) => w.role === "retired" || w.role === "folded");

  return (
    <ScrollFx className="bb">
      {/* Hero: stacked lines */}
      <section className="bb-hero">
        <div className="bb-wrap">
          <div className="bb-eyebrow">BigBounce · an open, agent-run cosmology lab</div>
          <h1 className="bb-h1 bb-lines" style={{ marginTop: 28 }}>
            {HERO_LINES.map((l, i) => (
              <span className="bb-line" data-fx key={l} style={{ fontStyle: i % 2 ? "italic" : "normal" }}>
                {l}
              </span>
            ))}
          </h1>
          <p className="bb-lede" style={{ marginTop: 36, maxWidth: 640 }}>
            The standard story is a beginning followed by inflation. This lab bets on a bounce, and spent a year looking
            for something in real data that could tell the two apart. Here is what it found, in full.
          </p>
          <div className="bb-row" style={{ marginTop: 32 }}>
            <Link className="bb-btn" href="/papers/paper-a3m">
              Read the lead paper
            </Link>
            <a className="bb-btn" data-variant="ghost" href="#findings">
              The honest summary
            </a>
          </div>
        </div>
      </section>

      {/* Simulation band */}
      <section className="bb-night bb-section">
        <div className="bb-wrap bb-instrument">
          <div className="bb-reveal">
            <BounceSim />
          </div>
          <div className="bb-reveal">
            <div className="bb-eyebrow">The idea, simulated</div>
            <h2 className="bb-h2" style={{ marginTop: 16 }}>
              A universe that contracts like dust, turns around, and expands.
            </h2>
            <p className="bb-body" style={{ marginTop: 20 }}>
              This is the matter-bounce background the papers test: a(t) = a<sub>B</sub>(1 + Υt²)<sup>1/3</sup>. Far
              from the bounce it shrinks like ordinary matter; at t = 0 it reaches a smallest size without a singularity.
              Drag the slider to move through it.
            </p>
          </div>
        </div>
      </section>

      {/* Findings */}
      <section id="findings" className="bb-section">
        <div className="bb-wrap">
          <div className="bb-eyebrow">What one year of work says</div>
          <h2 className="bb-h2" style={{ marginTop: 16, maxWidth: 820 }}>
            No evidence for a bounce yet. Several doors closed carefully, and one calculation that could change the answer.
          </h2>
          <div className="bb-grid-2" style={{ marginTop: 44 }}>
            <div className="bb-card bb-reveal">
              <h3 className="bb-h3">Established</h3>
              <ul className="bb-list" style={{ marginTop: 16 }}>
                {programSummary.established.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>
            <div className="bb-card bb-reveal">
              <h3 className="bb-h3">Not established</h3>
              <ul className="bb-list" data-tone="open" style={{ marginTop: 16 }}>
                {programSummary.notEstablished.map((s) => (
                  <li key={s}>{s}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      {/* Interactive f_NL */}
      <section className="bb-night bb-section">
        <div className="bb-wrap">
          <div className="bb-eyebrow">The fingerprint</div>
          <h2 className="bb-h2" style={{ marginTop: 16, maxWidth: 820 }}>
            A bounce should leave the early ripples lopsided by −35/16. Follow that number.
          </h2>
          <div style={{ marginTop: 44 }} className="bb-reveal">
            <FnlExplorer />
          </div>
        </div>
      </section>

      {/* Lineup */}
      <section className="bb-section">
        <div className="bb-wrap">
          <div className="bb-row" style={{ justifyContent: "space-between", alignItems: "end" }}>
            <div>
              <div className="bb-eyebrow">The lineup · approved {programSummary.decision.date}</div>
              <h2 className="bb-h2" style={{ marginTop: 16 }}>
                Three papers worth sending
              </h2>
            </div>
            <Link className="bb-btn" data-variant="ghost" href="/papers">
              All works
            </Link>
          </div>
          <div style={{ display: "grid", gap: 16, marginTop: 40 }}>
            {ranked.map((w) => (
              <Link className="bb-work bb-reveal" key={w.slug} href={`/papers/${w.slug}`}>
                <div className="bb-work-rank">{w.rank}</div>
                <div>
                  <div className="bb-row">
                    <span className="bb-chip">{w.code}</span>
                    <span className="bb-chip" data-tone="muted">
                      {ROLE_LABEL[w.role]} · {w.venue}
                    </span>
                  </div>
                  <h3 className="bb-serif" style={{ fontSize: "clamp(24px, 3vw, 32px)", lineHeight: 1.15, margin: "16px 0 10px" }}>
                    {w.plainTitle}
                  </h3>
                  <p className="bb-small" style={{ fontSize: 15, margin: 0 }}>
                    {w.oneLiner}
                  </p>
                </div>
                {w.figures[0] && (
                  <div className="bb-work-thumb">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={w.figures[0].src} alt={w.figures[0].alt} loading="lazy" />
                  </div>
                )}
              </Link>
            ))}
          </div>

          <h3 className="bb-h3" style={{ marginTop: 64 }}>
            Notes and releases
          </h3>
          <div className="bb-grid-3" style={{ marginTop: 18 }}>
            {releases.map((w) => (
              <Link className="bb-card bb-mini bb-reveal" key={w.slug} href={`/papers/${w.slug}`}>
                <span className="bb-eyebrow">
                  {w.code} · {ROLE_LABEL[w.role]}
                </span>
                <span className="bb-h3" style={{ marginTop: 8 }}>
                  {w.plainTitle}
                </span>
                <span className="bb-small">{w.oneLiner}</span>
              </Link>
            ))}
          </div>
          <p className="bb-small" style={{ marginTop: 28 }}>
            Folded or retired as standalone papers, records kept:{" "}
            {retired.map((w, i) => (
              <span key={w.slug}>
                <Link href={`/papers/${w.slug}`}>{w.code}</Link>
                {i < retired.length - 1 ? ", " : "."}
              </span>
            ))}
          </p>
        </div>
      </section>

      {/* Sky */}
      <section className="bb-tint bb-section">
        <div className="bb-wrap bb-instrument">
          <figure className="bb-figure bb-reveal">
            <div className="bb-plate">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src="/figures/p4p/fig_sky_map.png" alt="Galaxy handedness asymmetry across the sky, 8.47 million galaxies" />
            </div>
            <figcaption>Handedness asymmetry of 8.47M DESI Legacy galaxies. From P4P, Figure 1.</figcaption>
          </figure>
          <div className="bb-reveal">
            <div className="bb-eyebrow">The second test</div>
            <h2 className="bb-h2" style={{ marginTop: 16 }}>
              Do galaxies prefer to spin one way?
            </h2>
            <p className="bb-body" style={{ marginTop: 20 }}>
              If our universe formed inside a spinning black hole, galaxies might lean toward one spin direction. Across
              887,472 clear spirals the sky shows noise and no axis, in agreement with two independent teams.
            </p>
            <Link className="bb-btn" href="/papers/paper-4p" style={{ marginTop: 8 }}>
              Read P4P
            </Link>
          </div>
        </div>
      </section>

      {/* Agents */}
      <section className="bb-section bb-agent">
        <div className="bb-narrow">
          <div className="bb-eyebrow">Built for people and agents</div>
          <h2 className="bb-h2" style={{ marginTop: 16 }}>
            Every page is readable by machines too.
          </h2>
          <p className="bb-body" style={{ marginTop: 20 }}>
            Start at <a href="/llms.txt">/llms.txt</a>. Every paper has a Markdown and a JSON twin: add{" "}
            <code>.md</code> or <code>.json</code> to its URL. The full catalogue is at <a href="/api/papers">/api/papers</a>.
          </p>
        </div>
      </section>
    </ScrollFx>
  );
}
