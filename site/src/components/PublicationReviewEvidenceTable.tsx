import Link from "next/link";
import { DataTable } from "@/components/primitives";
import type { PublicationReviewEvidence } from "@/lib/publicationReviewEvidence";

export function PublicationReviewEvidenceTable({ rows }: { rows: PublicationReviewEvidence[] | null }) {
  if (!rows) return <p>Publication review records are unavailable for this site build.</p>;

  return (
    <>
      <p>Imported automated reviews can identify a paper version. Verification of the exact PDF requires a separate artifact receipt.</p>
      <DataTable
        dense
        rows={rows}
        rowKey={(row) => row.slug}
        columns={[
          { key: "paper", header: "Paper", render: (row) => <Link href={`/papers/${row.slug}`}>{row.label}</Link> },
          { key: "version", header: "Recorded version", accessor: (row) => row.version ?? "Unavailable", mono: true },
          {
            key: "reviews",
            header: "Automated review records",
            accessor: (row) => row.version && row.versionMatches
              ? `${row.versionMatches} match the recorded version · ${row.versionedRecords} of ${row.reviewRecords} specify a version`
              : `Coverage unknown · ${row.versionedRecords} of ${row.reviewRecords} specify a version`,
          },
          {
            key: "gate",
            header: "Publication records",
            accessor: (row) => (
              <span>
                {row.openRecords ? `${row.openRecords} open items recorded` : "Open items unverified"}
                <br />
                {row.hasSignOffMarker ? "Sign-off recorded · version scope unknown" : "No sign-off in the import"}
              </span>
            ),
          },
        ]}
      />
    </>
  );
}
