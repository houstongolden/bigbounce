export async function bumpPaperVersion(
  args: Record<string, unknown>,
  legacy: (args: Record<string, unknown>) => Promise<unknown>,
) {
  const provider = process.env.PAPER_VERSION_WRITE_SOURCE ?? "convex";
  if (provider === "convex") {
    if ("expectedParentId" in args)
      throw new Error("expectedParentId requires the staged Supabase writer");
    return legacy(args);
  }
  if (provider !== "supabase")
    throw new Error("Unknown paper version write source");
  if (!("expectedParentId" in args))
    throw new Error("SQL bump requires expectedParentId");
  const id: unknown = await rpc("bump_working_paper_version", {
    request: args,
  });
  if (typeof id !== "string" || !/^sql-paper-version:[1-9]\d*$/.test(id))
    throw new Error("Invalid SQL version handle");
  return id;
}

export async function rpc(name: string, body: Record<string, unknown>) {
  const origin = process.env.SUPABASE_URL;
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!origin || !key)
    throw new Error("Missing staged Supabase writer configuration");
  const url = new URL(origin);
  if (
    url.protocol !== "https:" &&
    !(
      url.protocol === "http:" &&
      ["127.0.0.1", "localhost", "[::1]"].includes(url.hostname)
    )
  )
    throw new Error("Invalid SQL writer origin");
  const response = await fetch(new URL("/rest/v1/rpc/" + name, url), {
    method: "POST",
    redirect: "error",
    headers: {
      apikey: key,
      Authorization: "Bearer " + key,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    const error = (await response.json().catch(() => null)) as {
      message?: string;
    } | null;
    throw new Error(
      "SQL request rejected (" +
        response.status +
        "): " +
        (error?.message ?? "no database message"),
    );
  }
  return response.json();
}

interface Projection {
  paper: {
    _id: string;
    slug: string;
    number: string;
    shortTitle: string;
    status: string;
    readinessCap?: number;
    houstonSignOff?: string;
    sitePdfPath: string;
    focusAreas: string[];
    novelty?: string;
  };
  versions: {
    _id: string;
    workingVersionId: string;
    version: string;
    datestamp: string;
  }[];
  findings: {
    open: {
      blockers: number;
      majors: number;
      minors: number;
      nits: number;
      total: number;
    };
    closed: number;
    latestClosure: number | null;
  };
  caveats: { open: number; total: number };
  lastRRound: unknown;
  rRoundCount: number;
}
export async function readPaperState(
  slug: string | null,
  legacy: () => Promise<unknown>,
) {
  const provider = process.env.PAPER_VERSION_WRITE_SOURCE ?? "convex";
  if (provider === "convex") return legacy();
  if (provider !== "supabase")
    throw new Error("Unknown paper version provider");
  if (slug !== null && (typeof slug !== "string" || !slug))
    throw new Error("Paper slug required");
  const rows: Projection[] = await rpc("staged_mcp_paper_states", {
    p_slug: slug,
  });
  if (
    !Array.isArray(rows) ||
    (slug !== null &&
      (rows.length > 1 || rows.some((r) => r.paper.slug !== slug)))
  )
    throw new Error("Unexpected SQL paper state");
  const mapped = rows.map(
    ({ paper, versions, findings, caveats, lastRRound, rRoundCount }) => {
      const currentVersion = versions[0] ?? null;
      const { blockers, majors, minors } = findings.open;
      const readinessComputed = paper.houstonSignOff
        ? 100
        : Math.round(
            Math.max(
              0,
              (paper.readinessCap ?? 96) -
                2 * blockers -
                majors -
                0.2 * minors -
                caveats.open,
            ),
          );
      if (slug !== null) {
        const closure = findings.latestClosure
          ? new Date(findings.latestClosure).toISOString().slice(0, 10)
          : null;
        const date = currentVersion?.datestamp ?? null;
        return {
          ...paper,
          currentVersion,
          versions,
          lastRRound,
          rRoundCount,
          findingsByClassification: {
            open: findings.open,
            closed: findings.closed,
          },
          caveats,
          readinessComputed,
          lastUpdated:
            date && closure
              ? date > closure
                ? date
                : closure
              : (date ?? closure),
        };
      }
      return {
        slug: paper.slug,
        number: paper.number,
        shortTitle: paper.shortTitle,
        status: paper.status,
        currentVersion: currentVersion?.version ?? null,
        lastUpdated: currentVersion?.datestamp ?? null,
        readinessComputed,
        openBlockers: blockers,
        openMajors: majors,
        openMinors: minors,
        openCaveats: caveats.open,
        houstonSignOff: paper.houstonSignOff ?? null,
        sitePdfPath: paper.sitePdfPath,
        focusAreas: paper.focusAreas ?? [],
        novelty: paper.novelty ?? null,
      };
    },
  );
  return slug === null
    ? mapped.sort((a, b) =>
        a.number.localeCompare(b.number, undefined, { numeric: true }),
      )
    : (mapped[0] ?? null);
}
