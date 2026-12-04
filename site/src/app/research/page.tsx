import type { Metadata } from "next";
import { Band, PageHeader, EvidenceChip, RowList } from "@/components/primitives";
import { MathText } from "@/components/MathText";
import { tracks, contributions } from "@/data/tracks";
import { getPaperBySlug } from "@/data/papers";
import { getLivePapers, displayVersion } from "@/lib/livePapers";
import { CONTRIBUTION_TYPE_LABEL, CONTRIBUTION_TYPE_HINT } from "@/lib/contributionTypes";

export const metadata: Metadata = {
  title: "Research",
  description:
    "Three research tracks — bounce vs. inflation, the ECH Note, and DESI data products — each with its lead result, evidence, and open questions.",
};

const TIER_LABEL: Record<string, string> = {
  N3: "First-of-kind demonstration",
  N2: "Novel combination / extension",
  N1: "Incremental refinement / replication",
};

export default async function ResearchPage() {
  const live = await getLivePapers();
  const liveBySlug = new Map(live.map((p) => [p.slug, p]));

  return (
    <>
      <Band tone="base" width="content">
        <PageHeader
          eyebrow="Research"
          title="Three questions, three lead results"
          lead="Started from one question — was the Big Bang the beginning? The portfolio is organized by scientific question, not a fixed paper count. Track A is the flagship line testing bounce vs. inflation; Track B is one closed theory Note; Track C is DESI data products tested against a specific physical prediction, on-vision per the lab's guiding question."
        />
      </Band>

      {tracks.map((track) => {
        const works = track.paperSlugs
          .map((slug) => {
            const stat = getPaperBySlug(slug);
            const lp = liveBySlug.get(slug);
            if (!stat) return null;
            return {
              slug,
              title: stat.title,
              plainTitle: stat.plainTitle,
              version: lp?.currentVersion ?? stat.version,
              readiness: lp?.readinessComputed ?? stat.readiness,
            };
          })
          .filter((w): w is NonNullable<typeof w> => w !== null);
        const lead = works[0];

        return (
          <Band tone="alt" width="content" key={track.slug}>
            <p className="eyebrow">{track.navTitle}</p>
            <h3 style={{ margin: "4px 0 8px", fontSize: 20 }}>
              <MathText>{track.question}</MathText>
            </h3>
            <p style={{ fontSize: 14.5, lineHeight: 1.6, maxWidth: "70ch", marginBottom: 6 }}>
              {track.leadResult}
            </p>
            <EvidenceChip grade={track.leadGrade} />
            {lead && (
              <p style={{ marginTop: 8, fontSize: 13, fontFamily: "var(--font-mono-stack)" }}>
                Readiness: {lead.readiness}% · {displayVersion(lead.version)}
              </p>
            )}
            <div style={{ marginTop: 10 }}>
              <RowList
                items={works.map((w) => ({
                  title: w.title,
                  purpose: w.plainTitle,
                  href: `/papers/${w.slug}`,
                  right: `${displayVersion(w.version)} · ${w.readiness}%`,
                }))}
              />
            </div>
            {track.slug === "track-a" && (
              <figure id="curvaton-decay" style={{ margin: "24px 0", maxWidth: "70ch" }}>
                <h4>When does curvaton decay change the predicted sign?</h4>
                <img src="/images/curvaton-decay-scan.png" width={1314} height={828}
                  style={{ width: "100%", height: "auto", display: "block" }}
                  alt="Conversion fNL crosses zero at 1.14 times the reference decay rate for sudden decay and at 1.86 times that rate for continuous decay." />
                <figcaption>
                  In this 37-point post-bounce model benchmark, shading marks the rates where
                  the two approximations predict opposite signs for local non-Gaussianity.
                  The calculation uses a single quadratic curvaton and no sky measurements.
                  The lab tested this parameter choice using the theory of{" "}
                  <a href="https://arxiv.org/abs/astro-ph/0607627">Sasaki, Väliviita and Wands</a>.
                  {" "}<a href="https://github.com/houstongolden/bigbounce/blob/34dc9eeffd2cdccc7e6606755c64f13b2224a6dc/research/stewards_validation/curvaton/decay-scan.csv">Sampled values (CSV)</a>
                  {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/34dc9eeffd2cdccc7e6606755c64f13b2224a6dc/research/stewards_validation/curvaton/decay_scan.py">Simulation code</a>
                  <p style={{ marginTop: 12 }}>
                    At zero background field, positive and negative curvaton fluctuations give the
                    same expansion, so there is no linear conversion into curvature. The chart uses
                    a separate background of 0.02 M<sub>Pl</sub>. If the curvaton alone supplies the
                    observed scalar power, its fluctuation amplitude at the pivot scale must reach
                    2.243 × 10<sup>−6</sup> M<sub>Pl</sub> at the onset of oscillations. Transfer from
                    the earlier vacuum fluctuations to that amplitude remains unverified.{" "}
                    <a href="https://github.com/houstongolden/bigbounce/blob/a0cc2795d257d75da6393132fc082d2cfe4920c1/research/stewards_validation/curvaton/vector-source/pivot-matching.md">Pivot calculation</a>
                    {" · "}<a href="https://github.com/houstongolden/bigbounce/blob/a0cc2795d257d75da6393132fc082d2cfe4920c1/research/stewards_validation/curvaton/vector-source/pivot_matching.py">Numerical check</a>
                  </p>
                </figcaption>
              </figure>
            )}
            <p style={{ marginTop: 10, fontSize: 13 }}>
              <a href={`/research/${track.slug}`} style={{ color: "var(--accent)" }}>
                Full track — channels, open items, boundary &rarr;
              </a>
            </p>
          </Band>
        );
      })}

      <Band tone="base" width="content" id="contributions">
        <p className="eyebrow">Contributions</p>
        <PageHeader level="h2"
          title="What's novel here"
          lead="Every result the lab claims as its own — what kind of contribution it is, and how novel, ranked on a four-tier scale. Self-claim ceiling is N3 (first-of-kind); N4 (paradigm-shifting) is reserved for outside arbiters and never self-claimed."
        />
        <RowList
          items={contributions.map((c) => ({
            title: c.title,
            purpose: `${TIER_LABEL[c.tier]} · ${c.track} — ${c.oneLine}`,
            href: c.href,
            right: c.tier,
            chips: (
              <span
                className="evidence-chip evidence-chip-type"
                title={CONTRIBUTION_TYPE_HINT[c.contributionType]}
              >
                <span className="evidence-chip-dot" aria-hidden="true" />
                {CONTRIBUTION_TYPE_LABEL[c.contributionType]}
              </span>
            ),
            external: c.href.startsWith("http"),
          }))}
        />
      </Band>
    </>
  );
}
