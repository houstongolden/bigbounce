import { works, activeWorks, programSummary, ROLE_LABEL, type Work } from "@/data/lineup";
import type { PaperLive } from "@/lib/data";

export const SITE = "https://bigbounce.hubify.app";

export function workJson(w: Work, live?: PaperLive) {
  return {
    slug: w.slug,
    code: w.code,
    title: w.title,
    plain_title: w.plainTitle,
    role: w.role,
    role_label: ROLE_LABEL[w.role],
    rank: w.rank,
    venue: w.venue,
    verdict: w.verdict,
    folded_into: w.foldedInto ?? null,
    version: w.version,
    pages: w.pages,
    urls: {
      page: `${SITE}/papers/${w.slug}`,
      pdf: `${SITE}${w.pdf}`,
      markdown: `${SITE}/papers/${w.slug}.md`,
      json: `${SITE}/papers/${w.slug}.json`,
      source: `https://github.com/Hubify-Projects/bigbounce/tree/main/${w.sourcePath}`,
    },
    summary: w.oneLiner,
    plain_english: w.plain,
    why_it_matters: w.whyItMatters,
    known: w.known,
    unknown: w.unknown,
    next_science: w.nextScience,
    key_numbers: w.keyNumbers,
    figures: w.figures.map((f) => ({ ...f, src: `${SITE}${f.src}` })),
    glossary: w.glossary,
    research_package: w.package,
    models: w.models ?? [],
    live: live
      ? {
          source: live.source,
          versions: live.versions,
          reviews: live.reviews,
        }
      : null,
  };
}

export function workMarkdown(w: Work, live?: PaperLive) {
  const L: string[] = [];
  L.push(`# ${w.code}: ${w.title}`, "");
  L.push(`> ${w.oneLiner}`, "");
  L.push(`- Role: ${ROLE_LABEL[w.role]}${w.rank ? ` (#${w.rank})` : ""}`);
  L.push(`- Venue: ${w.venue}`);
  L.push(`- Verdict (2026-11-30 lineup): ${w.verdict}`);
  L.push(`- Version: ${w.version}, ${w.pages} pages`);
  L.push(`- PDF: ${SITE}${w.pdf}`);
  L.push(`- Source: https://github.com/Hubify-Projects/bigbounce/tree/main/${w.sourcePath}`, "");
  if (w.plain.length) L.push("## In plain English", "", ...w.plain.flatMap((p) => [p, ""]));
  L.push("## Why it matters", "", w.whyItMatters, "");
  if (w.keyNumbers.length) L.push("## Key numbers", "", ...w.keyNumbers.map((k) => `- **${k.value}**: ${k.label}`), "");
  if (w.known.length) L.push("## What is known", "", ...w.known.map((k) => `- ${k}`), "");
  if (w.unknown.length) L.push("## What is not known", "", ...w.unknown.map((k) => `- ${k}`), "");
  if (w.nextScience.length) L.push("## Next science", "", ...w.nextScience.map((k) => `- ${k}`), "");
  if (w.figures.length) L.push("## Figures", "", ...w.figures.map((f) => `- ![${f.alt}](${SITE}${f.src}) ${f.caption}`), "");
  if (w.glossary.length) L.push("## Glossary", "", ...w.glossary.map((g) => `- **${g.term}**: ${g.meaning}`), "");
  if (w.package.length || w.models?.length)
    L.push("## Research package", "", ...[...w.package, ...(w.models ?? [])].map((p) => `- [${p.label}](${p.href})`), "");
  if (live?.versions.length)
    L.push(`## Version history (source: ${live.source})`, "", ...live.versions.slice(0, 6).map((v) => `- ${v.version} (${v.date}): ${v.changelog.slice(0, 240)}`), "");
  if (live?.reviews.length)
    L.push("## Latest referee verdicts", "", ...live.reviews.slice(0, 6).map((r) => `- ${r.date} ${r.label}: ${r.recommendation}`), "");
  return L.join("\n");
}

export function llmsTxt(full = false) {
  const L: string[] = [];
  L.push("# BigBounce", "");
  L.push(`> An open, agent-run research lab asking: ${programSummary.question} Every paper, figure and verdict on this site comes from the repository at https://github.com/Hubify-Projects/bigbounce.`, "");
  L.push("Each paper is available as HTML, Markdown and JSON. Append `.md` or `.json` to any /papers/<slug> URL.", "");
  L.push("## Lineup (approved 2026-11-30)", "");
  for (const w of activeWorks) L.push(`- [${w.code}: ${w.plainTitle}](${SITE}/papers/${w.slug}.md): ${ROLE_LABEL[w.role]}. ${w.oneLiner}`);
  L.push("", "## Machine-readable", "");
  L.push(`- [All papers (JSON)](${SITE}/api/papers)`);
  L.push(`- [Program summary (Markdown)](${SITE}/index.md)`);
  L.push(`- [Full text for LLMs](${SITE}/llms-full.txt)`);
  L.push("", "## Optional", "");
  for (const w of works.filter((x) => x.role === "retired" || x.role === "folded"))
    L.push(`- [${w.code}](${SITE}/papers/${w.slug}.md): ${ROLE_LABEL[w.role]}${w.foldedInto ? `, now part of ${w.foldedInto}` : ""}.`);
  if (full) {
    L.push("", "---", "", programMarkdown());
    for (const w of activeWorks) L.push("", "---", "", workMarkdown(w));
  }
  return L.join("\n");
}

export function programMarkdown() {
  const L: string[] = [];
  L.push("# BigBounce: what the program says", "");
  L.push(`**The question.** ${programSummary.question}`, "");
  L.push("## Established", "", ...programSummary.established.map((s) => `- ${s}`), "");
  L.push("## Not established", "", ...programSummary.notEstablished.map((s) => `- ${s}`), "");
  L.push("## Lineup", "");
  for (const w of activeWorks) L.push(`${w.rank ?? "-"}. **${w.code}** (${ROLE_LABEL[w.role]}, ${w.venue}): ${w.oneLiner} ${SITE}/papers/${w.slug}`);
  L.push("", `Decision: "${programSummary.decision.quote}", ${programSummary.decision.date}.`);
  return L.join("\n");
}

export const text = (body: string, type = "text/markdown") =>
  new Response(body, { headers: { "content-type": `${type}; charset=utf-8`, "cache-control": "public, max-age=300" } });
