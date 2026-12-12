"""Test if all maximal minors can vanish in one projective wave direction."""
from itertools import combinations
import modular as m


def det(rows, p):
    rows = [r.copy() for r in rows]
    d = 1
    for j in range(len(rows)):
        pivot = next((i for i in range(j,len(rows)) if rows[i][j] % p), None)
        if pivot is None:
            return 0
        if j != pivot:
            rows[j], rows[pivot] = rows[pivot], rows[j]
            d = -d
        d = d*rows[j][j] % p
        inv = pow(rows[j][j], -1, p)
        for i in range(j+1,len(rows)):
            scale = rows[i][j]*inv % p
            rows[i] = [(u-scale*v) % p for u,v in zip(rows[i],rows[j])]
    return d


def interpolate(values, t, p):
    result = 0
    for i, v in enumerate(values):
        for j in range(len(values)):
            if i != j:
                v = v*(t-j)*pow(i-j,-1,p) % p
        result += v
    return result % p


def column(values, t, p, elapsed):
    # A=1, v=t. Split off the pure cubic and five freely tunable responses.
    def linear(i):
        return ((2-t)*(values[i]-values[1])+(t-1)*(values[i+1]-values[2])) % p
    row = [interpolate(values[:4], t, p), linear(4), linear(6),
           (values[8]-values[0]) % p, (values[9]-values[0]) % p]
    if elapsed:
        row.append(linear(10))
    return row


def profile(outputs, p):
    results = []
    for clock, d in enumerate((5,5,6)):
        evaluations = [[v[clock].c[j] for v in outputs] for j in range(d+1)]
        matrices = [[column(values,t,p,clock == 2) for values in evaluations]
                    for t in range(2*d)]
        for nuisance in (False, True):
            degree = d-3 if nuisance else d
            size = d-int(nuisance)
            products = []
            for ids in combinations(range(size+1), size):
                f = [det([matrix[i][int(nuisance):] for i in ids],p)
                     for matrix in matrices[:2*degree]]
                for j in range(degree):
                    products.append([v*pow(t,j,p) % p for t,v in enumerate(f)])
            results.append(m.rank(products))
        results.append(any(det([row[1:] for row in matrix[:d-1]],p) for matrix in matrices))
    return tuple(results)


def check(seed):
    start = 1009
    expected = (10,4,True,10,4,True,12,6,True)
    while start < 30000:
        p, branches = m.split(seed,start)
        ranks = [m.witness(p,m.residue(seed,p),m.residue(m.K,p),*args,profile)
                 for args in branches]
        if all(r == expected for r in ranks):
            print(seed, p, len(branches), expected, flush=True)
            return
        print('inconclusive reduction', seed, p, flush=True)
        start = p+1
    raise ArithmeticError('no common witness')


if __name__ == '__main__':
    for seed in m.SEEDS:
        check(seed)
