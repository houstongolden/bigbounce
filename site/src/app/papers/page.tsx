import type { Metadata } from "next";
import Link from "next/link";
import { works, ROLE_LABEL, programSummary, type Work } from "@/data/lineup";
import { ScrollFx } from "@/components/bb/ScrollFx";

export const metadata: Metadata = {
  title: "Works",
  description: "Every BigBounce paper, note and release, in the order approved on 2026-11-30.",
  alternates: { types: { "application/json": "/api/papers", "text/plain": "/llms.txt" } },
};

const GROUPS: { title: string; hint: string; filter: (w: Work) => boolean }[] = [
  { title: "Papers", hint: "Being finished for journals, in order.", filter: (w) => !!w.rank },
  { title: "Notes and releases", hint: "Published as a note, software or data.", filter: (w) => ["note", "software", "data-release"].includes(w.role) },
  { title: "Folded and retired", hint: "Content lives in the works above. Records kept.", filter: (w) => w.role === "folded" || w.role === "retired" },
];

export default function WorksIndex() {
  return (
    <ScrollFx className="bb">
      <section className="bb-hero" style={{ paddingBottom: 24 }}>
        <div className="bb-wrap">
          <div className="bb-eyebrow">Works · lineup approved {programSummary.decision.date}</div>
          <h1 className="bb-h1" style={{ marginTop: 24, fontSize: "clamp(40px, 6vw, 76px)" }}>
            Everything the lab has written.
          </h1>
          <p className="bb-lede" style={{ marginTop: 24, maxWidth: 640 }}>
            Each work has a reader page with the PDF, a plain-English layer, its figures, research package and live
            review history.
          </p>
        </div>
      </section>
      {GROUPS.map((g) => (
        <section className="bb-section" style={{ paddingTop: 40, paddingBottom: 40 }} key={g.title}>
          <div className="bb-wrap">
            <h2 className="bb-h3" style={{ fontSize: 22 }}>
              {g.title}
            </h2>
            <p className="bb-small" style={{ marginTop: 6 }}>
              {g.hint}
            </p>
            <div style={{ display: "grid", gap: 12, marginTop: 20 }}>
              {works.filter(g.filter).map((w) => (
                <Link className="bb-work bb-reveal" key={w.slug} href={`/papers/${w.slug}`}>
                  <div className="bb-work-rank" style={{ fontSize: 40 }}>
                    {w.rank ?? w.code}
                  </div>
                  <div>
                    <div className="bb-row">
                      <span className="bb-chip">{w.code}</span>
                      <span className="bb-chip" data-tone="muted">
                        {ROLE_LABEL[w.role]} · {w.version}
                      </span>
                    </div>
                    <h3 className="bb-serif" style={{ fontSize: 24, lineHeight: 1.2, margin: "14px 0 8px" }}>
                      {w.plainTitle}
                    </h3>
                    <p className="bb-small" style={{ margin: 0, fontSize: 15 }}>
                      {w.oneLiner}
                    </p>
                  </div>
                  {w.figures[0] ? (
                    <div className="bb-work-thumb">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img src={w.figures[0].src} alt={w.figures[0].alt} loading="lazy" />
                    </div>
                  ) : (
                    <span className="bb-small">{w.venue}</span>
                  )}
                </Link>
              ))}
            </div>
          </div>
        </section>
      ))}
    </ScrollFx>
  );
}
