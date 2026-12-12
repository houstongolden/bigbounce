"""Independent constrained projection on the decimal exit pairs, without eigenspaces."""
from pathlib import Path
import mpmath as m

m.mp.dps = 55
lines = Path(__file__).with_name('exit-budget.txt').read_text().splitlines()
assert len(lines)==38
worst = 0
for start in (0,19):
    raw = m.matrix([list(map(m.mpf,line.split())) for line in lines[start+1:start+4]])
    raw[2,0],raw[2,1] = raw[1,0],raw[1,1]
    q2 = m.norm(raw[0,:2]-raw[1,:2])**2/m.norm(raw[0,:2])**2
    for i,ids in enumerate(((0,1),(0,2),(0,1,2))):
        H = (m.matrix([[1-q2,-1],[-1,1]]) if i<2 else
             m.matrix([[0,1,-1],[1,-1,0],[-1,0,1]]))
        for j in range(4):
            eps,reference,*_ = map(m.mpf,lines[start+5+5*i+j].split())
            Y = m.matrix([[raw[k,l]+eps**2*raw[k,l+2] for l in range(2)] for k in ids])
            def trial(t):
                A = m.eye(len(ids))+t*H
                m.cholesky(A)
                W = A**-1*Y
                return m.fdot(W,H*W),m.norm(W-Y)
            lo,hi = m.mpf('-.1'),m.mpf('.1')
            assert trial(lo)[0]>0>trial(hi)[0]
            for _ in range(115):
                t = (lo+hi)/2
                f,d = trial(t)
                if f>0:
                    lo = t
                else:
                    hi = t
            assert abs(f)<m.mpf('1e-40')
            worst = max(worst,abs(d/reference-1))
assert worst < m.mpf('1e-8')
print('24 constrained projections, max relative discrepancy',m.nstr(worst,6))

# Check every published sufficient threshold against both printed integrations.
table = [line for line in Path(__file__).with_name('EXIT-BUDGET.md').read_text().splitlines()
         if line.startswith('| 0 <')]
assert len(table)==4
for j,line in enumerate(table):
    cells = line.replace('−','-').strip('|').split('|')
    for i,cell in enumerate(cells[1:]):
        for start in (0,19):
            row = lines[start+5+5*i+j].split()
            assert m.mpf(cells[0].split()[-1]) == m.mpf(row[0])
            assert 0 < m.mpf(cell.strip()) < m.mpf(row[3])
print('All 12 sufficient bounds checked against both integrations')
