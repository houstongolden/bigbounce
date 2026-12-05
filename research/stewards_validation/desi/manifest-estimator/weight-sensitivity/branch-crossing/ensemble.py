"""Measure the competing-minimum diagnostic on the 192 frozen covariance draws."""
import json

from trace import ROOT, ensemble_covariances, load_model, np
from joint_gls import solve


def main():
    tables, powers, _, windows = load_model()
    archive = json.loads((ROOT/"results.json").read_text())["contrasts_in_stream_order"]["384"]
    rows = []
    for index, ((_, covariance), expected) in enumerate(zip(ensemble_covariances(), archive, strict=True)):
        fit = solve(tables, powers, covariance, include_competing_minima=True)
        winner = fit["high"]["fnl"]-fit["low"]["fnl"]
        local = fit["competing_minima"]
        assert local["winner_min_curvature"] > 0
        np.testing.assert_allclose(winner, expected, atol=2e-4, rtol=0)
        rows.append(dict(stream=index, winner=winner, archived_difference=winner-expected,
                         interior_minima=local["interior_minima"], material_competitors=local["material_competitors"]))
    limits = {}
    for threshold in (.25, 1, 4):
        qualifying = [[c for c in r["material_competitors"] if c["delta_chi2"] <= threshold] for r in rows]
        limits[threshold] = dict(
            with_competitor=sum(bool(q) for q in qualifying),
            with_opposite_sign=sum(any(c["contrast"]*r["winner"] < 0 for c in q)
                                   for r, q in zip(rows, qualifying)),
        )
    return dict(windows=windows, summary=limits, rows=rows)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, allow_nan=False))
