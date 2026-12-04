import { readFileSync } from "node:fs";

const maxAgeMs = 15 * 60_000;

export function assertFresh(witness, now = Date.now()) {
  const age = now - Date.parse(witness?.observedAt);
  if (witness?.source !== "papers:listAllPaperStates" || !Number.isFinite(age) || age < 0 || age > maxAgeMs)
    throw new Error("Missing, expired or future version comparison");
}

export function verifiedVersion(slug, papers, history, witness) {
  assertFresh(witness);
  if (papers.length !== 1 || papers[0].slug !== slug || !history.length)
    throw new Error("Missing or ambiguous release: " + slug);
  for (const row of history) {
    if (row.paper_slug !== slug || typeof row.version !== "string" || !row.version.trim()
        || !Number.isFinite(Date.parse(row.datestamp)) || !Number.isSafeInteger(row.created_at))
      throw new Error("Unorderable release history: " + slug);
  }
  // Convex sorts by parsed publication datestamp, then createdAt; inserted_at is replication time.
  const ordered = [...history].sort((a,b) => Date.parse(b.datestamp)-Date.parse(a.datestamp) || b.created_at-a.created_at);
  const [first, second] = ordered;
  if (second && Date.parse(second.datestamp) === Date.parse(first.datestamp) && second.created_at === first.created_at)
    throw new Error("Ambiguous current release: " + slug);
  const matches = witness.papers.filter(p => p.slug === slug);
  if (matches.length !== 1 || matches[0].currentVersion !== first.version || matches[0].lastUpdated !== first.datestamp
      || matches[0].sitePdfPath !== papers[0].site_pdf_path || !papers[0].site_pdf_path?.endsWith("_"+first.version+".pdf"))
    throw new Error("Version comparison differs: " + slug);
  return first.version;
}

export async function candidateVersions(slugs) {
  const witness = JSON.parse(readFileSync(process.env.FIGURE_VERSION_COMPARISON, "utf8"));
  assertFresh(witness);
  const base = process.env.SUPABASE_URL, key = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!base || !key) throw new Error("Supabase writer credentials required");
  async function rows(table, fields, column, slug) {
    const url = new URL("/rest/v1/"+table,base);
    url.search = new URLSearchParams({select:fields,[column]:"eq."+slug});
    const response = await fetch(url, {redirect:"error",signal:AbortSignal.timeout(15000),
      headers:{apikey:key,Authorization:"Bearer "+key,Prefer:"count=exact"}});
    if (!response.ok) throw new Error("Version read failed: "+response.status);
    const data = await response.json();
    const total = response.headers.get("content-range")?.split("/")[1];
    if (!Array.isArray(data) || !total || !/^\d+$/.test(total) || Number(total)!==data.length)
      throw new Error("Incomplete version history for "+slug);
    return data;
  }
  const versions = {};
  for (const slug of slugs) {
    const [paper,history] = await Promise.all([rows("papers","slug,site_pdf_path","slug",slug),
      rows("paper_versions","paper_slug,version,datestamp,created_at","paper_slug",slug)]);
    versions[slug] = verifiedVersion(slug,paper,history,witness);
  }
  return {versions,witness};
}
