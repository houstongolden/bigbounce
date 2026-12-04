#!/bin/sh
set -eu
cd "$(dirname "$0")"
base=https://data.desi.lbl.gov/public/dr1/survey/catalogs/dr1/LSS/iron/LSScats/v1.5
curl -fsSL "$base/dr1_survey_catalogs_dr1_LSS_iron_LSScats_v1.5.sha256sum" > official.sha256
for cap in NGC SGC; do
  file="QSO_${cap}_0_clustering.ran.fits"
  expected=$(awk -v f="$file" '$2==f {print $1}' official.sha256)
  test "${#expected}" -eq 64
  if [ ! -f "$file" ]; then
    curl -fLsS --retry 3 -C - "$base/$file" -o "$file.partial"
    printf '%s  %s\n' "$expected" "$file.partial" | shasum -a 256 -c -
    mv "$file.partial" "$file"
  else
    printf '%s  %s\n' "$expected" "$file" | shasum -a 256 -c -
  fi
done
