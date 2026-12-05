# Historical review readiness archive

On December 5, 2026, anonymous Convex and Supabase reads returned all 510 readiness wave records and all six rigor events. All projected fields matched by Convex identity, including nested verdict arrays. The ordered content and identity SHA-256 digests are in [the parity receipt](receipt.json). The wave period uses UTC calendar dates and runs from 2026-06-10 to 2026-07-16. These dates belong to historical reviews.

The legacy wave function sorts by sequence and paper identifier and retains Convex creation order for ties. Thirty tied groups cover 214 rows. Sorting by the imported SQL `id` inside those groups reproduces that order exactly for the existing archive. Sorting by the Convex identifier or the SQL `created_at` field changed it. The rigor event dates have no ties.

The [review history](https://bigbounce.hubify.app/reviews#historical-review-waves) summarizes waves and recorded verdicts by paper, shows failed reviewer legs as gaps and displays the original rigor events. The reader requests only the fields used by the page. It requires a complete response and displays unavailable on a failed read. The current publication review evidence board uses its own version-bound workflow.

For an anonymous read-only replay, provide the BigBounce Supabase publishable key as `BIGBOUNCE_PUBLISHABLE_KEY` and run `node verify.mjs`. The verifier prints counts and hashes and exits nonzero on record or order drift. No private credentials or raw notes are part of the receipt.

The reviews route is a static Next.js export. Verify changes against the generated reviews HTML as well as the local development route. A successful build should include the Supabase source marker, six paper rows and the full dated archive when the publishable endpoint is available.
