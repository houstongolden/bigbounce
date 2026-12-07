#!/bin/sh
set -eu
seed=/mnt/hubify-fixture
test "$(ls -A /sys/class/net)" = lo
test "$(wc -l </proc/net/route)" = 1
echo "35471998152191ef809418ce5bf61f8fc5f209e5e3be05b48bdc4949fdb3e726  $seed/lean.zst" | sha256sum -c -
stage=$(mktemp -d /var/tmp/hubify-producer.XXXXXX)
trap 'rm -rf -- "$stage"' EXIT
chmod 755 "$stage"
tar --zstd -xf "$seed/lean.zst" -C "$stage"
toolchain="$stage/lean-4.36.0-linux_aarch64"
id proof-fixture >/dev/null 2>&1 || useradd --system --user-group --no-create-home proof-fixture
install -d -o proof-fixture -g proof-fixture -m 0700 "$stage/io"
systemd-run --unit hubify-producer-acceptance --collect --wait --pipe --uid=proof-fixture \
  -p MemoryMax=1536M -p TasksMax=64 -p CPUQuota=175% -p RuntimeMaxSec=450 -p KillMode=control-group \
  --setenv=HUBIFY_TEST_MARKER=outside-sandbox \
  /bin/sh "$seed/worker.sh" "$toolchain" "$stage/io"
tar --sort=name --mtime=@0 --owner=0 --group=0 -czf "$stage/exact-evidence.tar.gz" -C "$stage/io" \
  Challenge/export.ndjson Challenge/production.json \
  Solution/export.ndjson Solution/production.json verified.json wrong-verdict.json omitted-axiom.json
printf 'HUBIFY_EXACT_EVIDENCE_SHA256='
sha256sum "$stage/exact-evidence.tar.gz" | cut -d' ' -f1
printf 'HUBIFY_EXACT_EVIDENCE_BASE64='
base64 -w 0 "$stage/exact-evidence.tar.gz"
printf '\n'
