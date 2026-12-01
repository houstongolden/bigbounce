import { llmsTxt, text } from "@/lib/agentFormats";

export const dynamic = "force-static";

export function GET() {
  return text(llmsTxt(true), "text/plain");
}
