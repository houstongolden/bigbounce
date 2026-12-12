"""Check the five endpoint pairs against complete interval replay logs."""
from decimal import Decimal as D
from pathlib import Path
import re

LABELS = ('Field → proper time', 'Field → kinetic', 'Kinetic → kinetic',
          'Field → field', 'Kinetic → field')
ENDINGS = {
    'certificate.txt': 'PASS: one simple expansion bracket zero per model for 0 < r <= 1',
    'crossed-output.txt': 'PASS: one simple root for each crossed pair on the full band',
    'proper-band-output.txt': 'PASS: exactly one simple proper-time zero per model at every tested exit',
}


def bounds(line):
    (x, e), (y, f) = re.findall(r'\[([.\d]+) \+/- ([.\de-]+)\]', line)[:2]
    return D(x)-D(e), D(y)+D(f)


def row(lines, prefix):
    result, = [s for s in lines if s.startswith(prefix)]
    return result


def check(files):
    if not __debug__:
        raise RuntimeError('Run with assertions')
    for name, end in ENDINGS.items():
        assert files[name].splitlines()[-1] == end, f'Incomplete {name}'
    matched = files['certificate.txt'].split('clock kinetic X\n')[1].split('clock field\n')
    other = files['crossed-output.txt'].splitlines()
    proper = files['proper-band-output.txt'].splitlines()
    section = files['MANUSCRIPT.md'].split('## Supplementary table\n')[1].split('\n## ')[0]
    header, _, *table = [[cell.strip() for cell in line[1:-1].split('|')]
                         for line in section.splitlines() if line.startswith('|') and line.endswith('|')]
    assert header == ['Entry → exit', 'Mixed', 'Cubic'], header
    assert tuple(r[0] for r in table) == LABELS and all(len(r) == 3 for r in table)
    for col, (a, b) in enumerate((('300', '600000'), ('0', '2000000')), 1):
        model = f'({a}, {b}'
        kinetic, field = [tuple(map(D, row(log.splitlines(), 'model '+model+',').split("'")[1::2]))
                          for log in matched]
        fx, xf = [bounds(row(other, f'{a} {b} {label} ')) for label in ('field to X', 'X to field')]
        intervals = [bounds(row(proper, 'reference '+model+') ')), fx, kinetic, field, xf]
        for i, (lo, hi) in enumerate(intervals):
            assert 0 < lo < hi <= 1 and (i == 0 or intervals[i-1][1] < lo)
            printed = table[i][col]
            assert re.fullmatch(r'0\.\d{6}', printed)
            assert round(lo, 6) == D(printed) == round(hi, 6), (header[col], LABELS[i])


def read():
    return {name: Path(name).read_text() for name in (*ENDINGS, 'MANUSCRIPT.md')}


if __name__ == '__main__':
    check(read())
    print('PASS: 10 ordered roots, endpoint labels, model pairs and six decimal places')
