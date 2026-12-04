import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { works, getWork, ROLE_LABEL } from "@/data/lineup";
import { getPaperLive } from "@/lib/data";
import { ScrollFx, TocSpy } from "@/components/bb/ScrollFx";
import { FnlExplorer } from "@/components/bb/FnlExplorer";

export function generateStaticParams() {
  return works.map((w) => ({ slug: w.slug }));
}

type Params = Promise<{ slug: string }>;

export async function generateMetadata({ params }: { params: Params }): Promise<Metadata> {
  const { slug } = await params;
  const w = getWork(slug);
  if (!w) return { title: "Not found" };
  return {
    title: `${w.code}: ${w.plainTitle}`,
    description: w.oneLiner,
    alternates: {
      types: {
        "text/markdown": `/papers/${w.slug}.md`,
        "application/json": `/papers/${w.slug}.json`,
      },
    },
  };
}

const SOURCE_LABEL = { supabase: "Supabase", convex: "Convex (legacy)", snapshot: "Snapshot" } as const;

export default async function PaperReader({ params }: { params: Params }) {
  const { slug } = await params;
  const w = getWork(slug);
  if (!w) notFound();
  const live = await getPaperLive(w.slug);
  const parent = w.foldedInto ? getWork(w.foldedInto) : undefined;
  const isMain = w.role !== "retired" && w.role !== "folded";

  const toc: [string, string][] = [
    ["overview", "Overview"],
    ...(w.plain.length > 1 ? ([["understand", "Understand it"]] as [string, string][]) : []),
    ...(w.figures.length ? ([["figures", "Figures"]] as [string, string][]) : []),
    ...(w.slug === "paper-a3m" ? ([["explore", "Explore the numbers"]] as [string, string][]) : []),
    ["paper", "Read the paper"],
    ...(w.package.length ? ([["package", "Research package"]] as [string, string][]) : []),
    ["progress", "Live progress"],
    ...(w.glossary.length ? ([["glossary", "Glossary"]] as [string, string][]) : []),
    ["agents", "For agents"],
  ];

  return (
    <ScrollFx className="bb">
      <div className="bb-wrap bb-reader">
        <nav className="bb-toc" aria-label="On this page">
          <Link href="/papers" className="bb-small" style={{ marginBottom: 10 }}>
            ← All works
          </Link>
          {toc.map(([id, label]) => (
            <a key={id} href={`#${id}`}>
              {label}
            </a>
          ))}
        </nav>
        <TocSpy ids={toc.map(([id]) => id)} />

        <article className="bb-article">
          <section id="overview">
            <div className="bb-row">
              <span className="bb-chip">{w.code}</span>
              <span className="bb-chip" data-tone={isMain ? undefined : "muted"}>
                {ROLE_LABEL[w.role]}
                {w.rank ? ` · #${w.rank}` : ""}
              </span>
              <span className="bb-chip" data-tone="muted">
                Catalogue edition {w.version} · {w.pages} pp
              </span>
            </div>
            <h1 className="bb-h2" style={{ marginTop: 24 }}>
              {w.plainTitle}
            </h1>
            <p className="bb-small" style={{ marginTop: 14, fontSize: 15 }}>
              {w.title}
            </p>
            <p className="bb-lede" style={{ marginTop: 24 }}>
              {w.oneLiner}
            </p>
            {parent && (
              <p className="bb-banner" style={{ marginTop: 24 }}>
                {ROLE_LABEL[w.role]} in the 2026-11-30 lineup. Its content now lives in{" "}
                <Link href={`/papers/${parent.slug}`}>
                  {parent.code}: {parent.plainTitle}
                </Link>
                . Nothing was deleted.
              </p>
            )}
            <div className="bb-row" style={{ marginTop: 28 }}>
              <a className="bb-btn" href="#paper">
                Read the paper
              </a>
              <a className="bb-btn" data-variant="ghost" href={w.pdf} download>
                Download PDF
              </a>
            </div>
            {w.keyNumbers.length > 0 && (
              <div className="bb-grid-2" style={{ marginTop: 40 }}>
                {w.keyNumbers.map((k) => (
                  <div className="bb-card bb-reveal" key={k.label}>
                    <div className="bb-stat-value">{k.value}</div>
                    <div className="bb-stat-label">{k.label}</div>
                  </div>
                ))}
              </div>
            )}
            <dl className="bb-dl" style={{ marginTop: 36 }}>
              <dt>Venue</dt>
              <dd>{w.venue}</dd>
              <dt>Decision</dt>
              <dd>{w.verdict}</dd>
            </dl>
          </section>

          {w.plain.length > 1 && (
            <section id="understand">
              <div className="bb-eyebrow">In plain English</div>
              <div className="bb-body" style={{ marginTop: 18 }}>
                {w.plain.map((p) => (
                  <p key={p.slice(0, 32)}>{p}</p>
                ))}
              </div>
              <div className="bb-card bb-reveal" style={{ marginTop: 12 }}>
                <div className="bb-eyebrow">Why it matters</div>
                <p className="bb-body" style={{ margin: "12px 0 0" }}>
                  {w.whyItMatters}
                </p>
              </div>
              {(w.known.length > 0 || w.unknown.length > 0) && (
                <div className="bb-grid-2" style={{ marginTop: 16 }}>
                  <div className="bb-card bb-reveal">
                    <h3 className="bb-h3">What is known</h3>
                    <ul className="bb-list" style={{ marginTop: 16 }}>
                      {w.known.map((k) => (
                        <li key={k}>{k}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="bb-card bb-reveal">
                    <h3 className="bb-h3">What is not known yet</h3>
                    <ul className="bb-list" data-tone="open" style={{ marginTop: 16 }}>
                      {w.unknown.map((k) => (
                        <li key={k}>{k}</li>
                      ))}
                    </ul>
                  </div>
                </div>
              )}
              {w.nextScience.length > 0 && (
                <div style={{ marginTop: 32 }}>
                  <h3 className="bb-h3">Next science</h3>
                  <ul className="bb-list" style={{ marginTop: 14 }}>
                    {w.nextScience.map((k) => (
                      <li key={k}>{k}</li>
                    ))}
                  </ul>
                </div>
              )}
            </section>
          )}

          {w.figures.length > 0 && (
            <section id="figures">
              <div className="bb-eyebrow">Figures from the paper</div>
              <div style={{ display: "grid", gap: 40, marginTop: 20 }}>
                {w.figures.map((f) => (
                  <figure className="bb-figure bb-reveal" key={f.src}>
                    <a className="bb-plate" href={f.src} target="_blank" rel="noreferrer">
                      {/* eslint-disable-next-line @next/next/no-img-element */}
                      <img src={f.src} alt={f.alt} loading="lazy" />
                    </a>
                    <figcaption>{f.caption}</figcaption>
                  </figure>
                ))}
              </div>
            </section>
          )}

          {w.slug === "paper-a3m" && (
            <section id="explore">
              <div className="bb-night" style={{ borderRadius: 18, padding: "32px 28px" }}>
                <div className="bb-eyebrow">Explore the numbers</div>
                <h2 className="bb-h3" style={{ marginTop: 10, fontSize: 24 }}>
                  Where the fingerprint goes
                </h2>
                <div style={{ marginTop: 24 }}>
                  <FnlExplorer />
                </div>
              </div>
            </section>
          )}

          <section id="paper">
            <div className="bb-eyebrow">The paper</div>
            <iframe className="bb-pdf" src={`${w.pdf}#view=FitH`} title={`${w.code} PDF`} style={{ marginTop: 18 }} />
            <div className="bb-row" style={{ marginTop: 16 }}>
              <a className="bb-btn" href={w.pdf} target="_blank" rel="noreferrer">
                Open full screen
              </a>
              <a className="bb-btn" data-variant="ghost" href={w.pdf} download>
                Download PDF
              </a>
            </div>
          </section>

          {w.package.length > 0 && (
            <section id="package">
              <div className="bb-eyebrow">Research package</div>
              <div className="bb-grid-2" style={{ marginTop: 18 }}>
                {[...w.package, ...(w.models ?? [])].map((p) => (
                  <a className="bb-card bb-mini" key={p.href} href={p.href} target="_blank" rel="noreferrer">
                    <span className="bb-h3">{p.label}</span>
                    <span className="bb-small">{new URL(p.href).hostname.replace("www.", "")}</span>
                  </a>
                ))}
              </div>
            </section>
          )}

          <section id="progress">
            <div className="bb-row" style={{ justifyContent: "space-between" }}>
              <div className="bb-eyebrow">Live progress</div>
              <span className="bb-chip" data-tone="muted">
                Source: {SOURCE_LABEL[live.source]}
              </span>
            </div>
            {live.reviews.length > 0 && (
              <>
                <h3 className="bb-h3" style={{ marginTop: 22 }}>
                  Latest referee verdicts
                </h3>
                <div className="bb-timeline" style={{ marginTop: 14 }}>
                  {live.reviews.slice(0, 6).map((r) => (
                    <div className="bb-tl-row" key={r.label + r.date}>
                      <span className="bb-small">{r.date}</span>
                      <div>
                        <div className="bb-row" style={{ justifyContent: "space-between" }}>
                          <strong style={{ fontSize: 15, fontWeight: 500 }}>{r.label}</strong>
                          <span className="bb-verdict" data-v={r.recommendation}>
                            {r.recommendation.replace("-", " ")}
                          </span>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
            {live.versions.length > 0 && (
              <>
                <h3 className="bb-h3" style={{ marginTop: 32 }}>
                  Recorded version history
                </h3>
                <div className="bb-timeline" style={{ marginTop: 14 }}>
                  {live.versions.slice(0, 6).map((v) => (
                    <div className="bb-tl-row" key={v.version + v.createdAt}>
                      <span className="bb-small">{v.date}</span>
                      <div>
                        <strong style={{ fontSize: 15, fontWeight: 500 }}>{v.version}</strong>
                        <p>{v.changelog}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            )}
            {live.reviews.length === 0 && live.versions.length === 0 && (
              <p className="bb-small" style={{ marginTop: 16 }}>
                No version or review records for this work in the data store.
              </p>
            )}
          </section>

          {w.glossary.length > 0 && (
            <section id="glossary">
              <div className="bb-eyebrow">Glossary</div>
              <dl className="bb-dl" style={{ marginTop: 20 }}>
                {w.glossary.map((g) => (
                  <div key={g.term} style={{ display: "contents" }}>
                    <dt>{g.term}</dt>
                    <dd>{g.meaning}</dd>
                  </div>
                ))}
              </dl>
            </section>
          )}

          <section id="agents" className="bb-agent">
            <div className="bb-eyebrow">For agents</div>
            <p className="bb-body" style={{ marginTop: 14 }}>
              This page is also available as <a href={`/papers/${w.slug}.md`}>Markdown</a> and{" "}
              <a href={`/papers/${w.slug}.json`}>JSON</a>. The whole site is indexed at <a href="/llms.txt">/llms.txt</a>.
            </p>
            <p className="bb-small">
              <code>{`curl https://bigbounce.hubify.app/papers/${w.slug}.md`}</code>
            </p>
          </section>
        </article>
      </div>
    </ScrollFx>
  );
}
