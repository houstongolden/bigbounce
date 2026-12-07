import assert from "node:assert/strict";
import { test } from "node:test";
import { sessionPoolerTarget } from "./target.mjs";

const parent = "0123456789abcdefghij";
const branch = "abcdefghij0123456789";
const session = `postgresql://postgres.${branch}:fixture%2Bpassword@aws-0-fixture.pooler.supabase.com:5432/postgres?sslmode=disable`;

test("accept the exact development branch and explicitly require verified TLS", () => {
  const result = sessionPoolerTarget({ parent, branch, connection: session });
  assert.equal(result.user, "postgres." + branch);
  assert.equal(result.password, "fixture+password");
  assert.equal(result.port, 5432);
  assert.deepEqual(result.ssl, { rejectUnauthorized: true });
  assert.ok(!result.connectionString);
});

test("reject the parent, incorrect branch, transaction port and lookalike host", () => {
  const cases = [
    { branch: parent },
    { connection: session.replace("postgres." + branch, "postgres." + parent) },
    { connection: session.replace(":5432/", ":6543/") },
    { connection: session.replace(".pooler.supabase.com", ".pooler.supabase.com.example.org") },
    { connection: session.replace(".pooler.supabase.com", ".evil.test") },
    { connection: session.replace(":fixture%2Bpassword@", "@") },
    { connection: "bad-fixture%2Bpassword" },
  ];
  for (const change of cases) {
    assert.throws(() => sessionPoolerTarget({ parent, branch, connection: session, ...change }), error => {
      assert.doesNotMatch(error.message, /fixture%2Bpassword|fixture\+password/);
      return true;
    });
  }
});
