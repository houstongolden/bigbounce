import type { PaperFigure } from "./livePapers";

const FIGURE_COLUMNS = "paper_slug,ordinal,src,alt,title,desc,paper_version,citation_label,status";

export function usesSupabaseFigures() {
  return process.env.BIGBOUNCE_FIGURES_SOURCE === "supabase";
}

function parseFigure(value: unknown): PaperFigure | null {
  if (typeof value !== "object" || value === null) return null;
  const row = value as Record<string, unknown>;
  const { paper_slug, ordinal, src, alt, title, desc, paper_version, citation_label, status } = row;
  if (typeof paper_slug !== "string" || !/^paper-[a-z0-9]+$/.test(paper_slug)
      || typeof ordinal !== "number" || !Number.isSafeInteger(ordinal) || ordinal < 1
      || typeof src !== "string" || !src.startsWith("/images/") || src.includes("\\")
      || typeof alt !== "string" || typeof title !== "string" || typeof desc !== "string"
      || typeof paper_version !== "string"
      || (citation_label !== null && typeof citation_label !== "string")
      || (status !== null && status !== "in-paper" && status !== "candidate" && status !== "retracted")) return null;
  if (!new URL(src, "https://figures.invalid").pathname.startsWith("/images/")) return null;
  return {
    paperSlug: paper_slug, ordinal, src, alt, title, desc, paperVersion: paper_version,
    citationLabel: citation_label ?? undefined, status: status ?? "in-paper",
  };
}

/** An empty collection is a valid public result. A failed read returns null. */
export async function loadSupabaseFigures(paperSlug?: string): Promise<PaperFigure[] | null> {
  const url = process.env.BIGBOUNCE_FIGURES_SUPABASE_URL;
  const key = process.env.BIGBOUNCE_FIGURES_SUPABASE_PUBLISHABLE_KEY;
  if (!url || !key?.startsWith("sb_publishable_")) return null;

  try {
    const origin = new URL(url);
    if (origin.protocol !== "https:" || origin.username || origin.password ||
        origin.pathname !== "/" || origin.search || origin.hash) return null;
    const endpoint = new URL("/rest/v1/paper_figures", origin);
    endpoint.searchParams.set("select", FIGURE_COLUMNS);
    endpoint.searchParams.set("order", "paper_slug.asc,ordinal.asc");
    endpoint.searchParams.set("or", "(status.is.null,status.neq.retracted)");
    if (paperSlug) endpoint.searchParams.set("paper_slug", `eq.${paperSlug}`);
    const response = await fetch(endpoint, {
      headers: { apikey: key, Prefer: "count=exact" },
      redirect: "error",
      cache: "no-store",
      signal: AbortSignal.timeout(3000),
    });
    if (!response.ok) return null;
    const rows: unknown = await response.json();
    const total = response.headers.get("content-range")?.split("/").at(-1);
    if (!Array.isArray(rows) || !total || !/^\d+$/.test(total) || Number(total) !== rows.length) return null;

    const figures: PaperFigure[] = [];
    const identities = new Set<string>();
    for (const row of rows) {
      const figure = parseFigure(row);
      if (!figure || (paperSlug && figure.paperSlug !== paperSlug)) return null;
      const identity = `${figure.paperSlug}/${figure.ordinal}`;
      if (identities.has(identity)) return null;
      identities.add(identity);
      if (figure.status !== "retracted") figures.push(figure);
    }
    return figures;
  } catch {
    return null;
  }
}
