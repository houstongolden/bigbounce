import { rpc } from "./bump.js";
type Caveat = {
  _id: string;
  paperSlug: string;
  label: string;
  description: string;
  status: string;
};
type ReviewInput = {
  slug: string;
  number: string;
  title: string;
  targetJournal: string;
  texPath: string;
  pdfPath: string;
  focusAreas: string[];
  caveats: Caveat[];
  currentVersion: null | {
    version: string;
    pdfPages: number;
    pdfSizeBytes: number;
    pdfMd5: string;
  };
};
export function formatReview(paper: ReviewInput) {
  const cur = paper.currentVersion;
  const openLabels = paper.caveats
    .filter((c) => c.status === "open" || c.status === "deferred")
    .map((c) => `(${c.label}) ${c.description.slice(0, 100)}`);

  const lines = [
    `You are an external referee for ${paper.targetJournal} (target journal).`,
    ``,
    `Attached: Paper ${paper.number} ${cur?.version ?? "(unversioned)"} — "${paper.title}"`,
    `Source: ${paper.texPath}`,
    cur
      ? `PDF: ${cur.pdfPages} pp / ${(cur.pdfSizeBytes / 1e6).toFixed(2)} MB / md5 ${cur.pdfMd5.slice(0, 8)}`
      : "PDF: (no version recorded)",
    ``,
    `Read the FULL PDF end-to-end. Produce a referee report in MNRAS format with:`,
    ``,
    `1. Recommendation: ACCEPT / MINOR REVISIONS / MAJOR REVISIONS / REJECT`,
    `2. BLOCKERS (must fix before publication) — list each with section/line + proposed fix`,
    `3. MAJORS (should fix) — same format`,
    `4. MINORS (polish) — same format`,
    `5. Strengths (>= 3 bullet points)`,
    ...(paper.focusAreas.length > 0
      ? [
          `6. Specific scrutiny on:`,
          ...paper.focusAreas.map((f) => `   - ${f}`),
        ]
      : []),
    ...(openLabels.length > 0
      ? [
          ``,
          `Currently open §pathc_caveats items (author-tracked deferrals):`,
          ...openLabels.map((l) => `   - ${l}`),
        ]
      : []),
    ``,
    `Be ruthless. We want it harder than the actual journal review. Truth-audit any claim that seems off by grepping the published .tex / on-disk artifacts before flagging — do not echo prompt context.`,
  ];
  return {
    paperSlug: paper.slug,
    paperVersion: cur?.version ?? null,
    pdfPath: paper.pdfPath,
    prompt: lines.join("\n"),
  };
}

export async function readReview(
  slug: string,
  kind: "prompt" | "caveats",
  legacy: () => Promise<unknown>,
) {
  const provider = process.env.PAPER_VERSION_WRITE_SOURCE ?? "convex";
  if (provider === "convex") return legacy();
  if (provider !== "supabase") throw new Error("Unknown paper provider");
  if (typeof slug !== "string" || !slug) throw new Error("Paper slug required");
  if (kind === "caveats") {
    const rows = await rpc("staged_mcp_paper_caveats", { p_slug: slug });
    if (
      !Array.isArray(rows) ||
      rows.some((c) => !c || c.paperSlug !== slug || typeof c._id !== "string")
    )
      throw new Error("Invalid SQL caveats");
    return rows;
  }
  const input = await rpc("staged_mcp_review_inputs", { p_slug: slug });
  if (input === null) return null;
  if (
    input?.slug !== slug ||
    !Array.isArray(input.caveats) ||
    input.caveats.some((c: Caveat) => c.paperSlug !== slug)
  )
    throw new Error("Invalid review input");
  return formatReview(input);
}
