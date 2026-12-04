type Paper = {
  id: number;
  slug: string;
  number: string;
  short_title: string;
  status: string;
  site_pdf_path: string | null;
  focus_areas: string[] | null;
  houston_sign_off: string | null;
  novelty: "N1" | "N2" | "N3" | null;
  readiness_cap: number | null;
};
type Version = {
  id: number;
  paper_slug: string;
  version: string;
  datestamp: string;
  created_at: number | null;
};
type Finding = {
  id: number;
  paper_slug: string;
  classification: string;
  closure_status: string;
};
type Caveat = { id: number; paper_slug: string; status: string };

export function derivePaperStates(
  papers: Paper[],
  versions: Version[],
  findings: Finding[],
  caveats: Caveat[],
) {
  return papers
    .map((paper) => {
      const history = versions.filter((row) => row.paper_slug === paper.slug);
      history.sort((a, b) => {
        const ta = Date.parse(a.datestamp),
          tb = Date.parse(b.datestamp);
        if (Number.isFinite(ta) && Number.isFinite(tb) && ta !== tb)
          return tb - ta;
        if (!Number.isFinite(ta) || !Number.isFinite(tb)) {
          const comparison = b.datestamp.localeCompare(a.datestamp);
          if (comparison) return comparison;
        }
        return (b.created_at ?? 0) - (a.created_at ?? 0);
      });
      const open = findings.filter(
        (row) =>
          row.paper_slug === paper.slug &&
          ["open", "in-progress"].includes(row.closure_status),
      );
      const count = (severity: string) =>
        open.filter((row) => row.classification === severity).length;
      const openBlockers = count("BLOCKER"),
        openMajors = count("MAJOR"),
        openMinors = count("MINOR");
      const openCaveats = caveats.filter(
        (row) =>
          row.paper_slug === paper.slug &&
          ["open", "deferred"].includes(row.status),
      ).length;
      const cap = paper.readiness_cap ?? 96;
      const readinessComputed = paper.houston_sign_off
        ? 100
        : Math.round(
            Math.max(
              0,
              cap -
                2 * openBlockers -
                openMajors -
                0.2 * openMinors -
                openCaveats,
            ),
          );
      return {
        slug: paper.slug,
        number: paper.number,
        shortTitle: paper.short_title,
        status: paper.status,
        currentVersion: history[0]?.version ?? null,
        lastUpdated: history[0]?.datestamp ?? null,
        readinessComputed,
        openBlockers,
        openMajors,
        openMinors,
        openCaveats,
        houstonSignOff: paper.houston_sign_off ?? null,
        sitePdfPath: paper.site_pdf_path ?? null,
        focusAreas: paper.focus_areas ?? [],
        novelty: paper.novelty ?? null,
        source: "supabase" as const,
      };
    })
    .sort((a, b) =>
      a.number.localeCompare(b.number, undefined, { numeric: true }),
    );
}

export async function readSqlPaperStates(
  rest: string,
  anon: string,
  request: typeof fetch = fetch,
) {
  if (!anon || !rest) throw new Error("Missing public Supabase configuration");
  const url = rest.replace(/\/$/, "") + "/rpc/public_portfolio_snapshot";
  const response = await request(url, {
    headers: { apikey: anon },
    cache: "no-store",
  });
  if (!response.ok)
    throw new Error("Public portfolio snapshot failed: " + response.status);
  const snapshot = await response.json();
  for (const [key, fields] of Object.entries({
    papers: [
      "slug",
      "number",
      "status",
      "short_title",
      "site_pdf_path",
      "focus_areas",
      "houston_sign_off",
      "novelty",
      "readiness_cap",
    ],
    versions: ["paper_slug", "version", "datestamp", "created_at"],
    findings: ["paper_slug", "classification", "closure_status"],
    caveats: ["paper_slug", "status"],
  })) {
    const rows = snapshot?.[key];
    if (
      !Array.isArray(rows) ||
      rows.some(
        (row) =>
          !row ||
          !Number.isSafeInteger(row.id) ||
          fields.some((f) => !Object.prototype.hasOwnProperty.call(row, f)),
      )
    ) {
      throw new Error("Incomplete public portfolio snapshot: " + key);
    }
  }
  if (!snapshot.papers.length)
    throw new Error("Empty public portfolio snapshot");
  return derivePaperStates(
    snapshot.papers,
    snapshot.versions,
    snapshot.findings,
    snapshot.caveats,
  );
}
