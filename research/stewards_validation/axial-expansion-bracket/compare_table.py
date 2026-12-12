"""Check all printed root digits and the endpoint ordering against replay logs."""
from pathlib import Path
from decimal import Decimal as D
import re

if not __debug__:
    raise RuntimeError('Run with assertions')
matched = Path('certificate.txt').read_text().split('clock kinetic X\n')[1].split('clock field\n')
other = Path('crossed-output.txt').read_text().splitlines()
proper = Path('proper-band-output.txt').read_text().splitlines()
table = [line.split('|') for line in Path('MANUSCRIPT.md').read_text().splitlines() if '→' in line and '0.' in line]
assert len(table) == 5


def bounds(line):
    (x, e), (y, f) = re.findall(r'\[([.\d]+) \+/- ([.\de-]+)\]', line)[:2]
    return D(x)-D(e), D(y)+D(f)


for col, a in enumerate(('300', '0'), 2):
    def row(lines, prefix):
        result, = [s for s in lines if s.startswith(prefix)]
        return result

    kinetic, field = [tuple(map(D, row(log.splitlines(), 'model ('+a+',').split("'")[1::2]))
                      for log in matched]
    fx, xf = [bounds(row(other, a+' '+c)) for c in
              (('600000 field', '600000 X') if a == '300' else ('2000000 field', '2000000 X'))]
    intervals = [bounds(row(proper, 'reference ('+a+',')), fx, kinetic, field, xf]
    for i, (lo, hi) in enumerate(intervals):
        assert lo < hi and (i == 0 or intervals[i-1][1] < lo)
        printed = D(table[i][col].strip())
        assert round(lo, 6) == printed == round(hi, 6)
    print(a, 'ordered, six digits verified')
