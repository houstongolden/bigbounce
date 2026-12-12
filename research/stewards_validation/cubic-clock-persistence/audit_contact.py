"""Cross-check polynomial structure and exact rational centers."""
import contact
import modular
from exceptional import jet, elapsed, R, K, V, response_rows

for seed in ('9.160560511028825e-7','7.7292415340229375e-6','9.39740978684667e-6'):
    bg = jet.background(R(seed),K)
    for clock in ('field','kinetic','elapsed'):
        rows = response_rows(bg,clock)
        d = len(rows)-2
        for A,v in ((2,1),(-3,4),(0,2)):
            data = [A,v,-3,5,7,-2,9][:d+1]
            actual = elapsed.column(bg,data) if d==6 else jet.column(bg,data,clock)
            for n,row in enumerate(rows):
                expected = R(0)
                for col,w in zip(row,[1]+data[2:],strict=True):
                    expected += w*sum(x*A**(len(col)-1-j)*(v/V)**j for j,x in enumerate(col))
                assert (expected-actual[n]).contains(0)
                assert abs(expected-actual[n]) < R('1e-42').real
    print(seed,'mixed probes pass',flush=True)
    contact.check(seed)
