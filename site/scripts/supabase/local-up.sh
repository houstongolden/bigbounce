#!/usr/bin/env bash
# Throwaway local Postgres 14 + PostgREST (no Docker). Idempotent.
#   PG=54329 (postgres)  REST=3001 (postgrest)
# State dir (override with BB_LOCAL_DIR). Prints SUPABASE_REST_URL + service key.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
DIR="${BB_LOCAL_DIR:-/private/tmp/claude-501/-Users-houstongolden-Desktop-CODE-YOU-bigbounce/0b95a65e-6790-4839-b0f3-0461f96b8061/scratchpad/pg}"
PGPORT="${PGPORT:-54329}"; RESTPORT="${RESTPORT:-3001}"
export PATH="/opt/homebrew/bin:$PATH"
mkdir -p "$DIR"
if [ ! -f "$DIR/data/PG_VERSION" ]; then
  initdb -D "$DIR/data" -U postgres --auth=trust -E UTF8 >/dev/null
fi
if ! pg_ctl -D "$DIR/data" status >/dev/null 2>&1; then
  pg_ctl -D "$DIR/data" -o "-p $PGPORT -c listen_addresses=127.0.0.1 -c unix_socket_directories=''" -l "$DIR/pg.log" -w start >/dev/null
fi
PSQL="psql -h 127.0.0.1 -p $PGPORT -U postgres -v ON_ERROR_STOP=1 -q"
if ! $PSQL -tAc "select 1 from pg_database where datname='bigbounce'" | grep -q 1; then
  $PSQL -c "create database bigbounce" >/dev/null
  $PSQL -d bigbounce -c "create role authenticator login noinherit password 'authpw'" >/dev/null
  $PSQL -d bigbounce -f "$ROOT/supabase/migrations/20261130000000_init.sql" >/dev/null
  $PSQL -d bigbounce -c "grant anon, authenticated, service_role to authenticator" >/dev/null
fi
[ -f "$DIR/jwt-secret" ] || node -e "process.stdout.write(require('crypto').randomBytes(32).toString('hex'))" > "$DIR/jwt-secret"
SECRET="$(cat "$DIR/jwt-secret")"
node -e "
const c=require('crypto'),b=o=>Buffer.from(JSON.stringify(o)).toString('base64url');
const h=b({alg:'HS256',typ:'JWT'}),p=b({role:'service_role',iss:'local',exp:4102444800});
const s=c.createHmac('sha256','$SECRET').update(h+'.'+p).digest('base64url');
process.stdout.write(h+'.'+p+'.'+s)" > "$DIR/service-role.jwt"
cat > "$DIR/postgrest.conf" <<CONF
db-uri = "postgres://authenticator:authpw@127.0.0.1:$PGPORT/bigbounce"
db-schemas = "public"
db-anon-role = "anon"
jwt-secret = "$SECRET"
server-host = "127.0.0.1"
server-port = $RESTPORT
db-max-rows = 100000
CONF
if ! curl -sf "http://127.0.0.1:$RESTPORT/" >/dev/null 2>&1; then
  nohup postgrest "$DIR/postgrest.conf" > "$DIR/postgrest.log" 2>&1 &
  echo $! > "$DIR/postgrest.pid"
  for _ in $(seq 1 30); do curl -sf "http://127.0.0.1:$RESTPORT/" >/dev/null 2>&1 && break; sleep 0.5; done
fi
echo "SUPABASE_REST_URL=http://127.0.0.1:$RESTPORT"
echo "SUPABASE_SERVICE_ROLE_KEY=$(cat "$DIR/service-role.jwt")   # also in $DIR/service-role.jwt"
echo "Postgres: postgres://postgres@127.0.0.1:$PGPORT/bigbounce"
