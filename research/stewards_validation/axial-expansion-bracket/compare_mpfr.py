"""Check MPFR enclosures against the separate Arb certificates and printed table."""
from compare_table import D, Path, bounds, check, read, re, row


def verify(text):
    files = read()
    check(files)
    assert text.splitlines()[-1] == 'PASS: both models, three ordered roots each'
    logs = files['certificate.txt'].split('clock kinetic X\n')[1].split('clock field\n')
    proper = files['proper-band-output.txt'].splitlines()
    table = files['MANUSCRIPT.md'].split('## Supplementary table\n')[1]
    cells = [s.split('|') for s in table.splitlines() if s.startswith("| ")][2:]
    parts = re.split(r' model (\d+)\n', text)
    assert parts[1::2] == ['600000', '2000000']
    for col, (a, section) in enumerate(zip(('300','0'), parts[2::2], strict=True), 2):
        model = f'({a}, {parts[2*col-3]}'
        ref = [bounds(row(proper,'reference '+model+') '))]
        for log in logs:
            ref.append(tuple(map(D,row(log.splitlines(),'model '+model+',').split("'")[1::2])))
        lines = section.splitlines()
        assert sum(s.startswith('r ') for s in lines) == 3
        for k,(left,right) in enumerate(ref):
            assert lines[2*k].startswith(f'clock {k} value ')
            lo,hi = map(D,lines[2*k+1].removeprefix('r [').removesuffix(']').split(', '))
            assert max(lo,left) < min(hi,right)
            assert round(lo,6) == D(cells[(0,2,3)[k]][col]) == round(hi,6)


if __name__ == '__main__':
    verify(Path('mpfr-output.txt').read_text())
    print('PASS: six intersecting independent arithmetic enclosures and six decimal places')
