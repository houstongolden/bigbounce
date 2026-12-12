"""Mutation controls for the publication table. Run beside the replay logs."""
from compare_table import ENDINGS, read, check

files = read()
check(files)


def reject(name, text):
    assert text != files[name]
    try:
        check({**files, name: text})
    except (AssertionError, ValueError, IndexError):
        return
    raise AssertionError(f'Accepted invalid {name}')


for name in ENDINGS:
    reject(name, files[name].rsplit('PASS:', 1)[0])
for before, after in [('Field → proper time', 'Kinetic → proper time'),
                      ('Mixed | Cubic', 'Cubic | Mixed'),
                      ('0.409808', '0.409809'), ('0.409808', '0.4098080')]:
    reject('MANUSCRIPT.md', files['MANUSCRIPT.md'].replace(before, after))
reject('crossed-output.txt', files['crossed-output.txt'].replace('300 600000', '300 600001'))
print('PASS: rejected 8 corrupted inputs')
