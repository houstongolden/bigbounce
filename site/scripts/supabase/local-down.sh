#!/usr/bin/env bash
set -euo pipefail
DIR="${BB_LOCAL_DIR:-/private/tmp/claude-501/-Users-houstongolden-Desktop-CODE-YOU-bigbounce/0b95a65e-6790-4839-b0f3-0461f96b8061/scratchpad/pg}"
export PATH="/opt/homebrew/bin:$PATH"
[ -f "$DIR/postgrest.pid" ] && kill "$(cat "$DIR/postgrest.pid")" 2>/dev/null || true
pg_ctl -D "$DIR/data" stop -m fast 2>/dev/null || true
echo "stopped (data kept in $DIR; rm -rf it to reset)"
