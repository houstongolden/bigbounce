import type { LivePaperState } from "./livePapers";

// The current publication board includes the science candidates and supporting
// standalone papers. The historical verdict grid has a different lineup.
const PUBLICATION_BOARD = [
  ["paper-a3m", "A3M"],
  ["paper-1n", "P1N"],
  ["paper-4p", "P4′"],
  ["paper-af", "AF"],
  ["paper-2", "P2"],
  ["paper-su", "SU"],
  ["paper-1b", "P1B"],
] as const;

type ReviewCounts = {
  slug: string;
  version: string | null;
  reviewRecords: number;
  versionedRecords: number;
  versionMatches: number;
};

export type PublicationReviewEvidence = ReviewCounts & {
  label: string;
  openRecords: number;
  hasSignOffMarker: boolean;
};

function isReviewCounts(value: unknown): value is ReviewCounts {
  if (typeof value !== "object" || value === null) return false;
  const row = value as Partial<ReviewCounts>;
  return typeof row.slug === "string" &&
    (row.version === null || typeof row.version === "string") &&
    isCount(row.reviewRecords) && isCount(row.versionedRecords) && isCount(row.versionMatches) &&
    row.versionMatches <= row.versionedRecords && row.versionedRecords <= row.reviewRecords;
}

function isCount(value: unknown): value is number {
  return typeof value === "number" && Number.isSafeInteger(value) && value >= 0;
}

export async function getPublicationReviewEvidence(
  papers: LivePaperState[],
): Promise<PublicationReviewEvidence[] | null> {
  const origin = process.env.NEXT_PUBLIC_SUPABASE_URL;
  const rest = process.env.SUPABASE_REST_URL || (origin && origin.replace(/\/$/, "") + "/rest/v1");
  const key = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY;
  if (!rest || !key || key.startsWith("sb_secret_") || process.env.DATA_SOURCE === "snapshot") return null;

  const bySlug = new Map(papers.map((paper) => [paper.slug, paper]));
  const selected = PUBLICATION_BOARD.flatMap(([slug, label]) => {
    const paper = bySlug.get(slug);
    return paper?.source === "supabase" ? [{ label, paper }] : [];
  });
  if (selected.length !== PUBLICATION_BOARD.length) return null;

  try {
    const versions = Object.fromEntries(selected.map(({ paper }) => [paper.slug, paper.currentVersion]));
    const response = await fetch(rest.replace(/\/$/, "") + "/rpc/public_publication_review_evidence", {
      method: "POST",
      headers: {
        apikey: key,
        ...(key.startsWith("sb_publishable_") ? {} : { Authorization: `Bearer ${key}` }),
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ p_versions: versions }),
      signal: AbortSignal.timeout(5000),
    });
    if (!response.ok) return null;
    const data: unknown = await response.json();
    if (!Array.isArray(data) || data.length !== selected.length || !data.every(isReviewCounts)) return null;
    const byPaper = new Map(data.map((row) => [row.slug, row]));
    const rows: PublicationReviewEvidence[] = [];
    for (const { label, paper } of selected) {
      const counts = byPaper.get(paper.slug);
      if (!counts || counts.version !== paper.currentVersion) return null;
      rows.push({
        ...counts,
        label,
        openRecords: paper.openBlockers + paper.openMajors + paper.openMinors + paper.openCaveats,
        hasSignOffMarker: Boolean(paper.houstonSignOff?.trim()),
      });
    }
    return rows;
  } catch {
    return null;
  }
}
