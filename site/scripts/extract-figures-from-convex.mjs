#!/usr/bin/env node
// Compatibility entrypoint for operators explicitly refreshing from legacy Convex.
import { syncFigureIndex } from "./sync-figure-index.mjs";
await syncFigureIndex({
  ...process.env,
  FIGURE_INDEX_SOURCE: "convex",
  CONVEX_URL:
    process.env.CONVEX_URL ||
    process.env.NEXT_PUBLIC_CONVEX_URL ||
    "https://brilliant-panther-471.convex.cloud",
});
