import { works, programSummary } from "@/data/lineup";
import { getPaperLive } from "@/lib/data";
import { workJson, text, SITE } from "@/lib/agentFormats";

export const dynamic = "force-static";

export async function GET() {
  const papers = await Promise.all(works.map(async (w) => workJson(w, await getPaperLive(w.slug))));
  return text(
    JSON.stringify({ site: SITE, program: programSummary, papers }, null, 2),
    "application/json",
  );
}
