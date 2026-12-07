/** Parse a provider-returned branch connection string without emitting credentials. */
import assert from "node:assert/strict";

const projectRef = /^[a-z0-9]{20}$/;

export function sessionPoolerTarget({ parent, branch, connection }) {
  assert(projectRef.test(parent ?? "") && projectRef.test(branch ?? "") && parent !== branch,
    "Use a development branch distinct from the verified parent project.");
  let url;
  try {
    url = new URL(connection);
  } catch {
    throw new Error("The branch session-pooler connection string is unavailable.");
  }
  assert((url.protocol === "postgres:" || url.protocol === "postgresql:") &&
    url.hostname.endsWith(".pooler.supabase.com") &&
    (url.port === "" || url.port === "5432") && url.pathname === "/postgres" &&
    !url.hash && url.username === "postgres." + branch && url.password,
  "The session pooler must belong to the exact development branch.");
  return { host: url.hostname, port: 5432, database: "postgres",
    user: url.username, password: decodeURIComponent(url.password),
    ssl: { rejectUnauthorized: true }, connectionTimeoutMillis: 5000, statement_timeout: 5000 };
}
