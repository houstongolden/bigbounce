"""Check proposed manuscript numbers against immutable calculation receipts."""
from decimal import Decimal as D
from pathlib import Path
import subprocess
import re

if not __debug__:
    raise RuntimeError('Assertions required')
base=Path(__file__).resolve().parent
def source(ref,path):
    return subprocess.check_output(['git','show',ref+':research/stewards_validation/'+path],cwd=base,text=True)

axial=(base/'axial.tex.in').read_text()
cubic=(base/'cubic.tex.in').read_text()
table=source('8a2f8f25c8fc4d68ac7bdcfdccf071020a7d0d60','axial-expansion-bracket/MANUSCRIPT.md')
rows=[l.split('|') for l in table.splitlines() if re.match(r'^\| (Field|Kinetic) → ',l)]
assert len(rows)==5
for j in (2,3):
    assert [rows[i][j].strip() for i in (0,2,3)]==sorted(rows[i][j].strip() for i in (0,2,3))
    for i in (0,2,3):
        assert rows[i][j].strip() in axial
def receipt(name):
    return source('190a13522684c3ae56db82bf087698e926ee631a','cubic-clock-persistence/'+name).splitlines()
direct=receipt('matched-curvature.txt')
diff=receipt('matched-difference.txt')
def values(lines,prefix,col):
    v=[D(l.split()[col]) for l in lines if l.startswith(prefix)]
    assert len(v)==2
    return v
for i,method in enumerate(('DOP853','Radau')):
    start=D(next(l for l in direct if l.startswith(method)).split()[-2])
    carry=values(direct,'carry ',-1)[i]
    reset=values(direct,'reset ',-1)[i]
    pair=next(l for l in diff if l.startswith(method+' pair ')).split()
    assert f'{100*start/(carry-reset):.4f}'=='99.9973' in cubic
    assert f'{carry/reset:.1f}'=='446.6' in cubic
    assert f'{D(pair[4])*10**10:.4f}'=='4.7071' in cubic
    assert f'{D(pair[-1]):.3f}'=='0.241' in cubic
    assert f'{-100*values(diff,"cancel value",-2)[i]:.2f}'=='31.51' in cubic
    result=next(l for l in diff if l.startswith(method+' full cancellation')).split()
    assert abs(D(result[-2]))<D('7e-15')
    assert f'{D(result[-1])*10**8:.4f}'=='-3.5264' in cubic
print('PASS: six matched roots, both solver receipts, gap, ratios and slope.')
