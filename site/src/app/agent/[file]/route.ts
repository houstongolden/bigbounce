import { works, getWork } from "@/data/lineup";
import { getPaperLive } from "@/lib/data";
import { workJson, workMarkdown, text } from "@/lib/agentFormats";

export const dynamic = "force-static";

export function generateStaticParams() {
  return works.flatMap((w) => [{ file: `${w.slug}.md` }, { file: `${w.slug}.json` }]);
}

export async function GET(_req: Request, { params }: { params: Promise<{ file: string }> }) {
  const { file } = await params;
  const m = file.match(/^(.+)\.(md|json)$/);
  const w = m ? getWork(m[1]) : undefined;
  if (!m || !w) return new Response("Not found", { status: 404 });
  const live = await getPaperLive(w.slug);
  return m[2] === "md"
    ? text(workMarkdown(w, live))
    : text(JSON.stringify(workJson(w, live), null, 2), "application/json");
}
