"""Receipt regression checks for sixth-order scalar matching."""
from pathlib import Path
import numpy as np

rows = [s.split() for s in Path(__file__).with_name('matching.txt').read_text().splitlines()]
assert len(rows)==24 and all(len(r)==25 for r in rows)
data = {(r[0],r[2],r[3],r[4]):np.array(r[5:],float) for r in rows}
assert all(r[1]=={'DOP853':'16','Radau':'32'}[r[0]] for r in rows)
for theta in ['2.3','0.6128801228754006']:
    for prescription in ['kinetic','expansion']:
        for method in ['DOP853','Radau']:
            ac,abc,fifth = [data[method,theta,prescription,label] for label in ['AC','ABC','fifth']]
            for record,rank in [(ac,4),(abc,4),(fifth,2)]:
                assert np.isfinite(record).all()
                assert record[0]<78 and record[1]==rank
                assert record[6]<3e-13 and record[7]<1e-16
                np.testing.assert_array_equal(record[8:12],ac[8:12])
            np.testing.assert_array_equal(fifth[12:14],0.)
            assert fifth[3]==ac[3] and ac[3]>1e-5
            assert ac[4]<3e-14 and ac[5]>2e-9
            assert fifth[4]>1e-8 and fifth[2]<94
        for label in ['AC','ABC','fifth']:
            a,b = [data[m,theta,prescription,label] for m in ['DOP853','Radau']]
            np.testing.assert_allclose(a[[2,3,5]],b[[2,3,5]],rtol=.002)
            if label!='AC':
                np.testing.assert_allclose(a[4],b[4],rtol=.002)
print('PASS 24 constrained fits across two grids and solvers')
