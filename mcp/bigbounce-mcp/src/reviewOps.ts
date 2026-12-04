type Args = Record<string, unknown>;
export async function reviewOperation(
  operation: string,
  args: Args,
  legacy: () => Promise<unknown>,
) {
  const provider = process.env.REVIEW_OPERATION_SOURCE ?? "convex";
  if (provider === "convex") {
    if (
      "expectedRevision" in args ||
      (operation === "findings" && "findingId" in args)
    )
      throw new Error(
        "Revision and finding lookup require staged SQL review operations",
      );
    return legacy();
  }
  if (
    provider !== "supabase" ||
    process.env.PAPER_VERSION_WRITE_SOURCE !== "supabase"
  )
    throw new Error("Review SQL requires both staged SQL providers");
  const base = process.env.SUPABASE_URL,
    jwt = process.env.REVIEW_OPERATOR_JWT,
    key = process.env.SUPABASE_ANON_KEY;
  if (!base || !jwt || !key)
    throw new Error("Missing scoped review operator credentials");
  const url = new URL("/rest/v1/rpc/stage_review_operation", base);
  if (
    url.protocol !== "https:" &&
    !(
      url.protocol === "http:" &&
      ["localhost", "127.0.0.1", "[::1]"].includes(url.hostname)
    )
  )
    throw new Error("Invalid review operator origin");
  const res = await fetch(url, {
    method: "POST",
    redirect: "error",
    headers: {
      apikey: key,
      Authorization: "Bearer " + jwt,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ operation, args }),
  });
  if (!res.ok)
    throw new Error(
      "Review operation rejected (" +
        res.status +
        "); read the current revision before retrying",
    );
  const value = await res.json();
  if (operation === "findings" || operation === "caveats") {
    if (!Array.isArray(value)) throw new Error("Invalid review readback");
  } else if (value !== null) throw new Error("Invalid review receipt");
  return value;
}
