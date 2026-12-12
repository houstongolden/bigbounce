"""Map four elapsed integrals and two kinetic endpoint values to the derivative."""
from pathlib import Path
import json
from flint import arb as B, arb_mat, ctx
ctx.prec = 256


def weights():
    rows = json.loads(Path('response-output.txt').read_text().splitlines()[-1])
    _,_,eb = [[B(v) for v in r] for r in rows[0]]
    _,ke,ee = [[B(v) for v in r] for r in rows[1]]
    mat = arb_mat([[-eb[i],ee[i],ee[i]-ke[i]] for i in (1,2)]+[[1,1,1]])
    d = mat.solve(arb_mat([[0],[0],[1]]))
    assert all(d[i,0]>0 for i in range(3))
    assert 1 in sum(d[i,0] for i in range(3))
    # The range is twice the maximum centered magnitude.
    return -d[0,0]/2,(d[1,0]+d[2,0])/2,-d[2,0]/2


if __name__ == '__main__':
    import numpy as np
    w = weights()
    print('nominal dual weights',*[v.str(10) for v in w])
    wb,we,wk = map(float,w)
    for method in ('DOP853','Radau'):
        # Numerical inputs from the replay. Only the weights above are enclosures.
        b,e = [np.array(line.split()[2:],dtype=float) for line in
               Path('clock-replay-output.txt').read_text().splitlines() if line.startswith(method)]
        partial = wb*b[1]+we*e[1]+wk*e[0]
        late = we*e[4:]
        early = wb*b[4:]+late
        endpoint = wk*e[2:4]
        print(method,'partial %.10g'%partial)
        for name,pair in [('early',early),('late',late),('endpoint',endpoint)]:
            print(name,'%.8g %.8g'%tuple(pair))
        print('isolated late mode 4 scale %.7g'%(-partial/late[1]))
