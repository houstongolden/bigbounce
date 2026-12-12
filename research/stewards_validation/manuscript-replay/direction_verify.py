"""Check the source package against the four case rows and linked review files."""
from pathlib import Path
import tarfile
import numpy as np
import re

if not __debug__:
    raise RuntimeError('Use assertions')
with tarfile.open('direction-source.tar.gz') as t:
    assert t.getnames()==['direction.tex','angle-envelope.png','coefficient-region.png','augmented-gain.png']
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
assert len(set(proofs))==11 and all(Path(f).is_file() for f in proofs)
assert '0.35 < scaled squared speeds < 13' in Path('angle-certificate.txt').read_text()
assert '0.35 < scaled squared speeds < 13' in Path('angle-mpfr.txt').read_text()
assert 'REGION.md' in source and Path('REGION.md').is_file()
assert 'PASS: rectangle vertices 0.13 < c^2 < 16, chord t=0.016 vertex 1e-5 < c^2 < 16' in Path('coefficient-region.txt').read_text()
assert 'PASS: rectangle, t=0.016, both negative witnesses' in Path('region-mpfr.txt').read_text()
bounds = Path('odd-certificate.txt').read_text().split('amplitude bounds ')[1].splitlines()[0]
lo,hi = map(float,re.findall(r'\[([0-9.]+) ',bounds))
assert .5238 < lo < hi < 1.9082 and '0.5238' in source and '1.9082' in source
assert 'PASS: 12 manuscript values' in Path('proper-replay.txt').read_text()
assert float(Path('odd-compare.txt').read_text().split()[-1])<4.41e-10
record=Path('odd-mpfr.txt').read_text()
assert record.rstrip().endswith('PASS')
def interval(key):
    return list(map(float,record.split(key+' [')[1].split(']')[0].split(',')))
lo,hi=interval('regular amplitude')
assert .52<lo<hi<1.92 and interval('duration')[1]<1.204
assert '0.52 < R_' in source and '< 1.92' in source
field=np.loadtxt('augmented-gain.txt',skiprows=1)
proper=np.loadtxt('augmented-proper.txt',skiprows=6,max_rows=54)
assert field.shape==(54,8) and proper.shape==(54,7)
for row in field:
    other,=proper[np.all(proper[:,:3]==row[:3],axis=1)]
    np.testing.assert_allclose(row[3:6],other[3:6],rtol=1e-5,atol=0)
sample=field[(field[:,0]==45)&(field[:,1]==1e-8),5]
assert abs(max(sample)-191589)<.5 and abs(min(sample)-7.32)<.005
print("Four archived inputs, four gain rows, eleven supplement links and six interval receipts passed")
