"""Check the source package against the four case rows and linked review files."""
from pathlib import Path
import tarfile
import numpy as np
import re

if not __debug__:
    raise RuntimeError('Use assertions')
with tarfile.open('direction-source.tar.gz') as t:
    assert t.getnames()==['direction.tex','angle-envelope.png','coefficient-region.png']
    for f in t.getnames():
        assert t.extractfile(f).read()==Path(f).read_bytes()
source = Path('direction.tex').read_text()
rows = np.loadtxt('finite-control.txt',skiprows=2)
table = source.split(r'\begin{tabular}')[1].split(r'\end{tabular}')[0]
count = 0
for line in table.splitlines():
    if not line or not line[0].isdigit():
        continue
    raw = line.split(chr(92))[0].replace(',','')
    ratio,metric,small,large = map(float,raw.split('&'))
    row, = rows[(rows[:,0]==90)&(rows[:,1]==ratio)]
    assert abs(row[2]-metric)<.005 and abs(row[3]-small)<.005
    assert abs(row[5]-large)<(.5 if large>10000 else .005)
    count += 1
assert count==4
proofs = re.findall(r'\\texttt\{([A-Z-]+\.md)\}',source)
assert len(proofs)==5 and all(Path(f).is_file() for f in proofs)
assert '0.35 < scaled squared speeds < 13' in Path('angle-certificate.txt').read_text()
assert '0.35 < scaled squared speeds < 13' in Path('angle-mpfr.txt').read_text()
assert 'REGION.md' in source and Path('REGION.md').is_file()
assert 'PASS: rectangle vertices 0.13 < c^2 < 16, chord t=0.016 vertex 1e-5 < c^2 < 16' in Path('coefficient-region.txt').read_text()
assert 'PASS: rectangle, t=0.016, both negative witnesses' in Path('region-mpfr.txt').read_text()
print("Three archived inputs, four gain rows, five supplement links and four interval receipts passed")
