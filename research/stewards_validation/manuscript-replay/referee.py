"""Offline checks. Each expensive stage is separately selectable."""
import argparse,hashlib,os,re,shlex,subprocess,sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('Assertions required')
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('stage',choices=['verify','axial','cubic','preparation','restart','pullback','windows','papers','all'])
parser.add_argument('output',type=Path,help='fresh output directory')
args=parser.parse_args()
for line in (root/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split('  ',1)
    if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
        raise SystemExit('Checksum mismatch: '+name)
out=args.output.resolve()
out.mkdir()
os.environ.update(PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR=str(out/'mpl'))
python=[sys.executable,'-B']

def run(name,cmd,cwd=root):
    print('Running',name,flush=True)
    path=out/(name+'.txt')
    with path.open('wb') as log:
        subprocess.run(cmd,cwd=cwd,stdout=log,check=True)
    return path.read_text()

def active(stage):
    return args.stage in (stage,'all')

run('receipts',python+['check_candidates.py'])
if active('axial'):
    for source in ['fixed_clocks','mpfr_check']:
        cmd=['c++','-O3','-std=c++17',source+'.cpp','-o',str(out/source)]
        if source=='mpfr_check':
            cmd+=shlex.split(subprocess.check_output(['pkg-config','--cflags','--libs','mpfr','gmp'],text=True))
        run(source+'-compile',cmd)
    fixed=run('fixed',[out/'fixed_clocks'])
    mpfr=run('intervals',[out/'mpfr_check'])
    bounds=re.findall(r'^r \[(.*?), (.*?)\]',mpfr,re.M)
    xs=[float(x) for line in fixed.splitlines() if line.startswith('4096 ') for x in line.split()[2:]]
    assert len(xs)==len(bounds)==6 and 'PASS: both models' in mpfr
    for x,(lo,hi) in zip(xs,bounds):
        assert float(lo)<=x<=float(hi) and f'{x:.6f}' in (root/'axial.tex.in').read_text()
if active('cubic'):
    for order,digits in [('28','45'),('36','65')]:
        replay=run('proper-'+order,python+['proper_phase.py',order,digits])
        assert replay in (root/'proper-phase.txt').read_text()
    cwd=root/'frozen/190a13522684c3ae56db82bf087698e926ee631a/research/stewards_validation/cubic-clock-persistence'
    scan=run('field',python+[root/'wave_scan.py','refined'],cwd)
    def rows(text):
        return [line.split() for line in text.splitlines() if line.startswith('carried zero mod pi')]
    actual,expected=rows(scan),rows((root/'wave-scan.txt').read_text())
    assert len(actual)==len(expected)==3
    for a,b in zip(actual,expected):
        assert abs(float(a[4])-float(b[4]))<1e-8 and abs(float(a[6])-float(b[6]))<1e-17
if active('preparation'):
    wave=root/'frozen/190a13522684c3ae56db82bf087698e926ee631a/research/stewards_validation/cubic-clock-persistence'
    for mode in ('baseline','refined'):
        run('background-'+mode,python+[root/'background_check.py',mode],wave)
    cwd=root/'frozen/190a13522684c3ae56db82bf087698e926ee631a/research/stewards_validation/cubic-clock-persistence'
    result=run('preparation',python+[root/'preparation.py','refined'],cwd)
    records=result.splitlines()
    expected=(root/'preparation.txt').read_text().splitlines()
    assert len(records)==len(expected)==8
    for line,ref in zip(records,expected):
        row=line.split()
        assert row[:2]==ref.split()[:2]
        assert float(row[3])<1e-12 and float(row[5])<1e-10
        for value,target in zip(row[-4:],ref.split()[-4:]):
            assert abs(float(value)-float(target))<1e-11
if active('pullback'):
    cwd=root/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence'
    fresh=run('early_paths',python+[root/'quintic.py','refined','pullback'],cwd)
    roots=[row.split() for row in fresh.splitlines() if row.startswith('interpolated zero')]
    assert len(roots)==2
    for row in roots:
        assert abs(float(row[2])-.19614112)<1e-6
        assert abs(float(row[5])-6.9683074e-7)<1e-12
        assert abs(float(row[-1]))<1e-6
if active('restart'):
    import math,shutil
    cwd=root/'frozen/e97a5ee4ccb70d3f9ec96777b2852219bd77484f/research/stewards_validation/cubic-clock-persistence'
    command=python+[root/'quintic.py','refined']
    run('conditioning',command+['conditioning'],cwd)
    for name,flags in [('quintic',[]),('restart',['compare'])]:
        actual=run(name,command+flags,cwd).splitlines()
        expected=(root/(name+'.txt')).read_text().splitlines()
        for line,reference in zip(actual,expected,strict=True):
            for token,target in zip(line.split(),reference.split(),strict=True):
                try:
                    value=float(target)
                except ValueError:
                    assert token==target,(name,token,target)
                else:
                    assert math.isclose(float(token),value,rel_tol=3e-5,abs_tol=1e-12),(name,token,target)
    # The comparison script reads its siblings. Use fresh runs, never the frozen examples.
    shutil.copyfile(root/'compare_rules.py',out/'compare_rules.py')
    run('signs',python+[out/'compare_rules.py'],out)
    run('note',python+[root/'check_note.py',out])
if active('windows'):
    fresh=run('windows',python+['window_gap.py',root,out])
    reference=(root/'window-results.txt').read_text()
    import math
    for line,stored in zip(fresh.splitlines(),reference.splitlines(),strict=True):
        for value,expected in zip(line.split(),stored.split(),strict=True):
            try:
                target=float(expected)
            except ValueError:
                assert value==expected
            else:
                # The derivative evaluated at the fitted zero can round to either sign.
                tol=1e-8 if line.startswith('direct 0.000') and expected==stored.split()[-1] else 1e-13
                assert math.isclose(float(value),target,rel_tol=2e-4,abs_tol=tol),(value,target)
if active('papers'):
    run('build',python+['candidates.py',out/'papers'])
    for kind,slug in [('axial','axial-constraint-transfer'),('cubic','cubic-boundary-response')]:
        pdf=out/'papers'/slug/'main.pdf'
        original=root/(kind+'-review.pdf')
        if pdf.read_bytes()!=original.read_bytes():
            raise SystemExit('PDF bytes differ. Inspect toolchain, timestamps and rendered pages for '+kind)
print('PASS',args.stage)
