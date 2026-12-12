"""Check proposed manuscript numbers against immutable calculation receipts."""
from decimal import Decimal as D
from pathlib import Path
from pinned_input import read
import re

if not __debug__:
    raise RuntimeError('Assertions required')
base=Path(__file__).resolve().parent
def source(ref,path):
    return read(ref,'research/stewards_validation/'+path).decode()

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

revision='a47440c28b36d6cd55ebd9dbc6025a19ba80098a'
for manuscript in (axial,cubic):
    assert revision+'/research/stewards_validation/manuscript-replay/ROBUSTNESS.md' in manuscript
fixed=source(revision,'manuscript-replay/fixed-clocks.txt')
intervals=source(revision,'axial-expansion-bracket/mpfr-output.txt')
bounds=re.findall(r'^r \[(.*?), (.*?)\]',intervals,re.M)
roots=[D(x) for line in fixed.splitlines() if line.startswith('4096 ') for x in line.split()[2:]]
assert '4096' in axial and len(roots)==len(bounds)==6
for x,(lo,hi) in zip(roots,bounds):
    assert D(lo)<=x<=D(hi) and f'{x:.6f}' in axial
scan=source(revision,'manuscript-replay/wave-scan.txt').splitlines()
cuts=[line.split() for line in scan if line.startswith('cut ')]
assert len(cuts)==4 and [D(row[1]) for row in cuts]==list(map(D,['-.08','-.04','-.020392528009','0']))
def printed(value):
    mantissa,exponent=f'{D(value):.4e}'.split('e')
    assert mantissa+r'\times10^{'+str(int(exponent))+'}' in cubic
for row in cuts:
    printed(row[5])
printed(cuts[2][9])
zero=next(line.split() for line in scan if line.startswith('near carried zero'))
assert f'{D(zero[4]):.6f}' in cubic
offsets=[line.split() for line in scan if line.startswith('offset ')]
assert [D(row[1]) for row in offsets]==[D('-1e-5'),D('1e-5')]
assert D(offsets[0][3])<0<D(offsets[1][3])
for row in offsets:
    printed(row[5])
print('PASS: six fixed-step enclosures, four restarts, phase maximum and sign reversal.')

# Independent grid check. A homogeneous cubic on the unit circle has
# frequencies 1 and 3. Bound interpolation error at a stationary maximum
# by half the second derivative bound times the squared half-grid spacing.
import math
vectors=[[float(x) for x in line.split()[2:]] for line in scan if line.startswith('delta coefficients ')]
assert len(vectors)==len(cuts)
n=65536
for row,(a,b,c,d) in zip(cuts,vectors):
    def response(t):
        x,y=math.cos(t),math.sin(t)
        return ((a*x+b*y)*x+c*y*y)*x+d*y**3
    grid=max(abs(response(i*math.pi/n)) for i in range(n))
    # Each product has three factors with derivatives bounded by one.
    curvature=9*sum(map(abs,(a,b,c,d)))
    slack=2e-9*grid  # includes decimal rounding in the archived output
    peak=float(row[9])
    assert grid-slack <= peak <= grid+curvature*(math.pi/n)**2/8+slack
    assert abs(abs(response(float(row[11])))-peak)<slack
print('PASS: all four rounded extrema agree with a dense angular grid.')
proper_revision='b2835515082150ff1b8546bbc555f2256f09948d'
assert proper_revision in cubic
runs=source(proper_revision,'manuscript-replay/proper-phase.txt').splitlines()
assert [x.split()[3:] for x in runs if x.startswith('python-flint')]==[
    ['28','digits','45'],['36','digits','65']]
angles=[line.split() for line in runs if line.startswith('angle ')]
edges=[line.split() for line in runs if line.startswith('bracket ')]
assert len(angles)==len(edges)==6
assert angles[:3]==angles[3:] and edges[:3]==edges[3:]
for (_,t,_,carry,_,delta),(_,left,right) in zip(angles,edges):
    assert D(left)*D(right)<0 and abs(D(carry))<D('6e-15')
    fields=[f'{D(t):+.6f}',*(f'{D(x)*10**10:+.5f}' for x in [left,right,delta])]
    assert ' & '.join('$'+x+'$' for x in fields) in cubic
print('PASS: proper-time sign brackets and matched differences at both Taylor orders.')

prep_revision="a9686f86b111e3b710379a1c01aa9a5e96083beb"
prep=source(prep_revision,"manuscript-replay/preparation.txt").splitlines()
assert len(prep)==8 and prep_revision in cubic
for i,line in enumerate(prep):
    row=line.split()
    assert row[0]==("DOP853","Radau")[i%2]
    assert D(row[1])==([D(0)]+[D(t[1]) for t in angles[:3]])[i//2]
    assert D(row[3])<D("1e-12") and D(row[5])<D("9e-15")
    assert abs(D(row[-3]))>D("0.001")
    if i<2:
        assert f"({D(row[-4]):.6f},{D(row[-3]):.6f})" in cubic
print("PASS: early preparation contrast for both solvers and all four phases.")

history='cb3a7ef6c620bb6e2a7b52e7b156cbb4c01b99d6'
assert history in cubic
records=source(history,'manuscript-replay/early_paths.txt').splitlines()
assert len(records)==26
for start in (0,13):
    block=records[start:start+13]
    assert block[0].split()[1:4] in (['DOP853','forward','Radau'],['Radau','forward','DOP853'])
    for i,name in enumerate(('kinetic','expansion','midpoint')):
        row=block[2+3*i].split()
        assert row[0]==name and D(row[2])<D('1e-10') and D(row[4])<D('1e-10')
        assert f'Q(0)={D(row[6]):.6f}' in cubic
        area=D(block[4+3*i].split()[4])
        assert f'${area*10**7:.6f}$ & ${D(row[8]):+.6f}$' in cubic
    jump=D(block[11].split()[-1])
    assert f'{jump*10**6:.5f}'+r'\times10^{-6}' in cubic
    cross=block[12].split()
    assert f'{D(cross[2]):.6f}' in cubic and abs(D(cross[-1]))<D('1e-6')
assert records[0].split()[1]!=records[13].split()[1]
logs=source(history,'manuscript-replay/restart.txt').splitlines()
checks=set()
for i,row in enumerate(logs):
    if row.startswith('rule ') and row.split()[4]=='0.0':
        measure=logs[i+5].split()
        assert D(measure[0])==D('0.001') and D(measure[-1])<0
        checks.add((row.split()[1],logs[i+1].split()[0]))
assert len(checks)==4
print('PASS: uninterrupted states, area jump, interpolated zero and window sensitivity.')

assert r'R=-{\cal D}/E_2' in axial and r'-E_2/w_{\rm in}>0' in axial
norms=[s.split() for s in (base/'early_paths.txt').read_text().splitlines() if s.startswith('norms ')]
assert [r[1] for r in norms]==['kinetic','expansion','midpoint']*2
for row in norms:
    c,m,g,dc,dm,dg=map(D,row[-6:])
    assert dc>0 and dm>0
    for value in (c,m,g):
        assert format(value*10**5,'.3f') in cubic
    if row[1]!='midpoint':
        power=7 if row[1]=='kinetic' else 6
        assert format(dg*10**power,'+.3f')+r'\times10^{-'+str(power)+'}' in cubic
bg=[line.split() for line in (base/'background-check.txt').read_text().splitlines()]
assert len(bg)==4
for a,b in zip(bg[:2],bg[2:]):
    assert a[0]=='baseline' and b[0]=='refined' and a[1]==b[1]
    assert format((D(b[5])-D(a[5]))*10**12,'.1f')=='2.9'
    assert all(format(D(row[7])*10**10,'.4f')=='4.7071' for row in (a,b))
print('PASS: kernel normalization, norm derivatives and background sensitivity.')

windows=(base/'window-results.txt').read_text().splitlines()
def matching(prefix):
    rows=[line.split() for line in windows if line.startswith(prefix)]
    assert len(rows)==2
    return rows
for row in matching('direct 0.001 '):
    k,q,e,r=map(D,row[2:])
    assert q<0 and r<0
    assert format(k*10**7,'.3f')+r'\times10^{-7}' in cubic
    assert format(e*10**6,'+.3f')+r'\times10^{-6}' in cubic
for prefix,places in [('ratio zero ',8),('early gap root ',6),('density 4 left ',8)]:
    for row in matching(prefix):
        assert format(D(row[-1]),'.%df'%places) in cubic
for row in matching('past 0.005 '):
    assert D(row[2])>0 and D(row[4])>0
for i,sign in [('4',-1),('6',1)]:
    for row in matching('density '+i+' paired '):
        assert row[-1]=='zeros' and all(sign*D(x)>0 for x in row[4:6])
metrics=(base/'metric-results.txt').read_text().splitlines()
assert len(metrics)==4 and all(D(row.split()[6])>10**9 and D(row.split()[7])>0 for row in metrics)
print('PASS: absolute and relative derivatives, metric thresholds and window crossings.')
