#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p .audit
export SOURCE_DATE_EPOCH=1796342400 FORCE_SOURCE_DATE=1
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=.audit note.tex > .audit/build.txt
pdflatex -interaction=nonstopmode -halt-on-error -output-directory=.audit note.tex >> .audit/build.txt
if grep -E 'Overfull|undefined|^!' .audit/note.log; then exit 1; fi
pdftotext -bbox .audit/note.pdf .audit/boxes.html
python3 - <<'PY'
import xml.etree.ElementTree as ET
from pathlib import Path
import re
xml=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', Path('.audit/boxes.html').read_text())
pages=ET.fromstring(xml).findall('.//{*}page')
assert len(pages)==3
for index,page in enumerate(pages,1):
    words=page.findall('.//{*}word')
    left=min(float(w.get('xMin')) for w in words)
    right=max(float(w.get('xMax')) for w in words)
    print(f'Page {index}: {len(words)} words, x extent {left:.1f}–{right:.1f} pt')
    assert 55 < left < right < float(page.get('width'))-55
PY
pdftoppm -scale-to 900 -png .audit/note.pdf .audit/page
cp .audit/note.pdf note.pdf
