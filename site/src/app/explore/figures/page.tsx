import type { Metadata } from "next";
import { figureSections as sections, figureIndexSource, figureIndexReadMode } from "@/data/figures";
import { researchPrograms } from "@/data/papers";
import { Band, PageHeader } from "@/components/primitives";
import { FigureExplorer } from "./FigureExplorer";

export const metadata: Metadata = {
  title: "Figures",
  other: { "bigbounce:figure-index-source": figureIndexSource, "bigbounce:figure-index-read-mode": figureIndexReadMode },
  description:
    "Every research figure across the BigBounce portfolio, synced from each work's current LaTeX source, filterable by track.",
};

export default function ExploreFiguresPage() {
  const totalFigures = sections.reduce((s, sec) => s + sec.items.length, 0);
  const trackCount = researchPrograms.length;

  return (
    <>
      <Band width="content">
        <PageHeader
          eyebrow="Explore · Figures"
          title="Figures"
          lead={`${totalFigures} research figures across the portfolio's ${trackCount} research tracks. In-paper entries identify their paper version. Candidate figures are analysis outputs awaiting inclusion in a draft.`}
        />
      </Band>
      <Band width="content">
        <FigureExplorer sections={sections} />
      </Band>
    </>
  );
}
