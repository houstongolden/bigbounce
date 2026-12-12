"""Direct response solves at the rounded search centers, without Fourier sampling."""
from exceptional import jet, elapsed, K, R, acb_mat


def check(clock,s,v):
    bg = jet.background(R(s), K)
    d = 6 if clock == 'elapsed' else 5
    initial = [1, v] + [0]*(d-1)

    def signal(x):
        if d == 6:
            return elapsed.column(bg,x)
        return jet.column(bg,x,clock)

    base = signal(initial)
    response = []
    for j in range(2,len(initial)):
        probe = initial.copy()
        probe[j] = 1
        response.append([z-b for z,b in zip(signal(probe),base,strict=True)])
    matrix = acb_mat([c[:d-1] for c in response]).transpose()
    solution = matrix.solve(acb_mat([[-b] for b in base[:d-1]]))
    data = [solution[i,0] for i in range(d-1)]
    out = signal(initial[:2]+data)
    assert all(0 in x for x in out[:d-1])
    assert 0 not in out[d+1]
    print(clock,'Z u a p [delay]',*(x.real.str(9) for x in data))
    print('coefficients',d-1,d,d+1,*(x.real.str(5) for x in out[d-1:d+2]))


check('field','9.160560511028825e-7','6.871327107533756e-6')
check('kinetic','7.7292415340229375e-6','-1.3136442519757855e-5')
check('elapsed','9.39740978684667e-6','6.42510310594978e-6')
