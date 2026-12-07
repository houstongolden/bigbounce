#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export PATH="/opt/homebrew/opt/postgresql@15/bin:$PATH"
scratch=$(mktemp -d "$PWD/pg.XXXXXX")
trap 'pg_ctl -D "$scratch/data" -m fast -w stop >/dev/null 2>&1 || true; rm -f "$scratch/ca.key" "$scratch/server.key" "$scratch/server.csr"' EXIT
export PGHOST="$scratch" PGUSER=postgres PGDATABASE=postgres NODE_ENV=test
export PGPORT=$(python3 -c 'import socket;s=socket.socket();s.bind(("127.0.0.1",0));print(s.getsockname()[1]);s.close()')
unset PGSERVICE PGPASSWORD PGHOSTADDR
initdb -D "$scratch/data" -A trust -U postgres --no-locale >/dev/null
openssl req -x509 -newkey rsa:2048 -nodes -keyout "$scratch/ca.key" -out "$scratch/ca.crt" -days 2 -subj '/CN=Hubify local test CA' >/dev/null 2>&1
openssl req -newkey rsa:2048 -nodes -keyout "$scratch/server.key" -out "$scratch/server.csr" -subj '/CN=localhost' >/dev/null 2>&1
printf '%s\n' 'subjectAltName=DNS:localhost' 'extendedKeyUsage=serverAuth' > "$scratch/server.ext"
openssl x509 -req -in "$scratch/server.csr" -CA "$scratch/ca.crt" -CAkey "$scratch/ca.key" -CAcreateserial -out "$scratch/server.crt" -days 2 -extfile "$scratch/server.ext" >/dev/null 2>&1
cat > "$scratch/data/pg_hba.conf" <<'HBA'
local all postgres trust
hostssl all all 127.0.0.1/32 scram-sha-256
hostnossl all all 127.0.0.1/32 reject
HBA
cat >> "$scratch/data/postgresql.conf" <<CONF
listen_addresses = '127.0.0.1'
port = $PGPORT
unix_socket_directories = '$scratch'
ssl = on
ssl_cert_file = '$scratch/server.crt'
ssl_key_file = '$scratch/server.key'
password_encryption = 'scram-sha-256'
CONF
pg_ctl -D "$scratch/data" -l "$scratch/postgres.log" -w start >/dev/null
psql -Xq -v ON_ERROR_STOP=1 -c 'create role anon; create role authenticated; create role service_role'
fixtures="$HOME/Code/science-stewards/lean-scalar-gap-checkpoint"
for version in 20261204081000_research_run_checkpoints 20261204082000_research_reader 20261204180000_research_worker_lease; do
 psql -Xq -v ON_ERROR_STOP=1 -f "$fixtures/$version.sql"
done
psql -Xq -v ON_ERROR_STOP=1 -f scripts/research-worker/checkpoint-artifacts.sql
/opt/homebrew/bin/node acceptance.mjs
