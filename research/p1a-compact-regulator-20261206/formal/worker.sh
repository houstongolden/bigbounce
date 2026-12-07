#!/bin/sh
set -eu
toolchain="$1"
out="$2"
seed=/mnt/hubify-fixture
name=hubify_scalar_gap_no_unit
digest() { line=$(sha256sum "$1") || return 1; printf '%s\n' "${line%% *}"; }
produce() {
  input="$1"
  module="$2"
  dest="$3"
  python3 "$seed/tools/produce_lean_export.py" --toolchain "$toolchain" \
    --lean-sha256 "$(digest "$toolchain/bin/lean")" \
    --leanexport-sha256 "$(digest "$toolchain/bin/leanexport")" \
    --source "$input" --source-sha256 "$(digest "$input")" \
    --module "$module" --theorem "$name" --allow-axiom propext \
    --allow-axiom Classical.choice --allow-axiom Quot.sound --out "$dest"
}
verify() {
  solution="$1"
  dest="$2"
  shift 2
  python3 "$seed/tools/verify_lean_export.py" --lake "$toolchain/bin/lake" --theorem "$name" \
    --challenge "$out/Challenge/export.ndjson" \
    --challenge-sha256 "$(digest "$out/Challenge/export.ndjson")" \
    --solution "$solution" --solution-sha256 "$(digest "$solution")" --out "$dest" "$@"
}
for module in Challenge Solution; do
  name_on_disk=$(printf "%s" "$module" | tr "[:upper:]" "[:lower:]")
  produce "$seed/lean/$name_on_disk.lean" "$module" "$out/$module"
done
produce "$seed/lean/solution.lean" Solution "$out/Solution-replay"
cmp "$out/Solution/export.ndjson" "$out/Solution-replay/export.ndjson"
verify "$out/Solution/export.ndjson" "$out/verified.json" --allow-axiom propext \
  --allow-axiom Classical.choice --allow-axiom Quot.sound
produce "$seed/lean/wrong_statement.lean" Solution "$out/Wrong"
set +e
verify "$out/Wrong/export.ndjson" "$out/wrong-verdict.json" --allow-axiom propext \
  --allow-axiom Classical.choice --allow-axiom Quot.sound
wrong_status=$?
verify "$out/Solution/export.ndjson" "$out/omitted-axiom.json" --allow-axiom propext \
  --allow-axiom Quot.sound
axiom_status=$?
set -e
test "$wrong_status" -ne 0 && test "$axiom_status" -ne 0
python3 - "$out" <<'PY'
import json,sys
from pathlib import Path
out=Path(sys.argv[1])
for key, path in (
    ("CHALLENGE", "Challenge/production.json"), ("SOLUTION", "Solution/production.json"),
    ("ACCEPTED", "verified.json"), ("WRONG_STATEMENT", "wrong-verdict.json"),
    ("OMITTED_AXIOM", "omitted-axiom.json"),
):
    print("HUBIFY_SCALAR_"+key+"="+json.dumps(json.loads((out/path).read_text()),separators=(",",":")))
PY
