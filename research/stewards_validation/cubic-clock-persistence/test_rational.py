"""Regression and rejection checks for the small rational verifier."""
import json
from pathlib import Path
from subprocess import run
import sys
from tempfile import TemporaryDirectory


def replay(source,witness,valid):
    result = run([sys.executable,'rational_check.py',str(source),str(witness)],
                 capture_output=True,text=True)
    if valid:
        assert result.returncode == 0 and 'PASS exact comparisons' in result.stdout
    else:
        assert result.returncode != 0 and 'AssertionError' in result.stderr


for suffix in ('output','calibrated'):
    replay('response-'+suffix+'.txt','two-'+suffix+'.txt',True)
with TemporaryDirectory(dir='.') as base:
    bad = Path(base)/'bad.txt'
    bad.write_text('decimal witness 0 0 0 0\n')
    replay('response-output.txt',bad,False)
    data = json.loads(Path('response-output.txt').read_text().splitlines()[-1])
    data[0][2][3] = '1'
    bad.write_text(json.dumps(data))
    replay(bad,'two-output.txt',False)
    data[0][2][3] = '0'
    data[0][2] = data[1][2]
    bad.write_text(json.dumps(data))
    replay(bad,'two-output.txt',False)
print('PASS both maps, rejected zero witness, tensor leakage and duplicate shift')
