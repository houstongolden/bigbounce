"""Real sign test for the free-displacement sixth-order construction."""
from elapsed import R, background, column, acb_mat
from modular import SEEDS, K


def sign(bg, v):
    initial = [1, v, 0, 0, 0, 0, 0]
    base = column(bg, initial)[:6]
    cols = [base]
    for j in range(2,7):
        data = initial.copy()
        data[j] = 1
        cols.append([b-a for a,b in zip(base,column(bg,data)[:6],strict=True)])
    return acb_mat(cols).det().real


for seed in SEEDS:
    bg = background(R(seed),R(K))
    left, right = sign(bg,'0'), sign(bg,'.00001')
    assert left < 0 < right
    print(seed,left.str(8),right.str(8))
