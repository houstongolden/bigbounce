"""Compare directional cutoffs for marginal and reusable size guarantees."""

from collections import Counter
import json
from math import comb
from fractions import Fraction

from scipy.stats import binomtest

from adaptive_sign import cell_records
from trace import block_diag, load_model, np, population_covariance, solve_triangular

CELLS = [(0., 0., 0), (-.4, .4, -40), (.4, -.4, 40)]
CONTRASTS = [-40, 0, 40]
SIGNS = (-1, 1)
CALIBRATION_SIZE = 499
EVALUATION_SIZE = 768
CALIBRATION_SEED = 267113
EVALUATION_SEED = 384101


def boundary_probability(rank):
    n = CALIBRATION_SIZE
    return Fraction(sum(comb(n, j) * 19 ** (n - j) for j in range(rank)), 20 ** n)


def get_cutoffs(calibration):
    ordinary_rank = (CALIBRATION_SIZE + 1) // 20
    events = sum(sign * key[-1] <= 0 for sign in SIGNS for key in calibration)
    tail_budget = Fraction(1, 20 * events)
    reusable_rank = next(
        rank - 1 for rank in range(1, ordinary_rank + 1) if boundary_probability(rank) > tail_budget
    )
    cutoffs = {}
    for label, rank in (("ordinary", ordinary_rank), ("reusable", reusable_rank)):
        cutoffs[label] = {}
        for sign in SIGNS:
            values = []
            for key, results in calibration.items():
                if sign * key[-1] <= 0:
                    evidence = sorted((max(0, sign * score) if score is not None else 0
                                       for score, _ in results), reverse=True)
                    values.append(evidence[rank - 1])
            cutoffs[label][sign] = float(max(values))
    return ordinary_rank, reusable_rank, events, cutoffs


def compare(key, results, cutoffs):
    scores = np.array([score if score is not None else 0 for score, _ in results])
    injected_sign = np.sign(key[-1])
    decisions = {}
    counts = {}
    for label, limits in cutoffs.items():
        negative, positive = scores < -limits[-1], scores > limits[1]
        assert not np.any(negative & positive)
        calls = positive.astype(int) - negative.astype(int)
        decisions[label] = calls
        counts[label] = dict(negative=int(negative.sum()), positive=int(positive.sum()),
                             withheld=int(np.count_nonzero(calls == 0)))
        if injected_sign:
            counts[label].update(correct=int(np.count_nonzero(calls == injected_sign)),
                                 wrong=int(np.count_nonzero(calls == -injected_sign)))
    baseline, stricter = decisions["ordinary"], decisions["reusable"]
    assert np.all((stricter == 0) | (stricter == baseline))
    losses = None
    if injected_sign:
        lost = int(np.count_nonzero((baseline == injected_sign) & (stricter == 0)))
        assert lost == counts["ordinary"]["correct"] - counts["reusable"]["correct"]
        interval = binomtest(lost, len(scores)).proportion_ci(method="exact")
        losses = dict(count=lost, fraction=lost / len(scores), exact_95=[interval.low, interval.high])
    return dict(cell=key[:3], contrast=key[-1], calls=counts, lost_correct=losses,
                fit_failures=Counter(why for _, why in results if why))


def run():
    tables, _, _, windows = load_model()
    basis = block_diag(*(table.T for table in tables))
    factor = np.linalg.cholesky(population_covariance())
    whitened = solve_triangular(factor, basis, lower=True)
    variable = whitened[:, [0, 1, 2, 3, 4, 6, 7, 8, 9, 10]]
    q, r = np.linalg.qr(variable)
    assert min(abs(r.diagonal())) > 1e-8
    np.testing.assert_allclose(variable, q @ (q.T @ variable), atol=1e-11, rtol=0)
    design = q.T @ whitened

    def trials(n, seed, check=False):
        draws = np.random.default_rng(seed).standard_normal((n, len(basis))) @ q
        return cell_records(design, CELLS, draws, CONTRASTS, check_nominal=check)

    calibration = {key: results for key, _, results in trials(CALIBRATION_SIZE, CALIBRATION_SEED, True)}
    ordinary, reusable, events, cutoffs = get_cutoffs(calibration)
    assert all(cutoffs["reusable"][sign] >= cutoffs["ordinary"][sign] >= 0 for sign in SIGNS)
    rows = [compare(key, results, cutoffs) for key, _, results in trials(EVALUATION_SIZE, EVALUATION_SEED)]
    return dict(window_sha256=windows, calibration_size=CALIBRATION_SIZE, evaluation_size=EVALUATION_SIZE,
                calibration_seed=CALIBRATION_SEED, evaluation_seed=EVALUATION_SEED,
                ordinary_rank=ordinary, reusable_rank=reusable, direction_cell_events=events,
                reusable_one_cell_tail=float(boundary_probability(reusable)),
                next_rank_one_cell_tail=float(boundary_probability(reusable + 1)),
                reusable_joint_failure_upper=float(events * boundary_probability(reusable)), cutoffs=cutoffs,
                calibration_failures=[dict(cell=key[:3], contrast=key[-1],
                                           reasons=Counter(why for _, why in values if why))
                                      for key, values in calibration.items()],
                evaluation=rows)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
