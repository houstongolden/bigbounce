"""Exhaustively test stable restriction with two levels of nested cells."""
from collections import Counter
from itertools import permutations


def restricted(donors, cells):
    donor_pools = {cell: iter([d for d in donors if cells[d] == cell]) for cell in set(cells)}
    return tuple(next(donor_pools[cell]) for cell in cells)


def check():
    fine = (0, 1, 0, 1, 2, 2)
    coarse = (0, 0, 0, 0, 1, 1)
    fine_counts, coarse_counts = Counter(), Counter()
    for broad in permutations(range(len(fine))):
        coarse_order = restricted(broad, coarse)
        fine_order = restricted(broad, fine)
        assert restricted(coarse_order, fine) == fine_order
        fine_counts[fine_order] += 1
        coarse_counts[coarse_order] += 1
    assert (len(fine_counts), set(fine_counts.values())) == (8, {90})
    assert (len(coarse_counts), set(coarse_counts.values())) == (48, {15})
    print("720 broad orders, 48 equiprobable coarse orders, eight equiprobable fine orders.")


if __name__ == "__main__":
    check()
