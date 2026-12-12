"""Verify each displayed number against the two fresh integrations."""
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parent
text=(root/'restart-note.tex').read_text()
table=text.split(r'\midrule')[1].split(r'\bottomrule')[0].strip().splitlines()
assert len(table)==6
seen=set()
for file in ('quintic.txt','restart.txt'):
    lines=iter((Path(sys.argv[1])/file).read_text().splitlines())
    for line in lines:
        rule='canonical'
        if line.startswith('rule '):
            rule=line.split()[1]
            line=next(lines)
        method,_,entry,*_=line.split()
        rows=[list(map(float,next(lines).split())) for _ in range(6)]
        if entry=='0.0':
            col={'canonical':2,'kinetic':3,'expansion':4}[rule]
            for data,row in zip(rows,table,strict=True):
                cells=[part.strip().strip('$') for part in row.rstrip('\\').split('&')]
                assert len(cells)==5
                assert data[0]==(0 if cells[0]=='Instant' else float(cells[0]))
                assert cells[1]==format(data[1],'.4f')
                assert cells[col]==format(data[-1],'+.5f')
            seen.add((method,rule))
        elif entry=='kinetic' and rule=='expansion':
            assert rows[2][0]==.0005 and '$'+format(rows[2][-1],'+.5f')+'$' in text
            seen.add((method,'exception'))
assert seen=={(m,r) for m in ('DOP853','Radau') for r in ('canonical','kinetic','expansion','exception')}
print('PASS table and exception, both solvers')
