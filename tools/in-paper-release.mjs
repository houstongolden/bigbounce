import { closeSync, openSync, readSync } from "node:fs";
import { join } from "node:path";

export function inPaperVersions(slugs, papers, publicRoot) {
  const versions = new Map();
  for (const slug of slugs) {
    const entries = papers.filter(p => p.slug === slug);
    if (entries.length !== 1) throw new Error("Missing or ambiguous paper card: " + slug);
    const { version, artifacts } = entries[0];
    const pdfs = new Set(artifacts.filter(a => ["Read PDF", "Download PDF"].includes(a.label)).map(a => a.href));
    const [pdf] = pdfs;
    if (!/^v[0-9][A-Za-z0-9.-]*$/.test(version) || pdfs.size !== 1 ||
        typeof pdf !== "string" || !/^\/papers\/[A-Za-z0-9_.-]+\.pdf$/.test(pdf) ||
        !pdf.endsWith("_" + version + ".pdf")) {
      throw new Error("Missing or ambiguous versioned PDF: " + slug);
    }
    const fd = openSync(join(publicRoot, pdf), "r");
    try {
      const header = Buffer.alloc(5);
      if (readSync(fd, header, 0, 5, 0) !== 5 || header.toString() !== "%PDF-") {
        throw new Error("Invalid release PDF: " + slug);
      }
    } finally {
      closeSync(fd);
    }
    versions.set(slug, version);
  }
  return versions;
}
