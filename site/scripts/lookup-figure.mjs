// Read the published projection by persistent source ID using anonymous PostgREST.
import { pathToFileURL } from "node:url";
import { supabaseEndpoint, supabaseRows } from "./sync-figure-index.mjs";

export async function lookupFigure(figureId, env = process.env, request = fetch) {
  if (typeof figureId !== "string" || !figureId.length) throw new Error("Expected a nonempty public figure ID");
  const rest = supabaseEndpoint(env);
  if (!rest) throw new Error("Missing public Supabase endpoint");
  const rows = await supabaseRows(rest, env.NEXT_PUBLIC_SUPABASE_ANON_KEY, request,
    {publishedOnly: true, figureId});
  if (!rows.length) return null;
  const { _id, paperSlug, ordinal, src, alt, title, desc, paperVersion, citationLabel, status } = rows[0];
  return { figureId: _id, paperSlug, ordinal, src, alt, title, desc, paperVersion, citationLabel, status };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  if (process.argv.length !== 3) throw new Error("Usage: node lookup-figure.mjs FIGURE_ID");
  console.log(JSON.stringify(await lookupFigure(process.argv[2])));
}
